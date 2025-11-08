# app.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
import logging

logging.basicConfig(level=logging.INFO)
LOG = logging.getLogger("kavach")

# --- Model config ---
MODEL_NAME = "GroNLP/hateBERT"   # or unitary/toxic-bert if available
MODEL_THRESHOLD = 0.65           # only treat as toxic if score >= this
KEYWORD_LIST = [
    "stupid", "idiot", "i hate you", "hate you", "dumb", "kill you",
    "bastard", "ugly", "shut up", "moron"
]

LOG.info("Loading model... (may take a while on first run)")
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
nlp = pipeline("text-classification", model=model, tokenizer=tokenizer)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TextIn(BaseModel):
    text: str

def keyword_flag(text: str) -> bool:
    t = text.lower()
    return any(k in t for k in KEYWORD_LIST)

@app.get("/")
async def root():
    return {"message": "Kavach AI Backend (hybrid) running"}

@app.post("/analyze")
async def analyze_text(data: TextIn):
    text = data.text or ""
    # 1) Quick keyword check (high precision)
    if keyword_flag(text):
        LOG.info(f"Keyword match -> TOXIC for: {text!r}")
        return {"label": "Toxic", "confidence": 0.99, "blurred_text": "█" * len(text)}

    # 2) Model prediction
    pred = nlp(text)[0]  # example: {'label': 'TOXIC', 'score': 0.87}
    model_label = pred.get("label", "").lower()
    score = float(pred.get("score", 0.0))

    LOG.info(f"Model predicted: label={model_label} score={score:.3f} for: {text!r}")

    # Decide toxic only if model indicates toxicity AND score >= threshold
    # Different models use different label strings; check common ones:
    toxic_marker = any(tok in model_label for tok in ["toxic", "hate", "offensive", "abuse", "hate_speech"])

    if toxic_marker and score >= MODEL_THRESHOLD:
        return {"label": "Toxic", "confidence": score, "blurred_text": "█" * len(text)}
    else:
        return {"label": "Benign", "confidence": score, "blurred_text": text}
