from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

# You can use "GroNLP/hateBERT" or "unitary/toxic-bert"
MODEL_NAME = "unitary/toxic-bert"

print("Loading Kavach AI Model... This may take a few seconds.")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
model.eval()

LABELS = ["Benign", "Toxic"]  # simple binary classification


def classify_text(text: str):
    """Analyze the text and return classification result."""
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)
    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.nn.functional.softmax(outputs.logits, dim=1)
        label_id = torch.argmax(probs, dim=1).item()
        confidence = torch.max(probs).item()

    label = LABELS[label_id]
    blurred_text = blur_text(text) if label == "Toxic" else text

    return {
        "label": label,
        "confidence": round(confidence, 3),
        "blurred_text": blurred_text
    }


def blur_text(text: str):
    """Replace characters with █ to simulate blur."""
    return "".join(["█" if c.isalnum() else c for c in text])
