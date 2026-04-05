# Email Triage OpenEnv

## Overview
Simulates real-world email triage workflow for AI agents.

## Tasks
- Easy: classification
- Medium: classification + priority
- Hard: full triage (label + priority + action)

## Action Space
- label: spam | important | normal
- priority: float [0,1]
- action: archive | respond | escalate

## Reward
Dense reward based on:
- classification accuracy
- priority estimation
- correct action

## Run
```bash
docker build -t email-env .
docker run email-env