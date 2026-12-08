"""Small server-side client for USDA FoodData Central food searches."""

import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


API_URL = "https://api.nal.usda.gov/fdc/v1/foods/search"
SOURCE_URL = "https://fdc.nal.usda.gov/"
DATA_TYPES = ["Foundation", "SR Legacy", "Survey (FNDDS)"]


class FoodDataUnavailable(Exception):
    """Raised when the USDA API cannot provide a food search response."""


def search_foods(query: str, api_key: str | None = None) -> dict[str, object]:
    """Search generic FoodData Central records and return a bounded response."""
    clean_query = query.strip()
    if not clean_query or len(clean_query) > 100:
        raise ValueError("Food search must contain between 1 and 100 characters.")

    key = api_key or os.environ.get("FDC_API_KEY")
    if not key:
        raise FoodDataUnavailable("FoodData Central API key is not configured.")

    request = Request(
        f"{API_URL}?{urlencode({'api_key': key})}",
        data=json.dumps(
            {"query": clean_query, "pageSize": 12, "dataType": DATA_TYPES}
        ).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "SupplementQuest/1.0"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=10) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as error:
        raise FoodDataUnavailable("FoodData Central search is unavailable.") from error

    if not isinstance(payload, dict) or not isinstance(payload.get("foods"), list):
        raise FoodDataUnavailable("FoodData Central returned an invalid response.")

    foods = []
    for item in payload["foods"]:
        if not isinstance(item, dict):
            continue
        fdc_id = item.get("fdcId")
        description = item.get("description")
        if not isinstance(fdc_id, int) or not isinstance(description, str):
            continue

        nutrients = []
        raw_nutrients = item.get("foodNutrients")
        for nutrient in raw_nutrients if isinstance(raw_nutrients, list) else []:
            if not isinstance(nutrient, dict):
                continue
            name = nutrient.get("nutrientName") or nutrient.get("name")
            amount = nutrient.get("value", nutrient.get("amount"))
            unit = nutrient.get("unitName") or nutrient.get("unit")
            if isinstance(name, str) and isinstance(amount, (int, float)):
                nutrients.append(
                    {
                        "name": name,
                        "amount": amount,
                        "unit": unit if isinstance(unit, str) else "",
                    }
                )

        foods.append(
            {
                "fdc_id": fdc_id,
                "description": description,
                "data_type": item.get("dataType", "FoodData Central"),
                "brand_owner": item.get("brandOwner"),
                "nutrients": nutrients,
            }
        )

    return {"source": SOURCE_URL, "foods": foods}
