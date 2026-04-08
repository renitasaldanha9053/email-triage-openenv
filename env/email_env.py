from pydantic import BaseModel
import random


# -------------------------
# TYPES (CRITICAL)
# -------------------------

class Observation(BaseModel):
    email_id: str
    subject: str
    body: str
    sender: str
    timestamp: str


class StepResult(BaseModel):
    observation: Observation | None
    reward: float
    done: bool
    info: dict = {}


# -------------------------
# ENV
# -------------------------

class EmailTriageEnv:
    def __init__(self, emails, task_name="easy"):
        self.all_emails = emails
        self.task_name = task_name

        self.current_index = 0
        self.emails = self._select_emails()

    # -------------------------
    def _select_emails(self):
        if self.task_name == "easy":
            return self.all_emails[:6]

        if self.task_name == "medium":
            return self.all_emails[:12]

        if self.task_name == "hard":
            return random.sample(self.all_emails, min(15, len(self.all_emails)))

        raise ValueError(f"Unknown task: {self.task_name}")

    # -------------------------
    async def reset(self):
        self.current_index = 0

        email = self.emails[self.current_index]

        return StepResult(
            observation=self._to_obs(email),
            reward=0.0,
            done=False,
            info={"task": self.task_name}
        )

    # -------------------------
    async def step(self, action):
        email = self.emails[self.current_index]

        reward = self._grade(email, action)

        self.current_index += 1
        done = self.current_index >= len(self.emails)

        next_obs = None if done else self._to_obs(self.emails[self.current_index])

        return StepResult(
            observation=next_obs,
            reward=reward,
            done=done,
            info={}
        )

    # -------------------------
    def _to_obs(self, email):
        return Observation(
            email_id=email.get("email_id"),
            subject=email.get("subject"),
            body=email.get("body"),
            sender=email.get("sender"),
            timestamp=email.get("timestamp")
        )

    # -------------------------
    def _grade(self, email, action):
        correct = email.get("label")

        # FIX: handle Pydantic object properly
        pred = getattr(action, "label", "")

        if pred == correct:
            return 1.0

        if correct == "important" and pred == "normal":
            return 0.5

        return 0.0

    # -------------------------
    async def close(self):
        # required by inference
        return