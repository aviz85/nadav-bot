import pytest
import os
import sys
import tempfile

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app as flask_app
from database import init_db

@pytest.fixture
def temp_db():
    """Create a temporary database for testing"""
    db_fd, db_path = tempfile.mkstemp()

    # Store original db name
    import database
    original_db = database.DATABASE_NAME
    database.DATABASE_NAME = db_path

    # Initialize the test database
    init_db()

    yield db_path

    # Cleanup
    os.close(db_fd)
    os.unlink(db_path)
    database.DATABASE_NAME = original_db

@pytest.fixture
def app(temp_db):
    """Create Flask app for testing"""
    flask_app.config['TESTING'] = True
    flask_app.config['SECRET_KEY'] = 'test-secret-key'
    return flask_app

@pytest.fixture
def client(app):
    """Create Flask test client"""
    return app.test_client()

@pytest.fixture
def runner(app):
    """Create Flask CLI test runner"""
    return app.test_cli_runner()

@pytest.fixture
def session_client(client):
    """Create client with session support"""
    with client.session_transaction() as sess:
        sess['state'] = 'initial'
    return client

@pytest.fixture
def mock_openrouter(mocker):
    """Mock OpenRouter API calls"""
    mock = mocker.patch('app.call_openrouter')
    mock.return_value = "Mocked AI response"
    return mock

@pytest.fixture(autouse=True)
def mock_llm_validation(mocker):
    """Auto-mock LLM validation for all tests"""
    def mock_validate(user_input, field_type):
        # Simple validation logic for tests
        if field_type == 'phone':
            return True, None if any(c.isdigit() for c in user_input) else (False, "Invalid phone")
        elif field_type == 'email':
            return True, None if '@' in user_input else (False, "Invalid email")
        elif field_type == 'name':
            return True, None if len(user_input) >= 2 else (False, "Invalid name")
        elif field_type == 'age':
            try:
                age = int(user_input)
                return True, None if 1 <= age <= 150 else (False, "Invalid age")
            except:
                return False, "Invalid age"
        return True, None

    mock = mocker.patch('app.validate_with_llm', side_effect=mock_validate)
    return mock
