from fastapi import FastAPI, HTTPException, Header, Depends
from pydantic import BaseModel
import os
import json
from datetime import datetime
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

# IMPORT YOUR NEW WORKFLOW
from workflow import run_workflow, AIAnalysis

load_dotenv()

CONTACT_NUMBER = os.getenv("CONTACT_NUMBER", "911")

class HealthLogPayload(BaseModel):
    prompt: str
    note_id: str
    timestamp: str

app = FastAPI(title="VitalVoice Backend")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins (perfect for hackathons)
    allow_credentials=True,
    allow_methods=["*"],  # Allows POST, GET, etc.
    allow_headers=["*"],  # Allows Authorization headers
)

def save_health_log(data: Dict[str, Any]):
    filename = "health_log.json"
    logs = []
    if os.path.exists(filename):
        try:
            with open(filename, "r") as f:
                logs = json.loads(f.read() or "[]")
        except json.JSONDecodeError:
            pass 
    logs.append(data)
    with open(filename, "w") as f:
        json.dump(logs, f, indent=2)

async def verify_token(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid Authorization Header")
    return authorization.split(" ")[1]

@app.post("/webhook")
async def webhook(payload: HealthLogPayload, token: str = Depends(verify_token)):
    print(f"Received webhook for note_id: {payload.note_id}")
    
    # 1. CALL THE WORKFLOW (Clean Code!)
    analysis = run_workflow(payload.prompt)
    
    # 2. Execute Action (Emergency Alert)
    if analysis.triage_level.upper() == "RED":
        print(f"\n\n🚨 EMERGENCY ALERT SENT TO [{CONTACT_NUMBER}] 🚨\nUser needs immediate assistance!\nVitals: {analysis.vitals}\n")
    
    # 3. Save Data
    full_record = {
        "raw_data": payload.model_dump(),
        "analysis": analysis.model_dump(),
        "processed_at": datetime.now().isoformat()
    }
    save_health_log(full_record)
    
    return {"status": "success", "analysis": analysis}

@app.get("/")
def health_check():
    return {"status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)