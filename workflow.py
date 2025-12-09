import os
import json
import google.generativeai as genai
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

# Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GENAI_CONFIGURED = False

if GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        GENAI_CONFIGURED = True
    except Exception as e:
        print(f"Warning: Failed to configure Gemini API: {e}")

# Define the models here so they can be reused
class AIAnalysis(BaseModel):
    symptoms: List[str]
    vitals: Dict[str, Any]
    triage_level: str  # Green, Yellow, Red
    actionable_advice: str

def _mock_response(reason: str) -> AIAnalysis:
    """Returns a safe fallback if AI fails"""
    return AIAnalysis(
        symptoms=["Error processing text"],
        vitals={},
        triage_level="Yellow",
        actionable_advice=f"System checks required. Reason: {reason}"
    )

def run_workflow(text: str) -> AIAnalysis:
    """
    The 'Brain' of the operation. 
    Connects to Google Gemini to parse the voice note.
    """
    if not GENAI_CONFIGURED:
        return _mock_response("Gemini API Key missing or invalid configuration.")

    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        # This prompt is the 'Innovation' part of your project
        prompt = f"""
        Analyze the following health log text. Extract symptoms, vitals, determine a triage level (Green/Yellow/Red), and provide actionable advice.
        
        Text: "{text}"
        
        Respond ONLY with a valid JSON object in this format:
        {{
            "symptoms": ["list", "of", "strings"],
            "vitals": {{"heart_rate": 120, "bp": "120/80"}}, 
            "triage_level": "Green/Yellow/Red",
            "actionable_advice": "One sentence summary"
        }}
        """
        response = model.generate_content(prompt)
        
        # Clean up code blocks if the AI adds them
        cleaned_text = response.text.replace('`json', '').replace('`', '').strip()
        analysis_dict = json.loads(cleaned_text)
        
        return AIAnalysis(**analysis_dict)

    except Exception as e:
        print(f"AI Analysis Failed: {e}")
        return _mock_response(f"AI processing error: {str(e)}")
