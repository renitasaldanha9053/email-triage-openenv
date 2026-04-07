---
title: Email Triage OpenEnv
emoji: 📧
colorFrom: blue
colorTo: green
sdk: docker
app_file: server.py
pinned: false
---

# Email Triage OpenEnv

A real-world OpenEnv environment simulating email classification and prioritization.

## Tasks
- Easy: Basic spam detection
- Medium: Priority classification
- Hard: Phishing + escalation decisions

## API
- POST /reset
- POST /step

## Tech
- FastAPI
- OpenEnv
- Docker

#### Setup & Usage

### 1. Build Docker Image

```bash
docker build -t email-env .
```

---

### 2. Run Environment Server

```bash
docker run -p 8000:7860 email-env
```

The environment will be available at:

```
http://localhost:8000
```

---

### 3. Test API Endpoints

#### Reset Environment

```bash
curl -X POST http://localhost:8000/reset
```

#### Take a Step

```bash
curl -X POST http://localhost:8000/step \
  -H "Content-Type: application/json" \
  -d '{"label":"spam","priority":0.1,"action":"archive"}'
```

---

### 4. Run Baseline Inference

Make sure you have your Hugging Face token set:

```bash
docker run -e HF_TOKEN=your_token email-env python inference.py
```

This will:

* Run the agent against the environment
* Output structured logs (`[START]`, `[STEP]`, `[END]`)
* Produce a reproducible score

---

### 5. Example Output

```
[START] task=hard env=email-triage-openenv model=Qwen/Qwen2.5-72B-Instruct
[STEP] step=1 action={"label":"spam","priority":0.1,"action":"archive"} reward=0.12 done=false error=null
[STEP] step=2 action={"label":"important","priority":0.8,"action":"respond"} reward=0.30 done=false error=null
[STEP] step=3 action={"label":"spam","priority":0.1,"action":"archive"} reward=0.54 done=false error=null
[STEP] step=4 action={"label":"normal","priority":0.5,"action":"archive"} reward=0.17 done=false error=null
[STEP] step=5 action={"label":"important","priority":1.0,"action":"escalate"} reward=0.58 done=true error=null
[END] success=false steps=5 score=0.341 rewards=0.12,0.30,0.54,0.17,0.58
```
