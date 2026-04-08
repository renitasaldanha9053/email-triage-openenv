from fastapi import FastAPI
from server.env import EmailTriageEnv
app = FastAPI()
env = EmailTriageEnv()
@app.get("/")
def home():
    return {"status": "ok"}
@app.post("/reset")
async def reset(task: str = "easy"):
    return await env.reset(task)
@app.post("/step")
async def step(action: dict):
    return await env.step(action)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)