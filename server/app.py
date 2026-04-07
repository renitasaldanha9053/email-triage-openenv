from fastapi import FastAPI
import json
import os
import uvicorn
from server.env import EmailTriageEnv
app = FastAPI()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "..", "data", "emails.json")
with open(DATA_PATH) as f:
    emails = json.load(f)
env = EmailTriageEnv(emails)
@app.get("/")
def health():
    return {"status": "running"}
@app.post("/reset")
async def reset():
    result = await env.reset()
    return {
        "status": "ok",
        "task": env.task_name,
        "observation": result["observation"]
    }
@app.post("/step")
async def step(action: dict):
    result = await env.step(action)
    return {
        "observation": result["observation"],
        "reward": result["reward"],
        "done": result["done"],
        "info": result["info"]
    }
def main():
    uvicorn.run("server.app:app", host="0.0.0.0", port=7860)
if __name__ == "__main__":
    main()