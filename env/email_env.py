import json
import os
import random
class EmailTriageEnv:
    def __init__(self):
        data_path = os.path.join("data", "emails.json")
        with open(data_path, "r") as f:
            self.emails = json.load(f)
        self.task = "easy"
        self.current_index = 0
        self.active_emails = []
    async def reset(self, task="easy"):
        self.task = task
        self.current_index = 0
        if task == "easy":
            self.active_emails = self.emails[:6]
        elif task == "medium":
            self.active_emails = self.emails[:12]
        elif task == "hard":
            self.active_emails = random.sample(self.emails, min(15, len(self.emails)))
        else:
            raise ValueError(f"Unknown task: {task}")
        return {
            "observation": self._get_obs(),
            "reward": 0.0,
            "done": False,
            "info": {"task": self.task}
        }
    async def step(self, action):
        email = self.active_emails[self.current_index]
        reward = self._grade(email, action)
        self.current_index += 1
        done = self.current_index >= len(self.active_emails)
        return {
            "observation": None if done else self._get_obs(),
            "reward": reward,
            "done": done,
            "info": {}
        }
    def _get_obs(self):
        email = self.active_emails[self.current_index]
        return {
            "email_id": email.get("email_id"),
            "subject": email.get("subject"),
            "body": email.get("body"),
            "sender": email.get("sender"),
            "timestamp": email.get("timestamp")
        }
    def _grade(self, email, action):
        correct_label = email.get("label")
        predicted_label = (action or {}).get("label", "")
        if predicted_label == correct_label:
            return 1.0
        if correct_label == "important" and predicted_label == "normal":
            return 0.5
        return 0.0