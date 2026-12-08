import test from 'node:test';
import assert from 'node:assert/strict';
import { searchFoods } from '../src/food-data-api.js';

test('food search calls the same-origin API and validates USDA source results', async () => {
  const originalFetch = globalThis.fetch;
  let requested;
  globalThis.fetch = async (url, options) => {
    requested = { url, options };
    return {
      ok: true,
      json: async () => ({
        source: 'https://fdc.nal.usda.gov/',
        foods: [{
          fdc_id: 123,
          description: 'Black beans, cooked',
          data_type: 'SR Legacy',
          brand_owner: null,
          nutrients: [{ name: 'Iron, Fe', amount: 2.1, unit: 'mg' }],
        }],
      }),
    };
  };
  try {
    const result = await searchFoods('black beans & rice');
    assert.equal(requested.url, '/api/foods/search?q=black%20beans%20%26%20rice');
    assert.equal(requested.options.method, undefined);
    assert.equal(result.foods[0].fdc_id, 123);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test('food search reports API errors rather than returning mock foods', async () => {
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async () => ({
    ok: false,
    status: 503,
    json: async () => ({ detail: 'FoodData Central API key is not configured.' }),
  });
  try {
    await assert.rejects(searchFoods('oats'), /API key is not configured/);
  } finally {
    globalThis.fetch = originalFetch;
  }
});
