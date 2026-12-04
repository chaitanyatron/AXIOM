
import json
import time
from pathlib import Path

from sklearn.metrics import classification_report
from sklearn.metrics import accuracy_score

from engine.contradiction import analyze_contradictions


dataset = json.loads(
    Path("data/benchmark.json").read_text(
        encoding="utf-8"
    )
)

pairs = []

for item in dataset:

    pairs.append({
        "claim_a": {
            "claim": item["claim_a"],
            "source": "Synthetic Paper A",
            "evidence": item["claim_a"],
            "evidence_verified": True
        },
        "claim_b": {
            "claim": item["claim_b"],
            "source": "Synthetic Paper B",
            "evidence": item["claim_b"],
            "evidence_verified": True
        },
        "similarity": 1.0
    })

print("AXIOM — Benchmark Evaluation")
print("=" * 50)

start = time.perf_counter()

results = analyze_contradictions(
    pairs,
    max_pairs=len(pairs)
)

elapsed = time.perf_counter() - start

predictions = {
    result["pair_id"]: result["classification"]
    for result in results
}

expected = []
predicted = []

for i, item in enumerate(dataset):

    actual = predictions.get(i, "NO_RESULT")

    expected.append(item["expected"])
    predicted.append(actual)

    print(f"\nTest {i + 1}")
    print("Expected:", item["expected"])
    print("Predicted:", actual)
    print(
        "PASS" if actual == item["expected"]
        else "FAIL"
    )

accuracy = accuracy_score(expected, predicted)

print("\n" + "=" * 50)
print(f"Accuracy: {accuracy * 100:.2f}%")
print(f"Execution time: {elapsed:.2f} seconds")

print("\nClassification Report:\n")

print(
    classification_report(
        expected,
        predicted,
        zero_division=0
    )
)

report = {
    "dataset_type": "synthetic_smoke_test",
    "total_tests": len(dataset),
    "accuracy": accuracy,
    "execution_time_seconds": elapsed,
    "expected": expected,
    "predicted": predicted
}

Path("data/benchmark_results.json").write_text(
    json.dumps(report, indent=4),
    encoding="utf-8"
)

print("\nBenchmark report saved.")
