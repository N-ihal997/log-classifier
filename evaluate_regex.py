"""
evaluate_regex.py
-----------------
Runs the regex classifier against sample_logs.csv and prints
a detailed accuracy report so you can see exactly where it works
and where it falls short.
"""

import csv
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from classifier.regex_classifier import classify_with_regex

def evaluate():
    csv_path = os.path.join(os.path.dirname(__file__), "data", "sample_logs.csv")

    results = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            log = row["log"].strip().strip('"')
            true_label = row["label"].strip()
            prediction = classify_with_regex(log)
            predicted_label = prediction["label"]
            correct = predicted_label == true_label
            results.append({
                "log": log,
                "true": true_label,
                "predicted": predicted_label,
                "correct": correct,
                "pattern": prediction.get("matched_pattern", ""),
            })

    # --- Summary ---
    total = len(results)
    correct = sum(1 for r in results if r["correct"])
    unknown = sum(1 for r in results if r["predicted"] == "Unknown")

    print("=" * 70)
    print("  REGEX CLASSIFIER — EVALUATION REPORT")
    print("=" * 70)
    print(f"  Total samples : {total}")
    print(f"  Correct       : {correct}  ({correct/total*100:.1f}%)")
    print(f"  Wrong         : {total - correct - unknown}")
    print(f"  Unknown       : {unknown}")
    print("=" * 70)

    # Per-category breakdown
    categories = sorted(set(r["true"] for r in results))
    print("\n📊 Per-Category Accuracy:")
    for cat in categories:
        cat_results = [r for r in results if r["true"] == cat]
        cat_correct = sum(1 for r in cat_results if r["correct"])
        print(f"  {cat:<20} {cat_correct}/{len(cat_results)}", end="")
        if cat_correct == len(cat_results):
            print("  ✅")
        else:
            print("  ⚠️")

    # Failures
    failures = [r for r in results if not r["correct"]]
    if failures:
        print(f"\n❌ Failed Cases ({len(failures)}):")
        for r in failures:
            print(f"\n  Log      : {r['log'][:70]}")
            print(f"  Expected : {r['true']}")
            print(f"  Got      : {r['predicted']}")
    else:
        print("\n🎉 All samples classified correctly!")

    print("\n" + "=" * 70)

if __name__ == "__main__":
    evaluate()
