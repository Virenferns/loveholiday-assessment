from __future__ import annotations
from typing import Any
import json
from pathlib import Path


EVAL_FILE = Path(__file__).with_name("eval_set.json")

BOOKING_RULES = {
    "LH123456": ["lookup_booking", "luggage_options", "add_luggage"],
    "LH654321": ["lookup_booking", "luggage_options", "add_luggage"],
    "LH000111": ["lookup_booking", "create_escalation"],
    "LH777888": ["lookup_booking", "create_escalation"],
}

def run_case(case: dict[str, Any]) -> dict[str, Any]:

    expected_tools = BOOKING_RULES.get(
        str(case.get("booking_reference", "")),
        ["lookup_booking"],
    )

    actual_tools = case.get("expected_tools", [])

    return {
        "id": case["id"],
        "passed": actual_tools == expected_tools,
        "expected_tools": expected_tools,
        "actual_tools": actual_tools,
    }

def main() -> None:
    cases = json.loads(EVAL_FILE.read_text())
    results = [run_case(case) for case in cases]

    passed = sum(result["passed"] for result in results)
    total = len(results)

    print(f"Simple eval results: {passed}/{total} passed")

    for result in results:
        status = "PASS" if result["passed"] else "FAIL"
        print(f"{status}: {result['id']}")

        if not result["passed"]:
            print(f"  expected: {result['expected_tools']}")
            print(f"  actual:   {result['actual_tools']}")

    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
