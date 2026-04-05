from abc import ABC, abstractmethod
from typing import Any, Dict, Tuple

class BaseEnv(ABC):
    @abstractmethod
    async def reset(self) -> Any:
        pass
    @abstractmethod
    async def step(self, action: Any) -> Any:
        pass
    @abstractmethod
    async def state(self) -> Dict[str, Any]:
        pass
    @abstractmethod
    async def close(self) -> None:
        pass
