"""
llm_classifier.py
-----------------
Uses Groq-hosted LLM (Deepseek/Qwen) to classify log messages
that the regex classifier couldn't handle (returned 'Unknown').

This is the FALLBACK layer in our pipeline:
  Regex → (Unknown?) → LLM Classifier
"""

import os
from groq import Groq
from dotenv import load_dotenv

# Load your API key from the .env file
load_dotenv()

# Valid categories our system supports
VALID_LABELS = [
    "Security Alert",
    "Resource Usage",
    "Workflow Error",
    "Bug/Exception",
    "General Info",
]

# Initialize Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def classify_with_llm(log: str) -> dict:
    """
    Send a log message to the LLM and get a classification back.

    Returns:
        dict with keys:
            - 'label'      : one of the 5 categories (or 'Unknown')
            - 'confidence' : 'medium' (LLM is good but not perfect)
            - 'method'     : 'llm'
            - 'reasoning'  : short explanation from the LLM
    """

    prompt = f"""You are a log classification expert. Classify the following log message into EXACTLY ONE of these categories:

1. Security Alert     - login failures, unauthorized access, breaches, suspicious activity
2. Resource Usage     - memory, CPU, disk, heap usage stats
3. Workflow Error     - task failures, queue issues, escalation problems, job errors
4. Bug/Exception      - exceptions, stack traces, runtime errors, null pointers
5. General Info       - server start/stop, connections, user activity, backups, config changes

Log message: "{log}"

Reply in this exact format (2 lines only):
Category: <category name>
Reason: <one short sentence why>
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100,
            temperature=0.1,  # low temperature = more consistent answers
        )

        raw_text = response.choices[0].message.content.strip()

        # Parse the response
        label = "Unknown"
        reasoning = ""

        for line in raw_text.splitlines():
            if line.startswith("Category:"):
                extracted = line.replace("Category:", "").strip()
                # Make sure it's one of our valid labels
                for valid in VALID_LABELS:
                    if valid.lower() in extracted.lower():
                        label = valid
                        break
            elif line.startswith("Reason:"):
                reasoning = line.replace("Reason:", "").strip()

        return {
            "label": label,
            "confidence": "medium",
            "method": "llm",
            "reasoning": reasoning,
        }

    except Exception as e:
        return {
            "label": "Unknown",
            "confidence": None,
            "method": "llm",
            "reasoning": f"LLM error: {str(e)}",
        }


# --- Quick test when run directly ---
if __name__ == "__main__":
    # These are tricky logs that regex might miss
    test_logs = [
        "Connection pool exhausted after 30 retries on db-replica-2",
        "Suspicious spike in outbound traffic from container pod-7f8x",
        "Worker thread deadlock detected in transaction manager",
        "User session expired after 30 minutes of inactivity",
        "Rate limit exceeded: 1000 requests per minute threshold hit",
    ]

    print("=" * 60)
    print("LLM CLASSIFIER — TEST RUN (using Groq)")
    print("=" * 60)

    for log in test_logs:
        print(f"\n📋 Log: {log}")
        result = classify_with_llm(log)
        print(f"   Label     : {result['label']}")
        print(f"   Reasoning : {result['reasoning']}")
        print(f"   Method    : {result['method']}")
