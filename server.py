from fastapi import FastAPI
import json
import os
from env.email_env import EmailTriageEnv

app = FastAPI()
TASK_NAME = os.getenv("TASK_NAME", "hard")
with open("data/emails.json") as f:
    emails = json.load(f)
env = EmailTriageEnv(emails, task_name=TASK_NAME)

@app.post("/reset")
async def reset():
    result = await env.reset()
    return {
        "status": "ok",
        "task": TASK_NAME,
        "observation": result.observation.dict()
    }