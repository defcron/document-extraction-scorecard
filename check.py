import argparse
from collections import Counter
import json
from pathlib import Path
import sys

FIELDS = ("vendor_id", "currency", "total_minor")


def records(path):
    with path.open(encoding="utf-8") as source:
        rows = json.load(source)
    if not isinstance(rows, list):
        raise ValueError(f"{path}: expected a JSON array")
    for entry in rows:
        if not isinstance(entry, dict):
            raise ValueError(f"{path}: expected a JSON object for each row")
        document = entry.get("document_id")
        if not isinstance(document, str) or not document.strip():
            raise ValueError(f"{path}: every row needs a stable document_id")
        for field in FIELDS[:-1]:
            if not isinstance(entry.get(field), str) or not entry[field].strip():
                raise ValueError(f"{path}: {document} needs a nonempty {field}")
        if type(entry.get("total_minor")) is not int:
            raise ValueError(f"{path}: {document} needs integer total_minor")
    return rows


def score(expected, observed):
    truth = {row["document_id"]: row for row in expected}
    if not truth or len(expected) != len(truth):
        raise ValueError("answer key requires at least one row and unique document IDs")
    counts = Counter(row["document_id"] for row in observed)
    single_reports = {
        row["document_id"]: row for row in observed if counts[row["document_id"]] == 1
    }
    correct = dict.fromkeys(FIELDS, 0)
    mismatches = []
    for document in sorted(truth.keys() & single_reports.keys()):
        for field in FIELDS:
            wanted = truth[document][field]
            got = single_reports[document][field]
            if wanted == got:
                correct[field] += 1
            else:
                mismatches.append({"document_id": document, "field": field, "expected": wanted, "observed": got})

    return {
        "expected_count": len(truth),
        "distinct_expected_found": len(truth.keys() & counts.keys()),
        "field_correct_count": correct,
        "missing": sorted(truth.keys() - counts.keys()),
        "unexpected": sorted(counts.keys() - truth.keys()),
        "duplicates": {key: count for key, count in sorted(counts.items()) if count > 1},
        "mismatches": mismatches,
    }


def main():
    parser = argparse.ArgumentParser(description="Score document extraction against a synthetic answer key.")
    parser.add_argument("answer_key", type=Path)
    parser.add_argument("observed", type=Path)
    args = parser.parse_args()
    try:
        report = score(records(args.answer_key), records(args.observed))
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(report, indent=2))
    return int(any(report[field] for field in ("missing", "unexpected", "duplicates", "mismatches")))


if __name__ == "__main__":
    sys.exit(main())
