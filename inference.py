import asyncio
import os
import json
from typing import List, Optional

from openai import OpenAI
from models.schemas import EmailAction
from env.email_env import EmailTriageEnv


# -------------------------
# CONFIG
# -------------------------
API_BASE_URL = os.getenv("API_BASE_URL") or "https://router.huggingface.co/v1"
MODEL_NAME = os.getenv("MODEL_NAME") or "Qwen/Qwen2.5-72B-Instruct"
API_KEY = os.getenv("HF_TOKEN") or os.getenv("API_KEY")

TASK_NAME = os.getenv("TASK_NAME", "hard")
BENCHMARK = "email-triage-openenv"
MAX_STEPS = 5


# -------------------------
# LOGGING
# -------------------------
def log_start(task: str, env: str, model: str):
    print(f"[START] task={task} env={env} model={model}", flush=True)


def log_step(step: int, action: str, reward: float, done: bool, error: Optional[str]):
    error_val = error if error else "null"
    print(
        f"[STEP] step={step} action={action} reward={reward:.2f} done={str(done).lower()} error={error_val}",
        flush=True,
    )


def log_end(success: bool, steps: int, score: float, rewards: List[float]):
    rewards_str = ",".join(f"{r:.2f}" for r in rewards)
    print(
        f"[END] success={str(success).lower()} steps={steps} score={score:.3f} rewards={rewards_str}",
        flush=True,
    )


# -------------------------
# 🔥 STRONG PROMPT (KEY UPGRADE)
# -------------------------
def build_prompt(email):
    return f"""
You are a STRICT email classification system.

Your task is to classify the email into EXACTLY one category.

VALID VALUES ONLY:
- label: spam | normal | important
- action: archive | respond | escalate
- priority: number between 0.0 and 1.0

RULES:
- Output MUST be valid JSON
- No explanation, no extra text
- Do NOT invent new values
- If unsure → use "normal"

EXAMPLES:

Example 1:
Input: "Win a free iPhone now!!!"
Output:
{{"label":"spam","priority":0.1,"action":"archive"}}

Example 2:
Input: "Your invoice is attached"
Output:
{{"label":"important","priority":0.9,"action":"respond"}}

Example 3:
Input: "Weekly newsletter"
Output:
{{"label":"normal","priority":0.5,"action":"archive"}}

NOW CLASSIFY:

Subject: {email.subject}
Body: {email.body}
Sender: {email.sender}

OUTPUT:
"""


# -------------------------
# 🔥 SAFE PARSER (CRITICAL)
# -------------------------
def safe_parse_json(text: str):
    """
    Attempts to extract JSON even if model adds noise.
    """
    try:
        return json.loads(text)
    except:
        try:
            start = text.index("{")
            end = text.rindex("}") + 1
            return json.loads(text[start:end])
        except:
            return None


# -------------------------
# MODEL CALL
# -------------------------
def get_action(client, email) -> (EmailAction, Optional[str]):
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": build_prompt(email)}],
            temperature=0.2,  # 🔥 lower = more deterministic
            max_tokens=100,
        )

        text = (response.choices[0].message.content or "").strip()

        data = safe_parse_json(text)

        if not data:
            raise ValueError("Invalid JSON from model")

        # 🔥 enforce valid enums
        data["label"] = data.get("label", "normal")
        if data["label"] not in ["spam", "normal", "important"]:
            data["label"] = "normal"

        data["action"] = data.get("action", "archive")
        if data["action"] not in ["archive", "respond", "escalate"]:
            data["action"] = "archive"

        data["priority"] = float(data.get("priority", 0.5))

        return EmailAction(**data), None

    except Exception as e:
        fallback = EmailAction(label="normal", priority=0.5, action="archive")
        return fallback, str(e)


# -------------------------
# MAIN LOOP
# -------------------------
async def main():
    client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)

    with open("data/emails.json") as f:
        emails = json.load(f)

    env = EmailTriageEnv(emails, task_name=TASK_NAME)

    rewards: List[float] = []
    steps_taken = 0
    success = False
    score = 0.0

    log_start(TASK_NAME, BENCHMARK, MODEL_NAME)

    try:
        result = await env.reset()

        for step in range(1, MAX_STEPS + 1):
            if result.done:
                break

            email = result.observation

            action, error = get_action(client, email)

            result = await env.step(action)

            reward = result.reward or 0.0
            done = result.done

            rewards.append(reward)
            steps_taken = step

            log_step(
                step=step,
                action=action.model_dump_json(),
                reward=reward,
                done=done,
                error=error,
            )

            if done:
                break

        if rewards:
            score = sum(rewards) / len(rewards)

        success = score >= 0.4

    except Exception as e:
        print(f"[FATAL] {e}", flush=True)

    finally:
        try:
            await env.close()
        except Exception as e:
            print(f"[DEBUG] env.close() error: {e}", flush=True)

        log_end(success, steps_taken, score, rewards)


# -------------------------
if __name__ == "__main__":
    asyncio.run(main())