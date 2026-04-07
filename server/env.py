class EmailTriageEnv:
    def __init__(self, emails, task_name="easy"):
        self.emails = emails
        self.task_name = task_name
        self.current_index = 0

    async def reset(self):
        self.current_index = 0
        return self._get_obs()

    async def step(self, action):
        reward = self._compute_reward(action)
        self.current_index += 1
        done = self.current_index >= len(self.emails)
        return {
            "observation": self._get_obs(),
            "reward": reward,
            "done": done,
            "info": {}
        }

    def _get_obs(self):
        return self.emails[self.current_index]

    def _compute_reward(self, action):
        return 0.5  