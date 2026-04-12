from fastapi import FastAPI
import json
from server.env import EmailTriageEnv

app = FastAPI()

with open("data/emails.json") as f:
    EMAILS = json.load(f)

env = EmailTriageEnv(EMAILS)


@app.get("/")
def home():
    return {"status": "ok"}


@app.post("/reset")
async def reset(task: str = "easy"):
    return await env.reset(task)


@app.post("/step")
async def step(action: dict):
    return await env.step(action)


def main():
    import uvicorn
    uvicorn.run("server.app:app", host="0.0.0.0", port=7860)


if __name__ == "__main__":
    main()