# VitalVoice Backend

Backend service for the **VitalVoice - The Human Health Orchestrator** (Alpha AI x SpeakSpace Hackathon).

## Overview
This FastAPI service acts as the brain of the system. It receives spoken health logs, orchestrates analysis via Google Gemini AI, and triggers alerts/logs actions based on triage levels.

## Tech Stack
- **Python 3.10+**
- **FastAPI** (API Framework)
- **Google Gemini API** (AI Intelligence)
- **Uvicorn** (ASGI Server)

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Variables**
   Copy the example env file and add your API Key:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and paste your `GEMINI_API_KEY`. Get one [here](https://makersuite.google.com/app/apikey).

## How to Run

Start the server:
```bash
uvicorn main:app --reload
```
Server will be running at `http://localhost:8000`.

## How to Test

### 1. Health Check
```bash
curl http://localhost:8000/
```

### 2. Submit a Health Log (Webhook)
Test with a "Red" triage scenario:
```bash
curl -X POST http://localhost:8000/webhook \
  -H "Authorization: Bearer my-secret-token" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "I am having severe chest pain and my left arm is numb. I feel dizzy.",
    "note_id": "test-note-001",
    "timestamp": "2023-10-27T10:00:00Z"
  }'
```

**Expected Output:**
- JSON response with `status: success` and AI analysis.
- **Console Log**: "🚨 EMERGENCY ALERT SENT..."
- **File**: Check `health_log.json` for the saved record.
