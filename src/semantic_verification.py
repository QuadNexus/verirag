
import torch
from functools import lru_cache
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)

MODEL_NAME = "cross-encoder/nli-deberta-v3-small"


@lru_cache(maxsize=1)
def load_nli_model():

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME
    )

    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME
    )

    model.eval()

    return tokenizer, model


def semantic_compare(
    trusted_text,
    candidate_text,
    threshold=0.80
):

    tokenizer, model = load_nli_model()

    inputs = tokenizer(
        trusted_text,
        candidate_text,
        return_tensors="pt",
        truncation=False
    )

    # Avoid silently truncating important evidence.
    if inputs["input_ids"].shape[1] > 512:
        return {
            "label": "unknown",
            "confidence": None,
            "contradiction": None,
            "consistency_score": None,
            "reason": "Passage pair exceeds token limit"
        }

    with torch.inference_mode():

        logits = model(**inputs).logits

        probabilities = torch.softmax(
            logits, dim=-1
        )[0]

    scores = {
        str(model.config.id2label[i]).lower():
        float(probabilities[i])
        for i in range(len(probabilities))
    }

    label = max(scores, key=scores.get)
    confidence = scores[label]

    contradiction = None
    consistency_score = None

    if confidence >= threshold:

        if label == "contradiction":
            contradiction = True
            consistency_score = 0.0

        elif label == "entailment":
            contradiction = False
            consistency_score = 1.0

    return {
        "label": label,
        "confidence": round(confidence, 4),
        "scores": scores,
        "contradiction": contradiction,
        "consistency_score": consistency_score
    }
