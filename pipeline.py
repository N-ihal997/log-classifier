"""
pipeline.py
-----------
The main classification pipeline.

Flow:
  1. Try Regex classifier first (fast, free, deterministic)
  2. If result is 'Unknown' → fall back to LLM (Groq)

This is the single function your app/API will call.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from classifier.regex_classifier import classify_with_regex
from classifier.llm_classifier import classify_with_llm


def classify_log(log: str) -> dict:
    """
    Classify a log message using the hybrid pipeline.

    Args:
        log: raw log message string

    Returns:
        dict with:
            - label      : final predicted category
            - method     : 'regex' or 'llm'
            - confidence : 'high' (regex) or 'medium' (llm)
            - reasoning  : explanation (only for llm results)
    """
    print(f"\n🔍 Classifying: {log[:70]}...")

    # --- Step 1: Try Regex ---
    regex_result = classify_with_regex(log)

    if regex_result["label"] != "Unknown":
        print(f"   ✅ Regex matched → {regex_result['label']}")
        return regex_result

    # --- Step 2: Fall back to LLM ---
    print(f"   ❓ Regex couldn't classify → sending to LLM...")
    llm_result = classify_with_llm(log)
    print(f"   🤖 LLM classified → {llm_result['label']}")

    return llm_result


# --- Test the full pipeline ---
if __name__ == "__main__":
    test_logs = [
        # These should be caught by regex (fast path)
        "Multiple login failures on user account 1234",
        "CPU usage at 95% on production server",
        "NullPointerException at line 88 in OrderService",

        # These are tricky — should fall to LLM
        "Connection pool exhausted after 30 retries on db-replica-2",
        "Rate limit exceeded: 1000 requests per minute threshold hit",
        "Worker thread deadlock detected in transaction manager",
    ]

    print("=" * 65)
    print("  HYBRID PIPELINE TEST — Regex + LLM")
    print("=" * 65)

    for log in test_logs:
        result = classify_log(log)
        method_icon = "⚡" if result["method"] == "regex" else "🤖"
        print(f"   {method_icon} [{result['method'].upper()}] → {result['label']}")
        print()
