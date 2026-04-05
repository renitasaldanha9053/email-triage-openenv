import asyncio
import os
import json
from typing import List, Optional
from openai import OpenAI
from models.schemas import EmailAction
from env.email_env import EmailTriageEnv

API_BASE_URL = os.getenv("API_BASE_URL") or "https://router.huggingface.co/v1"
MODEL_NAME = os.getenv("MODEL_NAME") or "Qwen/Qwen2.5-72B-Instruct"
API_KEY = os.getenv("HF_TOKEN") or os.getenv("API_KEY")
TASK_NAME = os.getenv("TASK_NAME", "hard")
BENCHMARK = "email-triage-openenv"
MAX_STEPS = 5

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
    print(f"[END] success={str(success).lower()} steps={steps} score={score:.3f} rewards={rewards_str}",flush=True)

def build_prompt(email):
    return f"""
You are an email triage assistant.

Email:
Subject: {email.subject}
Body: {email.body}
Sender: {email.sender}

Return JSON ONLY:
{{
  "label": "spam | important | normal",
  "priority": 0.0-1.0,
  "action": "archive | respond | escalate"
}}
"""

def get_action(client, email) -> EmailAction:
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": build_prompt(email)}],
            temperature=0.3,
            max_tokens=100,
        )
        text = response.choices[0].message.content.strip()
        data = json.loads(text)
        return EmailAction(**data)
    except Exception:
        return EmailAction(label="normal", priority=0.5, action="archive")


async def main():
    client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
    with open("data/emails.json") as f:
        emails = json.load(f)
    env = EmailTriageEnv(emails, task_name=TASK_NAME)
    rewards = []
    steps_taken = 0
    log_start(TASK_NAME, BENCHMARK, MODEL_NAME)
    try:
        result = await env.reset()
        for step in range(1, MAX_STEPS + 1):
            email = result.observation
            action = get_action(client, email)
            result = await env.step(action)
            reward = result.reward or 0.0
            done = result.done
            rewards.append(reward)
            steps_taken = step
            log_step(
                step,
                action.model_dump_json(),
                reward,
                done,
                None
            )
            if done:
                break
        if rewards:
            avg_reward = sum(rewards) / len(rewards)
        else:
            avg_reward = 0.0
        score = avg_reward
        success = avg_reward >= 0.4
    finally:
        await env.close()
        log_end(success, steps_taken, score, rewards)

if __name__ == "__main__":
    asyncio.run(main())