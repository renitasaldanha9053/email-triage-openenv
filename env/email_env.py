from typing import List
from models.schemas import EmailObservation, EmailAction, StepResult

class EmailTriageEnv:
    def __init__(self, emails: List[dict], task_name: str = "hard", max_steps: int = 5):
        self.emails = emails
        self.task_name = task_name
        self.max_steps = max_steps
        self.step_idx = 0
        self.current_email = None
    async def reset(self) -> StepResult:
        self.step_idx = 0
        self.current_email = self.emails[self.step_idx % len(self.emails)]
        obs = EmailObservation(**self.current_email)
        return StepResult(
            observation=obs,
            reward=0.0,
            done=False,
            info={"task": self.task_name}
        )
    async def step(self, action: EmailAction) -> StepResult:
        self.step_idx += 1
        self.current_email = self.emails[self.step_idx % len(self.emails)]
        gt_label = self.current_email["label"]
        gt_priority = self.current_email["priority"]
        gt_action = self.current_email["action"]
        label_reward = 1.0 if action.label == gt_label else 0.0
        priority_reward = 1.0 - abs(action.priority - gt_priority)
        action_reward = 1.0 if action.action == gt_action else 0.0
        if self.task_name == "easy":
            reward = label_reward
        elif self.task_name == "medium":
            reward = 0.6 * label_reward + 0.4 * priority_reward
        else:  
            reward = (
                0.4 * label_reward +
                0.3 * priority_reward +
                0.3 * action_reward
            )
        done = self.step_idx >= self.max_steps
        obs = EmailObservation(**self.current_email)
        return StepResult(
            observation=obs,
            reward=float(reward),
            done=done,
            info={
                "task": self.task_name,
                "label_reward": label_reward,
                "priority_reward": priority_reward,
                "action_reward": action_reward
            }
        )
    async def state(self):
        return {
            "step": self.step_idx,
            "task": self.task_name,
            "email": self.current_email
        }
    async def close(self):
        pass