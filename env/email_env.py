import random


class EmailTriageEnv:
    """
    FINAL CLEAN INTERFACE:
    - matches inference.py expectation
    - supports task_name in constructor
    - no schema drift
    """

    def __init__(self, emails, task_name="easy"):
        self.all_emails = emails
        self.task_name = task_name

        self.current_index = 0
        self.emails = self._select_emails()

    # -------------------------
    # TASK SELECTION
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
    # RESET
    # -------------------------
    async def reset(self):
        self.current_index = 0

        return {
            "observation": self._obs(),
            "reward": 0.0,
            "done": False,
            "info": {"task": self.task_name}
        }

    # -------------------------
    # STEP
    # -------------------------
    async def step(self, action):
        email = self.emails[self.current_index]

        reward = self._grade(email, action)

        self.current_index += 1
        done = self.current_index >= len(self.emails)

        return {
            "observation": None if done else self._obs(),
            "reward": reward,
            "done": done,
            "info": {}
        }

    # -------------------------
    # OBSERVATION
    # -------------------------
    def _obs(self):
        email = self.emails[self.current_index]

        return {
            "email_id": email.get("email_id"),
            "subject": email.get("subject"),
            "body": email.get("body"),
            "sender": email.get("sender"),
            "timestamp": email.get("timestamp")
        }

    # -------------------------
    # GRADER
    # -------------------------
    def _grade(self, email, action):
        correct = email.get("label")
        pred = (action or {}).get("label", "")

        if pred == correct:
            return 1.0

        if correct == "important" and pred == "normal":
            return 0.5

        return 0.0