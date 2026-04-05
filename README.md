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