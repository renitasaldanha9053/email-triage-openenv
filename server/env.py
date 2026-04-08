import random
class EmailTriageEnv:
    def __init__(self, emails):
        self.all_emails = emails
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
        else:
            return self.all_emails
    async def reset(self, task="easy"):
        self.emails = self._select_task_emails(task)
        self.index = 0
        if not self.emails:
            return {
                "status": "error",
                "message": f"No emails for task={task}"
            }
        self.current_email = self.emails[self.index]
        return {
            "status": "ok",
            "task": task,
            "observation": self.current_email
        }
    async def step(self, action):
        email = self.current_email
        if hasattr(action, "model_dump"):
            action_dict = action.model_dump()
        elif isinstance(action, dict):
            action_dict = action
        else:
            action_dict = {}
        reward = self._grade(email, action_dict)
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
        gt_label = email.get("label", "normal")
        pred_label = action.get("label", "normal")
        if pred_label == gt_label:
            return 1.0
        if gt_label == "important" and action.get("action") in ["respond", "escalate"]:
            return 0.5
        if gt_label == "spam" and action.get("action") == "archive":
            return 0.5
        return 0.0

    async def close(self):
        pass