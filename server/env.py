import random


class EmailTriageEnv:
    def __init__(self, emails):
        self.emails = emails
        self.index = 0
        self.current_email = None

    # -------------------------
    # RESET
    # -------------------------
    async def reset(self, task="easy"):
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

    # -------------------------
    # STEP
    # -------------------------
    async def step(self, action):
        email = self.current_email

        # Convert Pydantic object → dict safely
        if hasattr(action, "model_dump"):
            action_dict = action.model_dump()
        elif isinstance(action, dict):
            action_dict = action
        else:
            action_dict = {}

        reward = self._grade(email, action_dict)

        # Move to next email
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

    # -------------------------
    # GRADER (CRITICAL FOR PHASE 2)
    # -------------------------
    def _grade(self, email, action):
        """
        Reward logic:
        - +1.0 for correct label
        - +0.5 for partially correct (label mismatch but reasonable action)
        - 0 otherwise
        """

        gt_label = email.get("label", "normal")

        pred_label = action.get("label", "normal")

        if pred_label == gt_label:
            return 1.0

        # Partial credit logic
        if gt_label == "important" and action.get("action") in ["respond", "escalate"]:
            return 0.5

        if gt_label == "spam" and action.get("action") == "archive":
            return 0.5

        return 0.0

    # -------------------------
    # CLOSE
    # -------------------------
    async def close(self):
        pass