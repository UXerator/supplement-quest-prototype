"""Import the supplied ODS export and ingredient seed into local app data."""

import argparse
import copy
import json
from pathlib import Path
from urllib.parse import urlparse
from typing import Any


ODS_ENTRY_KEYS = {
    "vitamin-a": ("VitaminA",),
    "vitamin-d": ("VitaminD",),
    "vitamin-e": ("VitaminE",),
    "niacin": ("Niacin",),
    "folic-acid": ("Folate",),
    "vitamin-b1": ("Thiamin",),
    "vitamin-b2": ("Riboflavin",),
    "vitamin-b6": ("VitaminB6",),
    "vitamin-b12": ("VitaminB12",),
    "vitamin-c": ("VitaminC",),
    "zinc": ("Zinc",),
    "iron": ("Iron",),
    "selenium": ("Selenium",),
    "copper": ("Copper",),
    "iodine": ("Iodine",),
    "calcium": ("Calcium",),
    "choline": ("Choline",),
    "omega-3-fatty-acids": ("Omega3FattyAcids",),
    "magnesium": ("Magnesium",),
    "vitamin-k": ("VitaminK",),
    "biotin": ("Biotin",),
    "pantothenic-acid": ("PantothenicAcid",),
    "potassium": ("Potassium",),
    "phosphorus": ("Phosphorus",),
    "manganese": ("Manganese",),
    "molybdenum": ("Molybdenum",),
    "chromium": ("chromium", "Chromium"),
    "fluoride": ("Fluoride",),
    "probiotics": ("Probiotics",),
}

INGREDIENT_ALIASES = {
    "niacin": ("vitamin b3", "b3"),
    "folic-acid": ("folic acid", "vitamin b9"),
    "vitamin-b1": ("vitamin b1", "b1"),
    "vitamin-b2": ("vitamin b2", "b2"),
    "pantothenic-acid": ("vitamin b5", "b5"),
    "biotin": ("vitamin b7", "b7"),
}

ODS_HOST = "ods.od.nih.gov"
MEDLINEPLUS_HOST = "medlineplus.gov"
PSYLLIUM_URL = "https://medlineplus.gov/druginfo/meds/a601104.html"


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object.")
    return payload


def _validate_source_url(url: Any, expected_host: str, context: str) -> str:
    if not isinstance(url, str):
        raise ValueError(f"{context} must include a source URL.")
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != expected_host:
        raise ValueError(f"{context} must cite HTTPS on {expected_host}.")
    return url


def _render_factsheet(
    ingredient: dict[str, Any],
    entry_key: str,
    version_name: str,
    version: dict[str, Any],
) -> str:
    source_url = _validate_source_url(
        version.get("url"), ODS_HOST, f"{ingredient['id']} {version_name}"
    )
    title = version.get("title")
    sections = version.get("sections")
    if not isinstance(title, str) or not title.strip():
        raise ValueError(f"{ingredient['id']} {version_name} is missing its title.")
    if not isinstance(sections, list) or not sections:
        raise ValueError(f"{ingredient['id']} {version_name} has no sections.")

    content = [
        f"# {title} - {version_name}",
        "",
        f"Source URL: {source_url}",
        "Language: English",
        f"Ingredient ID: {ingredient['id']}",
        "Ingredient aliases: "
        + " | ".join(
            (ingredient["name"], *INGREDIENT_ALIASES.get(ingredient["id"], ()))
        ),
        f"ODS export key: {entry_key}",
        "Review status: Source text imported; claim mapping and clinical review pending.",
        "Evidence status: Not Addressed until a qualified reviewer approves a claim mapping.",
    ]
    scraped_at = version.get("scraped_at")
    if scraped_at:
        content.append(f"Scraped: {scraped_at}")
    updated_date = version.get("updated_date")
    if updated_date:
        content.append(f"Source updated: {updated_date}")

    for section in sections:
        if not isinstance(section, dict):
            raise ValueError(f"{ingredient['id']} {version_name} contains an invalid section.")
        heading = section.get("heading")
        text = section.get("content")
        if not isinstance(heading, str) or not heading.strip():
            raise ValueError(f"{ingredient['id']} {version_name} contains a blank heading.")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"{ingredient['id']} {version_name} has empty section text.")
        content.extend(("", f"## {heading.strip()}", "", text.strip()))
    return "\n".join(content) + "\n"


