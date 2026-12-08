import json
import os
import unittest
from unittest.mock import patch

from food_data_central import FoodDataUnavailable, search_foods


class FoodDataCentralTests(unittest.TestCase):
    def test_search_uses_the_server_key_and_returns_generic_food_nutrients(self) -> None:
        response_body = {
            "foods": [
                {
                    "fdcId": 123,
                    "description": "Beans, black, mature seeds, cooked",
                    "dataType": "SR Legacy",
                    "foodNutrients": [
                        {"nutrientName": "Iron, Fe", "value": 2.1, "unitName": "mg"},
                        {"nutrientName": "Water", "value": None, "unitName": "g"},
                    ],
                },
                {"fdcId": "invalid", "description": "Malformed"},
            ]
        }

        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return None

            def read(self):
                return json.dumps(response_body).encode("utf-8")

        with patch.dict(os.environ, {"FDC_API_KEY": "test-key"}), patch(
            "food_data_central.urlopen", return_value=FakeResponse()
        ) as urlopen:
            result = search_foods("black beans")

        request = urlopen.call_args.args[0]
        self.assertIn("api_key=test-key", request.full_url)
        self.assertEqual(json.loads(request.data)["dataType"], ["Foundation", "SR Legacy", "Survey (FNDDS)"])
        self.assertEqual(len(result["foods"]), 1)
        self.assertEqual(
            result["foods"][0]["nutrients"],
            [{"name": "Iron, Fe", "amount": 2.1, "unit": "mg"}],
        )

    def test_missing_key_and_invalid_query_are_explicit(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(FoodDataUnavailable, "key is not configured"):
                search_foods("beans")
        with self.assertRaisesRegex(ValueError, "between 1 and 100"):
            search_foods(" ")
        with self.assertRaisesRegex(ValueError, "between 1 and 100"):
            search_foods("x" * 101, api_key="test-key")


if __name__ == "__main__":
    unittest.main()
