class EmailTriageEnv:
    def __init__(self, emails):
        self.all_emails = emails
        self.emails = []
        self.index = 0
        self.current_email = None
        self.task = "easy"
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
            return {
                "status": "error",
                "message": "No emails available"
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
            action = action.model_dump()
        elif not isinstance(action, dict):
            action = {}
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
            return self.grade_easy(email, action)
        elif self.task == "medium":
            return self.grade_medium(email, action)
        elif self.task == "hard":
            return self.grade_hard(email, action)
        return 0.1  # fallback safe value
    
    def grade_easy(self, email, action):
        if action.get("label") == email.get("label"):
            return 0.9
        return 0.1

    def grade_medium(self, email, action):
        if action.get("label") == email.get("label"):
            return 0.85
        if email.get("label") == "important" and action.get("action") in ["respond", "escalate"]:
            return 0.6
        return 0.2

    def grade_hard(self, email, action):
        score = 0.1 
        if action.get("label") == email.get("label"):
            score += 0.4
        if action.get("action") == email.get("action"):
            score += 0.3
        if abs(action.get("priority", 0.5) - email.get("priority", 0.5)) < 0.2:
            score += 0.1
        return min(score, 0.95)
    
    async def close(self):
        pass