"""Deterministic fixture for the reusable evaluation workflow contract."""

import json
import sys

from guild_example import greeting


def main() -> int:
    cases = [
        ("Guild", "Hello, Guild!"),
        (" AI Systems Guild ", "Hello, AI Systems Guild!"),
    ]
    correct = sum(greeting(value) == expected for value, expected in cases)
    score = correct / len(cases)
    print(json.dumps({"cases": len(cases), "passed": correct, "score": score}))
    return 0 if score == 1.0 else 1


if __name__ == "__main__":
    sys.exit(main())
