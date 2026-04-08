import json
import os
import random
class EmailTriageEnv:
    def __init__(self):
        path = os.path.join("data", "emails.json")
        with open(path, "r") as f:
            self.all_emails = json.load(f)
        self.emails = []
        self.index = 0
        self.task = "easy"
    async def reset(self, task="easy"):
        self.task = task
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
            "info": {"task": self.task}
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
        correct_label = email.get("label")
        predicted = action.get("label", "")
        if predicted == correct_label:
            return 1.0
        if correct_label == "important" and predicted == "normal":
            return 0.5
        return 0.0