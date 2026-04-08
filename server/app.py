from fastapi import FastAPI
from pydantic import BaseModel
import json
import os
from server.env import EmailTriageEnv
app = FastAPI()
DATA_PATH = os.path.join("data", "emails.json")
with open(DATA_PATH, "r") as f:
    EMAILS = json.load(f)
env = EmailTriageEnv(EMAILS)
class ActionRequest(BaseModel):
    label: str
    priority: float = 0.5
    action: str = "archive"
@app.get("/")
def home():
    return {"status": "ok"}
@app.post("/reset")
async def reset(task: str = "easy"):
    return await env.reset(task)
@app.get("/reset")
async def reset_get(task: str = "easy"):
    return await env.reset(task)
@app.post("/step")
async def step(action: ActionRequest):
    return await env.step(action)
def main():
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)
if __name__ == "__main__":
    main()