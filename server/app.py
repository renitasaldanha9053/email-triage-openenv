from fastapi import FastAPI
from server.env import EmailTriageEnv
import json

app = FastAPI()

with open("data/emails.json") as f:
    emails = json.load(f)

env = EmailTriageEnv(emails)

@app.post("/reset")
async def reset():
    result = await env.reset()
    return {
        "status": "ok",
        "task": env.task_name,
        "observation": result.observation.dict()
    }

@app.post("/step")
async def step(action: dict):
    result = await env.step(action)
    return {
        "observation": result.observation.dict(),
        "reward": result.reward,
        "done": result.done,
        "info": result.info
    }