import pytest
import json
from database import create_user, get_user_by_phone

class TestAPIEndpoints:
    """Integration tests for API endpoints"""

    def test_index_endpoint(self, client):
        """Test that index endpoint returns HTML"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'<!DOCTYPE html>' in response.data

    def test_chat_endpoint_no_message(self, client):
        """Test chat endpoint with no message returns error"""
        response = client.post('/chat',
                              data=json.dumps({}),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_chat_endpoint_initial_state(self, client):
        """Test chat endpoint in initial state"""
        response = client.post('/chat',
                              data=json.dumps({'message': 'hello'}),
                              content_type='application/json')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'response' in data
        assert 'phone number' in data['response'].lower()

    def test_reset_endpoint(self, client):
        """Test reset endpoint clears session"""
        # First set some session data
        with client.session_transaction() as sess:
            sess['state'] = 'some_state'
            sess['user_phone'] = '+1234567890'

        # Call reset
        response = client.post('/reset')
        assert response.status_code == 200

        # Verify session is cleared
        with client.session_transaction() as sess:
            assert 'state' not in sess
            assert 'user_phone' not in sess

    def test_chat_endpoint_returns_state(self, client):
        """Test that chat endpoint returns current state"""
        response = client.post('/chat',
                              data=json.dumps({'message': 'hello'}),
                              content_type='application/json')

        data = json.loads(response.data)
        assert 'state' in data
        assert data['state'] is not None


class TestRegistrationFlow:
    """Integration tests for complete registration flow"""

    def test_new_user_registration_flow(self, client, temp_db):
        """Test complete registration flow for new user"""
        import database
        database.DATABASE_NAME = temp_db

        # Step 1: Initial greeting
        response = client.post('/chat',
                              data=json.dumps({'message': 'hello'}),
                              content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'phone number' in data['response'].lower()

        # Step 2: Provide phone number (new user)
        response = client.post('/chat',
                              data=json.dumps({'message': '+1234567890'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'email' in data['response'].lower()

        # Step 3: Provide email
        response = client.post('/chat',
                              data=json.dumps({'message': 'test@example.com'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'name' in data['response'].lower()

        # Step 4: Provide name
        response = client.post('/chat',
                              data=json.dumps({'message': 'John Doe'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'age' in data['response'].lower()

        # Step 5: Provide age
        response = client.post('/chat',
                              data=json.dumps({'message': '25'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'registered' in data['response'].lower()

        # Verify user was created in database
        user = get_user_by_phone('+1234567890')
        assert user is not None
        assert user['email'] == 'test@example.com'
        assert user['name'] == 'John Doe'
        assert user['age'] == 25

    def test_existing_user_flow(self, client, temp_db):
        """Test flow for existing user"""
        import database
        database.DATABASE_NAME = temp_db

        # Create existing user
        create_user('+1234567890', 'test@example.com', 'John Doe', 25)

        # Start conversation
        response = client.post('/chat',
                              data=json.dumps({'message': 'hello'}),
                              content_type='application/json')

        # Provide phone number
        response = client.post('/chat',
                              data=json.dumps({'message': '+1234567890'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'welcome back' in data['response'].lower()
        assert 'john doe' in data['response'].lower()


class TestViewDataFlow:
    """Integration tests for viewing user data"""

    def test_view_data_flow(self, client, temp_db):
        """Test viewing user data flow"""
        import database
        database.DATABASE_NAME = temp_db

        # Create user
        create_user('+1234567890', 'test@example.com', 'John Doe', 25)

        # Start conversation and provide phone
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')

        # Request to view data
        response = client.post('/chat',
                              data=json.dumps({'message': 'view my data'}),
                              content_type='application/json')
        data = json.loads(response.data)

        assert 'test@example.com' in data['response']
        assert 'John Doe' in data['response']
        assert '25' in data['response']
        assert '+1234567890' in data['response']


class TestUpdateDataFlow:
    """Integration tests for updating user data"""

    def test_update_email_flow(self, client, temp_db):
        """Test updating email flow"""
        import database
        database.DATABASE_NAME = temp_db

        # Create user
        create_user('+1234567890', 'old@example.com', 'John Doe', 25)

        # Start conversation and provide phone
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')

        # Request to update data
        client.post('/chat', data=json.dumps({'message': 'update'}),
                   content_type='application/json')

        # Specify field to update
        client.post('/chat', data=json.dumps({'message': 'email'}),
                   content_type='application/json')

        # Provide new value
        response = client.post('/chat',
                              data=json.dumps({'message': 'new@example.com'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'updated' in data['response'].lower()

        # Verify update in database
        user = get_user_by_phone('+1234567890')
        assert user['email'] == 'new@example.com'

    def test_update_name_flow(self, client, temp_db):
        """Test updating name flow"""
        import database
        database.DATABASE_NAME = temp_db

        # Create user
        create_user('+1234567890', 'test@example.com', 'Old Name', 25)

        # Navigate to update flow
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'update'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'name'}),
                   content_type='application/json')

        # Update name
        response = client.post('/chat',
                              data=json.dumps({'message': 'New Name'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'updated' in data['response'].lower()

        # Verify update
        user = get_user_by_phone('+1234567890')
        assert user['name'] == 'New Name'

    def test_update_age_flow(self, client, temp_db):
        """Test updating age flow"""
        import database
        database.DATABASE_NAME = temp_db

        # Create user
        create_user('+1234567890', 'test@example.com', 'John Doe', 25)

        # Navigate to update flow
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'update'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'age'}),
                   content_type='application/json')

        # Update age
        response = client.post('/chat',
                              data=json.dumps({'message': '30'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'updated' in data['response'].lower()

        # Verify update
        user = get_user_by_phone('+1234567890')
        assert user['age'] == 30


class TestSessionManagement:
    """Integration tests for session management"""

    def test_session_persists_across_requests(self, client):
        """Test that session data persists across requests"""
        # First request sets state
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')

        # Second request should have session data
        with client.session_transaction() as sess:
            assert 'state' in sess

    def test_reset_clears_all_session_data(self, client, temp_db):
        """Test that reset clears all session data"""
        import database
        database.DATABASE_NAME = temp_db

        # Build up session state
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1234567890'}),
                   content_type='application/json')

        # Reset
        client.post('/reset')

        # Verify session is empty
        with client.session_transaction() as sess:
            assert len(sess) == 0

    def test_multiple_users_different_sessions(self, client, temp_db):
        """Test that different clients have different sessions"""
        import database
        database.DATABASE_NAME = temp_db

        # This is inherently handled by Flask's session management
        # Each test client gets its own session
        client1 = client
        client2 = client.application.test_client()

        # Client 1 starts registration
        client1.post('/chat', data=json.dumps({'message': 'hello'}),
                    content_type='application/json')

        # Client 2 should have its own session
        with client2.session_transaction() as sess:
            assert 'state' not in sess or sess.get('state') != 'waiting_phone'
