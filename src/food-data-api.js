export async function searchFoods(query, signal) {
  const response = await fetch(`/api/foods/search?q=${encodeURIComponent(query)}`, { signal });
  let payload;
  try {
    payload = await response.json();
  } catch {
    throw new Error('invalid-response');
  }
  if (!response.ok) {
    throw new Error(typeof payload?.detail === 'string' ? payload.detail : `request-failed-${response.status}`);
  }
  if (!payload || payload.source !== 'https://fdc.nal.usda.gov/' || !Array.isArray(payload.foods)
      || !payload.foods.every(food =>
        Number.isInteger(food.fdc_id) && typeof food.description === 'string'
        && typeof food.data_type === 'string' && Array.isArray(food.nutrients)
        && food.nutrients.every(nutrient => typeof nutrient.name === 'string'
          && typeof nutrient.amount === 'number' && typeof nutrient.unit === 'string'))) {
    throw new Error('invalid-response');
  }
  return payload;
}
