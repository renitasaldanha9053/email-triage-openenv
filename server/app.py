from fastapi import FastAPI
from pydantic import BaseModel
import json
import os

from server.env import EmailTriageEnv


app = FastAPI()

# -------------------------
# LOAD DATA ONCE
# -------------------------
DATA_PATH = os.path.join("data", "emails.json")

with open(DATA_PATH, "r") as f:
    EMAILS = json.load(f)

env = EmailTriageEnv(EMAILS)


# -------------------------
# REQUEST MODEL (IMPORTANT)
# -------------------------
class ActionRequest(BaseModel):
    label: str
    priority: float = 0.5
    action: str = "archive"


# -------------------------
# HEALTH CHECK
# -------------------------
@app.get("/")
def home():
    return {"status": "ok"}


# -------------------------
# RESET (POST - validator)
# -------------------------
@app.post("/reset")
async def reset(task: str = "easy"):
    return await env.reset(task)


# -------------------------
# RESET (GET - browser fix)
# -------------------------
@app.get("/reset")
async def reset_get(task: str = "easy"):
    return await env.reset(task)


# -------------------------
# STEP
# -------------------------
@app.post("/step")
async def step(action: ActionRequest):
    return await env.step(action)


# -------------------------
# ENTRYPOINT (REQUIRED)
# -------------------------
def main():
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)


if __name__ == "__main__":
    main()