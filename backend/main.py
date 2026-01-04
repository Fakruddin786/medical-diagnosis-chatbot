from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import json

app = FastAPI(title="Explainable Medical Diagnosis Chatbot")

# ---------------- CORS ----------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ---------------- Knowledge Base ----------------
with open("kb.json", "r") as f:
    KB = json.load(f)

SYMPTOM_SYNONYMS = KB["symptoms"]
DISEASES = KB["diseases"]

# ---------------- Models ----------------
class DiagnoseRequest(BaseModel):
    symptoms: List[str]
    mode: str  # forward / backward

class Diagnosis(BaseModel):
    disease: str
    score: int
    explanation: List[str]

# ---------------- Utility ----------------
def normalize(symptoms: List[str]):
    normalized = set()
    for s in symptoms:
        s = s.lower().strip()
        for key, syns in SYMPTOM_SYNONYMS.items():
            if s == key or s in syns:
                normalized.add(key)
    return normalized

# ---------------- Inference ----------------
def infer(symptoms: set):
    results = []

    for disease, rule in DISEASES.items():
        score = 0
        explanation = []

        # Required symptoms
        for r in rule.get("required", []):
            if r in symptoms:
                score += 2
                explanation.append(f"Matched required symptom: {r}")
            else:
                explanation.append(f"Missing required symptom: {r}")

        # Optional symptoms
        for o in rule.get("optional", []):
            if o in symptoms:
                score += 1
                explanation.append(f"Matched optional symptom: {o}")

        # Exclusion symptoms
        for ex in rule.get("excludes", []):
            if ex in symptoms:
                score -= 3
                explanation.append(f"Conflict with exclusion symptom: {ex}")

        if score > 0:
            results.append({
                "disease": disease,
                "score": score,
                "explanation": explanation
            })

    return sorted(results, key=lambda x: x["score"], reverse=True)

# ---------------- API ----------------
@app.post("/diagnose")
def diagnose(req: DiagnoseRequest):
    symptoms = normalize(req.symptoms)
    results = infer(symptoms)
    return {"results": results}
