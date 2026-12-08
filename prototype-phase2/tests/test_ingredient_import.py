import json
import tempfile
import unittest
from pathlib import Path

from import_ingredient_sources import ODS_ENTRY_KEYS, PSYLLIUM_URL, import_sources


class IngredientImportTests(unittest.TestCase):
    def test_import_maps_folate_and_preserves_separate_unimmap_amounts(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            ingredients = []
            supplements = {}
            for ingredient_id, entry_keys in ODS_ENTRY_KEYS.items():
                ingredients.append(
                    {
                        "id": ingredient_id,
                        "name": ingredient_id,
                        "priority": "unimmap_core" if ingredient_id == "folic-acid" else "reference",
                        "unimmap_amount": (
                            {"value": 400, "unit": "mcg", "source_id": "unimmap"}
                            if ingredient_id == "folic-acid"
                            else None
                        ),
                        "reference_url": (
                            "https://ods.od.nih.gov/factsheets/Folate-HealthProfessional/"
                            if ingredient_id == "folic-acid"
                            else "https://ods.od.nih.gov/factsheets/"
                        ),
                    }
                )
                for entry_key in entry_keys:
                    versions = supplements.setdefault(entry_key, {}).setdefault("versions", {})
                    version_name = (
                        "Consumer"
                        if ingredient_id == "chromium" and entry_key == "chromium"
                        else "HealthProfessional"
                    )
                    versions[version_name] = {
                        "url": f"https://ods.od.nih.gov/factsheets/{entry_key}-{version_name}/",
                        "title": entry_key,
                        "sections": [{"heading": "Overview", "content": f"{entry_key} passage."}],
                    }
                    if ingredient_id != "chromium":
                        versions["Consumer"] = {
                            "url": f"https://ods.od.nih.gov/factsheets/{entry_key}-Consumer/",
                            "title": entry_key,
                            "sections": [{"heading": "Overview", "content": f"{entry_key} passage."}],
                        }
            ingredients.append(
                {
                    "id": "psyllium",
                    "name": "Psyllium",
                    "unimmap_amount": None,
                    "reference_url": PSYLLIUM_URL,
                }
            )
            catalogue = {"schema_version": "1.0.0", "ingredients": ingredients}
            export = {
                "metadata": {"source_url": "https://ods.od.nih.gov/factsheets/list-all/"},
                "supplements": supplements,
            }
            catalogue_path = root / "catalogue.json"
            export_path = root / "ods.json"
            catalogue_path.write_text(json.dumps(catalogue), encoding="utf-8")
            export_path.write_text(json.dumps(export), encoding="utf-8")

            result = import_sources(export_path, catalogue_path, root / "output")
            enriched = json.loads(
                (root / "output" / "catalogue" / "ingredient-catalogue.json").read_text(
                    encoding="utf-8"
                )
            )
            by_id = {ingredient["id"]: ingredient for ingredient in enriched["ingredients"]}

            self.assertEqual(result["catalogue_records"], 30)
            self.assertEqual(result["ods_mapped_ingredients"], 29)
            self.assertEqual(result["ods_uncovered_ingredients"], 1)
            self.assertEqual(result["ods_factsheet_documents"], 58)
            self.assertEqual(by_id["folic-acid"]["ods_mapping"]["entry_keys"], ["Folate"])
            self.assertEqual(
                by_id["folic-acid"]["unimmap_amount"],
                {"value": 400, "unit": "mcg", "source_id": "unimmap"},
            )
            self.assertEqual(
                by_id["psyllium"]["ods_mapping"]["external_reference"]["url"],
                PSYLLIUM_URL,
            )
            self.assertEqual(by_id["psyllium"]["examine_mapping_status"], "awaiting_sol_json")
            self.assertIn("verify", by_id["folic-acid"]["unimmap_amount_review_status"])
            self.assertTrue(
                (root / "output" / "ods" / "ingredient-factsheets" / "folic-acid-consumer.md").is_file()
            )


if __name__ == "__main__":
    unittest.main()
