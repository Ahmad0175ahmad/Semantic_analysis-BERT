from fastapi import FastAPI
from pydantic import BaseModel
from transformers import BertTokenizer, BertForSequenceClassification
import torch

# ── 1. Initialize FastAPI app
app = FastAPI(
    title="Sentiment Analysis API",
    description="BERT fine-tuned on IMDB — Positive/Negative sentiment",
    version="1.0"
)

# ── 2. Load model and tokenizer once at startup
MODEL_PATH = "app/model"   # path to your downloaded model folder

tokenizer = BertTokenizer.from_pretrained(MODEL_PATH)
model     = BertForSequenceClassification.from_pretrained(MODEL_PATH)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model  = model.to(device)
model.eval()   # always set eval mode for inference

print(f"Model loaded on {device} ✅")

# ── 3. Define what the request body looks like
class ReviewRequest(BaseModel):
    text: str

# ── 4. Define what the response looks like
class SentimentResponse(BaseModel):
    text: str
    sentiment: str        # "Positive" or "Negative"
    confidence: float     # e.g. 0.97
    label: int            # 0 or 1

# ── 5. Health check endpoint
@app.get("/")
def health_check():
    return {"status": "API is running ✅", "model": "BERT Sentiment"}

# ── 6. Prediction endpoint
@app.post("/predict", response_model=SentimentResponse)
def predict(request: ReviewRequest):

    # Tokenize input text
    inputs = tokenizer(
        request.text,
        return_tensors="pt",    # return PyTorch tensors
        truncation=True,
        padding=True,
        max_length=256
    )

    # Move inputs to same device as model
    inputs = {k: v.to(device) for k, v in inputs.items()}

    # Get prediction
    with torch.no_grad():
        outputs = model(**inputs)

    # Convert logits to probabilities
    probabilities = torch.softmax(outputs.logits, dim=-1)

    # Get predicted class and confidence
    predicted_label = torch.argmax(probabilities, dim=-1).item()
    confidence      = probabilities[0][predicted_label].item()
    sentiment       = "Positive" if predicted_label == 1 else "Negative"

    return SentimentResponse(
        text=request.text,
        sentiment=sentiment,
        confidence=round(confidence, 4),
        label=predicted_label
    )