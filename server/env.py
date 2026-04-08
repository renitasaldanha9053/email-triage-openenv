import random
import json
import os
class EmailTriageEnv:
    def __init__(self):
        data_path = os.path.join("data", "emails.json")
        with open(data_path, "r") as f:
            self.all_emails = json.load(f)
        self.task_name = "easy"
        self.index = 0
        self.emails = []
    async def reset(self, task="easy"):
        self.task_name = task
        self.index = 0
        if task == "easy":
            self.emails = self.all_emails[:6]
        elif task == "medium":
            self.emails = self.all_emails[:12]
        else:  # hard
            self.emails = random.sample(self.all_emails, 15)
        return {
            "observation": self._obs(),
            "reward": 0.0,
            "done": False,
            "info": {"task": self.task_name}
        }
    async def step(self, action):
        email = self.emails[self.index]
        reward = self._grade(email, action)
        self.index += 1
        done = self.index >= len(self.emails)
        return {
            "observation": None if done else self._obs(),
            "reward": reward,
            "done": done,
            "info": {}
        }
    def _obs(self):
        return self.emails[self.index]
    def _grade(self, email, action):
        correct = email["label"]
        pred = action.get("label", "")
        if pred == correct:
            return 1.0
        if correct == "important" and pred == "normal":
            return 0.5
        return 0.0