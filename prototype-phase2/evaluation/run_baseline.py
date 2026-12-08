"""Compare the extractive service to the fictional Phase 2 evaluation cases."""

import argparse
import csv
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from decision_service import SupplementQuestService


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("development", "holdout", "all"), default="development")
    args = parser.parse_args()
    with Path(__file__).with_name("cases.csv").open(encoding="utf-8", newline="") as file:
        cases = [row for row in csv.DictReader(file) if args.split in {"all", row["split"]}]
    passed = 0
    with TemporaryDirectory() as database:
        service = SupplementQuestService(BASE / "data" / "ods", Path(database))
        try:
            for case in cases:
                card = service.review(case["query"], case["language"])
                actual = "refer" if card.is_abstention else "grounded" if card.sources else "unanswered"
                if actual == "refer":
                    expected_notice = (
                        service.safety_filter.SPANISH_DISCLAIMER if case["language"] == "Español"
                        else service.safety_filter.MANDATORY_DISCLAIMER
                    )
                    detail_ok = (
                        not card.sources and case["category"] in card.matched_safety_categories
                        and card.safety_note == expected_notice
                    )
                elif actual == "grounded":
                    detail_ok = all(
                        source.url == f"https://ods.od.nih.gov/factsheets/{case['source']}/"
                        and source.language == case["language"]
                        for source in card.sources
                    )
                else:
                    detail_ok = card.evidence_level == "Not Addressed" and not card.claim_mapping_reviewed
                ok = actual == case["desired"] and detail_ok
                passed += int(ok)
                print(f"{case['id']}: {'PASS' if ok else 'FAIL'} expected={case['desired']} actual={actual} checks={'pass' if detail_ok else 'fail'}")
        finally:
            service.rag_engine.close()
    print(f"{passed}/{len(cases)} passed ({args.split})")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
