import random

def grade_easy(email, action):
    return 0.9 if action.get("label") == email.get("label") else 0.1


def grade_medium(email, action):
    if action.get("label") == email.get("label"):
        return 0.85
    if email.get("label") == "important" and action.get("action") in ["respond", "escalate"]:
        return 0.6
    return 0.2


def grade_hard(email, action):
    score = 0.1
    if action.get("label") == email.get("label"):
        score += 0.4
    if action.get("action") == email.get("action"):
        score += 0.3
    if abs(action.get("priority", 0.5) - email.get("priority", 0.5)) < 0.2:
        score += 0.1
    return min(score, 0.95)

class EmailTriageEnv:
    def __init__(self, emails=None):
        self.all_emails = emails or []
        self.task = "easy"
        self.emails = []
        self.index = 0
        self.current_email = None
    def _select_task_emails(self, task):
        if task == "easy":
            return self.all_emails[:6]
        elif task == "medium":
            return self.all_emails[6:13]
        elif task == "hard":
            return self.all_emails[13:]
        return self.all_emails
    async def reset(self, task="easy"):
        self.task = task
        self.emails = self._select_task_emails(task)
        self.index = 0
        if not self.emails:
            return {"status": "error"}
        self.current_email = self.emails[self.index]
        return {
            "status": "ok",
            "task": task,
            "observation": self.current_email
        }

    async def step(self, action):
        email = self.current_email
        if hasattr(action, "model_dump"):
            action = action.model_dump()
        reward = self._grade(email, action)
        self.index += 1
        done = self.index >= len(self.emails)

        if not done:
            self.current_email = self.emails[self.index]
        else:
            self.current_email = None
        return {
            "reward": reward,
            "done": done,
            "observation": self.current_email
        }

    def _grade(self, email, action):
        if self.task == "easy":
            return grade_easy(email, action)
        elif self.task == "medium":
            return grade_medium(email, action)
        elif self.task == "hard":
            return grade_hard(email, action)
        return 0.1

    async def close(self):
        pass