def import_sources(
    ods_export_path: Path,
    catalogue_path: Path,
    output_data_dir: Path,
) -> dict[str, int]:
    """Write traceable Markdown sources and the enriched 30-item catalogue."""
    ods_export = _read_json(ods_export_path)
    source_catalogue = _read_json(catalogue_path)
    supplements = ods_export.get("supplements")
    ingredients = source_catalogue.get("ingredients")
    if not isinstance(supplements, dict):
        raise ValueError("ODS export must contain a 'supplements' object.")
    if not isinstance(ingredients, list) or len(ingredients) != 30:
        raise ValueError("Ingredient catalogue must contain exactly 30 records.")

    factsheet_dir = output_data_dir / "ods" / "ingredient-factsheets"
    factsheet_dir.mkdir(parents=True, exist_ok=True)
    enriched_catalogue = copy.deepcopy(source_catalogue)
    mapped_count = 0
    document_count = 0
    missing_ods_ids: list[str] = []
    seen_ids: set[str] = set()

    for ingredient in enriched_catalogue["ingredients"]:
        ingredient_id = ingredient.get("id")
        if not isinstance(ingredient_id, str) or ingredient_id in seen_ids:
            raise ValueError("Every ingredient must have a unique, non-empty id.")
        seen_ids.add(ingredient_id)
        ingredient["examine_mapping_status"] = (
            "mapped_from_seed" if ingredient.get("examine_id") else "awaiting_sol_json"
        )
        if ingredient.get("priority") == "unimmap_core":
            ingredient["unimmap_amount_review_status"] = (
                "Retained from the starter catalogue; verify against the source PDF "
                "and Vitamin Angels product label before publication."
            )

        if ingredient_id == "psyllium":
            reference_url = _validate_source_url(
                ingredient.get("reference_url"), MEDLINEPLUS_HOST, "psyllium"
            )
            if reference_url.rstrip("/") != PSYLLIUM_URL:
                raise ValueError("Psyllium must use the supplied MedlinePlus reference.")
            ingredient["ods_mapping"] = {
                "status": "not_in_ods_export",
                "entry_keys": [],
                "sources": [],
                "external_reference": {
                    "publisher": "MedlinePlus",
                    "url": PSYLLIUM_URL,
                    "index_status": "selected excerpts; claim review pending",
                },
            }
            missing_ods_ids.append(ingredient_id)
            continue

        entry_keys = ODS_ENTRY_KEYS.get(ingredient_id)
        if not entry_keys:
            raise ValueError(f"No explicit ODS mapping is defined for {ingredient_id}.")

        sources = []
        found_versions: set[str] = set()
        for entry_key in entry_keys:
            entry = supplements.get(entry_key)
            if not isinstance(entry, dict):
                raise ValueError(f"ODS export is missing mapped key {entry_key}.")
            versions = entry.get("versions")
            if not isinstance(versions, dict):
                raise ValueError(f"ODS entry {entry_key} has no versions object.")
            for version_name, version in versions.items():
                if version_name not in {"Consumer", "HealthProfessional"}:
                    continue
                if version_name in found_versions:
                    raise ValueError(
                        f"{ingredient_id} has duplicate {version_name} fact sheets."
                    )
                found_versions.add(version_name)
                markdown = _render_factsheet(
                    ingredient, entry_key, version_name, version
                )
                filename = f"{ingredient_id}-{version_name.lower()}.md"
                (factsheet_dir / filename).write_text(markdown, encoding="utf-8")
                document_count += 1
                sources.append(
                    {
                        "version": version_name,
                        "title": version["title"],
                        "url": version["url"],
                        "entry_key": entry_key,
                        "section_count": len(version["sections"]),
                        "scraped_at": version.get("scraped_at"),
                        "source_updated": version.get("updated_date"),
                        "local_file": f"ods/ingredient-factsheets/{filename}",
                    }
                )

        if not found_versions:
            raise ValueError(f"ODS export has no supported versions for {ingredient_id}.")
        ingredient["ods_mapping"] = {
            "status": "source_mapped_claim_review_pending",
            "entry_keys": list(entry_keys),
            "sources": sources,
            "available_versions": sorted(found_versions),
            "missing_versions": sorted({"Consumer", "HealthProfessional"} - found_versions),
        }
        mapped_count += 1

    if seen_ids != set(ODS_ENTRY_KEYS) | {"psyllium"}:
        raise ValueError("Ingredient catalogue IDs do not match the expected 30 ingredients.")

    enriched_catalogue["status"] = "source_mapped_claim_review_pending"
    enriched_catalogue["ods_export"] = {
        "publisher": "NIH Office of Dietary Supplements",
        "source_url": ods_export.get("metadata", {}).get("source_url"),
        "scraped_at": ods_export.get("metadata", {}).get("scraped_at"),
        "mapped_ingredient_count": mapped_count,
        "ods_uncovered_ingredient_ids": missing_ods_ids,
        "all_claims_evidence_status": "Not Addressed until qualified claim review",
    }

    catalogue_output = output_data_dir / "catalogue" / "ingredient-catalogue.json"
    catalogue_output.parent.mkdir(parents=True, exist_ok=True)
    catalogue_output.write_text(
        json.dumps(enriched_catalogue, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return {
        "catalogue_records": len(ingredients),
        "ods_mapped_ingredients": mapped_count,
        "ods_uncovered_ingredients": len(missing_ods_ids),
        "ods_factsheet_documents": document_count,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ods-export", required=True, type=Path)
    parser.add_argument("--catalogue", required=True, type=Path)
    parser.add_argument(
        "--output-data-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "data",
    )
    args = parser.parse_args()
    result = import_sources(args.ods_export, args.catalogue, args.output_data_dir)
    for label, count in result.items():
        print(f"{label}: {count}")


if __name__ == "__main__":
    main()
