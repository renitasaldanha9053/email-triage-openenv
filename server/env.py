from dataclasses import dataclass

def clamp(x):
    return max(0.05, min(0.95, x))


def grade_easy(email, action):
    return clamp(0.9 if action.get("label") == email.get("label") else 0.2)


def grade_medium(email, action):
    score = 0.2
    if action.get("label") == email.get("label"):
        score += 0.3
    if action.get("action") == email.get("action"):
        score += 0.2
    return clamp(score)


def grade_hard(email, action):
    score = 0.2
    if action.get("label") == email.get("label"):
        score += 0.3
    if action.get("action") == email.get("action"):
        score += 0.3
    if abs(action.get("priority", 0.5) - email.get("priority", 0.5)) < 0.2:
        score += 0.1
    return clamp(score)


def grade_bonus(email, action):
    return 0.5

@dataclass
class Task:
    name: str
    grader: callable


TASKS = {
    "easy": Task("easy", grade_easy),
    "medium": Task("medium", grade_medium),
    "hard": Task("hard", grade_hard),
    "bonus": Task("bonus", grade_bonus),
}


class EmailTriageEnv:
    def __init__(self, emails=None):
        self.emails = emails or []
        self.index = 0
        self.task = "easy"
        self.current_email = None
        self.current_grader = TASKS["easy"].grader

    async def reset(self, task="easy"):
        self.task = task
        self.index = 0
        self.current_grader = TASKS[task].grader

        self.current_email = self.emails[0] if self.emails else None

        return {
            "task": task,
            "observation": self.current_email
        }

    async def step(self, action):
        if hasattr(action, "model_dump"):
            action = action.model_dump()

        reward = self.current_grader(self.current_email, action)

        self.index += 1
        done = self.index >= len(self.emails)

        if not done:
            self.current_email = self.emails[self.index]

        return {
            "reward": reward,
            "done": done,
            "observation": self.current_email
        }

    async def close(self):
        pass