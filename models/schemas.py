from pydantic import BaseModel, Field
from typing import Literal, Optional, Dict, Any

class EmailObservation(BaseModel):
    email_id: str
    subject: str
    body: str
    sender: str
    timestamp: str

class EmailAction(BaseModel):
    label: Literal["spam", "important", "normal"]
    priority: float = Field(ge=0.0, le=1.0)
    action: Literal["archive", "respond", "escalate"]

class StepResult(BaseModel):
    observation: EmailObservation
    reward: float
    done: bool
    info: Dict[str, Any] = {}