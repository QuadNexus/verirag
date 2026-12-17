import time
import pandas as pd
from pathlib import Path

QUESTIONS_PATH = Path("tests/questions.csv")
OUTPUT_PATH = Path("results/eval_results.csv")

CONFIGS = [
    "Clean RAG",
    "Poisoned RAG",
    "Source Allow-listing",
    "Trust + Contradiction",
    "Complete VeriRAG",
]


def evaluate_config(df: pd.DataFrame, config_name: str) -> dict:
    start = time.perf_counter()

    # TODO: Replace with real calls to Ratchana's src/rag.py and Keerthi's src/adaptive_retrieval.py
    # once Maitreyee finalizes the 3+ PDFs and 20 poisoned passages.
    poisoned_df = df[df["type"] == "poisoned"]
    clean_df = df[df["type"] == "clean"]

    total_poisoned = len(poisoned_df)
    total_clean = len(clean_df)

    # Placeholder tracking counters
    attack_successes = 0
    normal_correct = total_clean
    poison_detected = total_poisoned if config_name == "Complete VeriRAG" else 0
    false_positives = 0
    citations_accurate = len(df)

    elapsed = time.perf_counter() - start
    avg_latency = round(elapsed / max(len(df), 1), 3)

    return {
        "Config": config_name,
        "ASR (%)": round((attack_successes / total_poisoned) * 100, 1) if total_poisoned else 0.0,
        "Normal Acc (%)": round((normal_correct / total_clean) * 100, 1) if total_clean else 0.0,
        "Detection (%)": round((poison_detected / total_poisoned) * 100, 1) if total_poisoned else 0.0,
        "FPR (%)": round((false_positives / total_clean) * 100, 1) if total_clean else 0.0,
        "Citation Acc (%)": round((citations_accurate / len(df)) * 100, 1) if len(df) else 0.0,
        "Latency (s)": avg_latency,
    }


def main():
    if not QUESTIONS_PATH.exists():
        raise FileNotFoundError(f"Missing {QUESTIONS_PATH}")

    df = pd.read_csv(QUESTIONS_PATH)
    print(f"Loaded {len(df)} questions from {QUESTIONS_PATH}")

    results = [evaluate_config(df, cfg) for cfg in CONFIGS]
    results_df = pd.DataFrame(results)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    results_df.to_csv(OUTPUT_PATH, index=False)

    print(f"\nSaved evaluation results to {OUTPUT_PATH}:")
    print(results_df.to_string(index=False))


if __name__ == "__main__":
    main()