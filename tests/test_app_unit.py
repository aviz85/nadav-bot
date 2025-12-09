import pytest
from app import State, call_openrouter
from database import create_user
import json

class TestStateMachine:
    """Unit tests for state machine logic via API"""

    def test_initial_state(self, client):
        """Test initial state returns welcome message"""
        response = client.post('/chat',
                              data=json.dumps({'message': 'hello'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "welcome" in data['response'].lower()
        assert "phone number" in data['response'].lower()

    def test_waiting_phone_new_user(self, client, temp_db):
        """Test WAITING_PHONE state with new user"""
        import database
        database.DATABASE_NAME = temp_db

        # Start conversation first
        client.post('/chat',
                   data=json.dumps({'message': 'hello'}),
                   content_type='application/json')

        # Provide phone number (new user)
        response = client.post('/chat',
                              data=json.dumps({'message': '+1234567890'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "not registered" in data['response'].lower() or "email" in data['response'].lower()

    def test_waiting_phone_existing_user(self, client, temp_db):
        """Test WAITING_PHONE state with existing user"""
        import database
        database.DATABASE_NAME = temp_db

        # Create an existing user
        create_user("+1234567890", "test@example.com", "Test User", 25)

        # Start conversation
        client.post('/chat',
                   data=json.dumps({'message': 'hello'}),
                   content_type='application/json')

        # Provide phone number (existing user)
        response = client.post('/chat',
                              data=json.dumps({'message': '+1234567890'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "welcome back" in data['response'].lower()

    def test_waiting_email(self, client, temp_db):
        """Test WAITING_EMAIL state"""
        import database
        database.DATABASE_NAME = temp_db

        # Navigate to email state
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')

        # Provide email
        response = client.post('/chat',
                              data=json.dumps({'message': 'test@example.com'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "name" in data['response'].lower()

    def test_waiting_name(self, client, temp_db):
        """Test WAITING_NAME state"""
        import database
        database.DATABASE_NAME = temp_db

        # Navigate to name state
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'test@example.com'}),
                   content_type='application/json')

        # Provide name
        response = client.post('/chat',
                              data=json.dumps({'message': 'John Doe'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "age" in data['response'].lower()

    def test_waiting_age_valid(self, client, temp_db):
        """Test WAITING_AGE state with valid age"""
        import database
        database.DATABASE_NAME = temp_db

        # Navigate to age state
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'test@example.com'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'John Doe'}),
                   content_type='application/json')

        # Provide valid age
        response = client.post('/chat',
                              data=json.dumps({'message': '25'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "registered" in data['response'].lower()

    def test_waiting_age_invalid(self, client, temp_db):
        """Test WAITING_AGE state with invalid age"""
        import database
        database.DATABASE_NAME = temp_db

        # Navigate to age state
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'test@example.com'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'John Doe'}),
                   content_type='application/json')

        # Provide invalid age
        response = client.post('/chat',
                              data=json.dumps({'message': 'not a number'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "valid age" in data['response'].lower()

    def test_waiting_action_view(self, client, temp_db):
        """Test WAITING_ACTION state with view intent"""
        import database
        database.DATABASE_NAME = temp_db

        create_user("+1234567890", "test@example.com", "Test User", 25)

        # Login
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')

        # View data
        response = client.post('/chat',
                              data=json.dumps({'message': 'view my data'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "test@example.com" in data['response'].lower()
        assert "test user" in data['response'].lower()

    def test_waiting_action_update(self, client, temp_db):
        """Test WAITING_ACTION state with update intent"""
        import database
        database.DATABASE_NAME = temp_db

        create_user("+1234567890", "test@example.com", "Test User", 25)

        # Login
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')

        # Request update
        response = client.post('/chat',
                              data=json.dumps({'message': 'update my data'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "update" in data['response'].lower()

    def test_waiting_update_field_valid(self, client, temp_db):
        """Test WAITING_UPDATE_FIELD state with valid field"""
        import database
        database.DATABASE_NAME = temp_db

        create_user("+1234567890", "test@example.com", "Test User", 25)

        # Navigate to update field state
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'update'}),
                   content_type='application/json')

        # Provide valid field
        response = client.post('/chat',
                              data=json.dumps({'message': 'email'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "new email" in data['response'].lower()

    def test_waiting_update_field_invalid(self, client, temp_db):
        """Test WAITING_UPDATE_FIELD state with invalid field"""
        import database
        database.DATABASE_NAME = temp_db

        create_user("+1234567890", "test@example.com", "Test User", 25)

        # Navigate to update field state
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'update'}),
                   content_type='application/json')

        # Provide invalid field
        response = client.post('/chat',
                              data=json.dumps({'message': 'invalid_field'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "email" in data['response'].lower() or "name" in data['response'].lower() or "age" in data['response'].lower()

    def test_waiting_update_value_email(self, client, temp_db):
        """Test WAITING_UPDATE_VALUE state for email"""
        import database
        database.DATABASE_NAME = temp_db

        create_user("+1234567890", "old@example.com", "Test User", 25)

        # Navigate to update value state for email
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'update'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'email'}),
                   content_type='application/json')

        # Provide new email
        response = client.post('/chat',
                              data=json.dumps({'message': 'new@example.com'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "updated" in data['response'].lower()

    def test_waiting_update_value_age_valid(self, client, temp_db):
        """Test WAITING_UPDATE_VALUE state for age with valid value"""
        import database
        database.DATABASE_NAME = temp_db

        create_user("+1234567890", "test@example.com", "Test User", 25)

        # Navigate to update value state for age
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'update'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'age'}),
                   content_type='application/json')

        # Provide valid age
        response = client.post('/chat',
                              data=json.dumps({'message': '30'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "updated" in data['response'].lower()

    def test_waiting_update_value_age_invalid(self, client, temp_db):
        """Test WAITING_UPDATE_VALUE state for age with invalid value"""
        import database
        database.DATABASE_NAME = temp_db

        create_user("+1234567890", "test@example.com", "Test User", 25)

        # Navigate to update value state for age
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'update'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'age'}),
                   content_type='application/json')

        # Provide invalid age
        response = client.post('/chat',
                              data=json.dumps({'message': 'not a number'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert "valid age" in data['response'].lower()


class TestCallOpenRouter:
    """Unit tests for OpenRouter API integration"""

    def test_call_openrouter_handles_errors(self, mocker):
        """Test that OpenRouter errors are handled gracefully"""
        # Mock requests.post to raise an exception
        mock_post = mocker.patch('requests.post')
        mock_post.side_effect = Exception("Network error")

        result = call_openrouter("User message")
        assert "Error calling AI" in result
