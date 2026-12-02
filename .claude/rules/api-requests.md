---
paths:
  - "tests/api/**/*.py"
  - "utils/api_client.py"
---
# API tests: requests

1. Use the `api` fixture (`utils/api_client.ApiClient`, built on `requests.Session`). No other HTTP libraries.
   Every request has a timeout (set in the client).
2. **Always assert the status code first** (`assert response.status_code == 201`), then the body: fields,
   types, echoed values. A test without a status-code assert is incomplete.
3. **Isolated test data:** generate unique values per test (`utils.data_generator.random_string()`),
   never rely on data created by another test, never depend on execution order.
4. **No tokens or keys in code.** Read them from environment variables (`os.getenv`) — see `.env.example`.
   The only default allowed is the public ReqRes free-tier key inside `utils/api_client.py`.
   The `block_secrets.py` hook rejects hard-coded keys.
5. Cover negatives: unknown id → 404, invalid payload, missing auth where the API supports it.
   Group similar cases with `@pytest.mark.parametrize`.
6. Test titles via `@allure.feature/story/title`; the client already attaches every response to Allure.
7. Do not assert on volatile values (timestamps, generated ids) except "present" / format.
