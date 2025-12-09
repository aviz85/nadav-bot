# Testing Documentation

This project includes comprehensive tests covering unit, integration, and end-to-end scenarios.

## Test Summary

**Total Tests: 50**
- Unit Tests: 15
- Integration Tests: 15
- End-to-End Tests: 7
- Database Tests: 14

**Test Coverage:**
- Database operations (CRUD)
- State machine logic
- API endpoints
- Complete user journeys
- Error handling
- Session management

## Running Tests

### Run All Tests
```bash
source venv/bin/activate
pytest tests/ -v
```

### Run Specific Test Categories

**Unit Tests:**
```bash
pytest tests/test_app_unit.py -v
pytest tests/test_database.py -v
```

**Integration Tests:**
```bash
pytest tests/test_integration.py -v
```

**E2E Tests:**
```bash
pytest tests/test_e2e.py -v
```

### Run with Coverage Report
```bash
pytest tests/ --cov=. --cov-report=html
```

This generates an HTML coverage report in `htmlcov/index.html`.

## Test Structure

### 1. Unit Tests (`test_database.py`)

Tests for database operations:
- ✅ Database initialization
- ✅ User creation (valid and duplicate)
- ✅ User retrieval
- ✅ User updates (single and multiple fields)
- ✅ Edge cases (None values, invalid fields)

### 2. Unit Tests (`test_app_unit.py`)

Tests for state machine logic:
- ✅ Initial state handling
- ✅ Phone number validation (new vs existing users)
- ✅ Registration flow (email → name → age)
- ✅ Data viewing
- ✅ Data updates
- ✅ Error handling (invalid age, invalid field names)

### 3. Integration Tests (`test_integration.py`)

Tests for API endpoints and flows:
- ✅ API endpoint responses
- ✅ Session management
- ✅ Complete registration flows
- ✅ View data flows
- ✅ Update data flows
- ✅ Error responses

### 4. End-to-End Tests (`test_e2e.py`)

Complete user journey tests:
- ✅ New user registration → view data
- ✅ Existing user login → update data
- ✅ Multiple updates in single session
- ✅ Error recovery (retry on invalid input)
- ✅ Session reset and restart
- ✅ Full user lifecycle
- ✅ Special characters handling

## Test Fixtures

### `temp_db`
Creates a temporary SQLite database for each test, ensuring isolation.

### `app`
Configured Flask application in testing mode.

### `client`
Flask test client for making HTTP requests.

### `mock_openrouter`
Mocks OpenRouter API calls to avoid external dependencies during testing.

## Writing New Tests

### Example Unit Test
```python
def test_create_user(temp_db):
    import database
    database.DATABASE_NAME = temp_db

    user_id = create_user("+1234567890", "test@example.com", "Test", 25)
    assert user_id is not None
```

### Example Integration Test
```python
def test_chat_endpoint(client):
    response = client.post('/chat',
                          data=json.dumps({'message': 'hello'}),
                          content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'response' in data
```

### Example E2E Test
```python
def test_full_flow(client, temp_db):
    import database
    database.DATABASE_NAME = temp_db

    # Complete user journey
    client.post('/chat', data=json.dumps({'message': 'hi'}), ...)
    client.post('/chat', data=json.dumps({'message': '+1234567890'}), ...)
    # ... more steps

    # Verify final state
    user = get_user_by_phone('+1234567890')
    assert user is not None
```

## Continuous Integration

To run tests in CI/CD:

```yaml
- name: Run tests
  run: |
    pip install -r requirements.txt
    pytest tests/ -v --cov
```

## Test Database

Tests use temporary SQLite databases that are:
- Created before each test
- Isolated from production database
- Automatically cleaned up after tests

## Mocking

External API calls (OpenRouter) are mocked to:
- Avoid API costs during testing
- Ensure tests run offline
- Make tests deterministic

## Coverage Goals

- Database layer: 100%
- State machine logic: 95%+
- API endpoints: 100%
- Critical paths: 100%

## Common Issues

### Issue: Tests fail with "Working outside of request context"
**Solution:** Use Flask test client instead of calling functions directly.

### Issue: Database conflicts between tests
**Solution:** Each test gets its own temp database via `temp_db` fixture.

### Issue: OpenRouter API errors in tests
**Solution:** Use `mock_openrouter` fixture to mock API calls.
