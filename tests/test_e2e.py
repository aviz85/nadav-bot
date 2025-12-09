import pytest
import json
from database import get_user_by_phone

class TestEndToEndUserJourneys:
    """End-to-end tests for complete user journeys"""

    def test_complete_new_user_registration_and_view_data(self, client, temp_db):
        """
        E2E Test: New user registers and views their data

        Journey:
        1. User starts conversation
        2. Provides phone number (not registered)
        3. Goes through registration (email, name, age)
        4. Views their registered data
        """
        import database
        database.DATABASE_NAME = temp_db

        # Step 1: Start conversation
        response = client.post('/chat',
                              data=json.dumps({'message': 'Hi there'}),
                              content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'phone number' in data['response'].lower()

        # Step 2: Provide phone number (new user)
        response = client.post('/chat',
                              data=json.dumps({'message': '+1555123456'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'email' in data['response'].lower()

        # Step 3: Provide email
        response = client.post('/chat',
                              data=json.dumps({'message': 'alice@example.com'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'name' in data['response'].lower()

        # Step 4: Provide name
        response = client.post('/chat',
                              data=json.dumps({'message': 'Alice Johnson'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'age' in data['response'].lower()

        # Step 5: Provide age
        response = client.post('/chat',
                              data=json.dumps({'message': '28'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'registered' in data['response'].lower()

        # Step 6: View data
        response = client.post('/chat',
                              data=json.dumps({'message': 'view my data'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'alice@example.com' in data['response'].lower()
        assert 'alice johnson' in data['response'].lower()
        assert '28' in data['response']
        assert '+1555123456' in data['response']

        # Verify database state
        user = get_user_by_phone('+1555123456')
        assert user is not None
        assert user['email'] == 'alice@example.com'
        assert user['name'] == 'Alice Johnson'
        assert user['age'] == 28

    def test_complete_existing_user_login_and_update(self, client, temp_db):
        """
        E2E Test: Existing user logs in and updates their information

        Journey:
        1. User already registered in database
        2. User starts conversation
        3. Provides phone number (recognized)
        4. Updates email address
        5. Views updated data
        """
        import database
        database.DATABASE_NAME = temp_db
        from database import create_user

        # Pre-condition: User already exists
        create_user('+1555987654', 'bob@example.com', 'Bob Smith', 35)

        # Step 1: Start conversation
        response = client.post('/chat',
                              data=json.dumps({'message': 'Hello'}),
                              content_type='application/json')
        assert response.status_code == 200

        # Step 2: Provide phone number (existing user)
        response = client.post('/chat',
                              data=json.dumps({'message': '+1555987654'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'welcome back' in data['response'].lower()
        assert 'bob smith' in data['response'].lower()

        # Step 3: Request to update (use clear keyword)
        response = client.post('/chat',
                              data=json.dumps({'message': 'update'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'email' in data['response'].lower() or 'name' in data['response'].lower() or 'age' in data['response'].lower()

        # Step 4: Choose to update email
        response = client.post('/chat',
                              data=json.dumps({'message': 'email'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'new email' in data['response'].lower()

        # Step 5: Provide new email
        response = client.post('/chat',
                              data=json.dumps({'message': 'bob.new@example.com'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'updated' in data['response'].lower()

        # Step 6: View updated data
        response = client.post('/chat',
                              data=json.dumps({'message': 'view'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'bob.new@example.com' in data['response'].lower()

        # Verify database state
        user = get_user_by_phone('+1555987654')
        assert user['email'] == 'bob.new@example.com'
        assert user['name'] == 'Bob Smith'  # Should remain unchanged
        assert user['age'] == 35  # Should remain unchanged

    def test_multiple_updates_in_single_session(self, client, temp_db):
        """
        E2E Test: User updates multiple fields in one session

        Journey:
        1. Existing user logs in
        2. Updates email
        3. Updates name
        4. Updates age
        5. Views final state
        """
        import database
        database.DATABASE_NAME = temp_db
        from database import create_user

        # Pre-condition: User exists
        create_user('+1555111222', 'charlie@example.com', 'Charlie Brown', 30)

        # Login
        client.post('/chat', data=json.dumps({'message': 'hi'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1555111222'}),
                   content_type='application/json')

        # Update email
        client.post('/chat', data=json.dumps({'message': 'update'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'email'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'charlie.new@example.com'}),
                   content_type='application/json')

        # Update name
        client.post('/chat', data=json.dumps({'message': 'update'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'name'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'Charlie Thompson'}),
                   content_type='application/json')

        # Update age
        client.post('/chat', data=json.dumps({'message': 'update'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'age'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '32'}),
                   content_type='application/json')

        # View final state
        response = client.post('/chat',
                              data=json.dumps({'message': 'view my data'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'charlie.new@example.com' in data['response'].lower()
        assert 'charlie thompson' in data['response'].lower()
        assert '32' in data['response']

        # Verify database
        user = get_user_by_phone('+1555111222')
        assert user['email'] == 'charlie.new@example.com'
        assert user['name'] == 'Charlie Thompson'
        assert user['age'] == 32

    def test_registration_with_retry_on_invalid_age(self, client, temp_db):
        """
        E2E Test: User makes a mistake during registration and retries

        Journey:
        1. User starts registration
        2. Enters invalid age (text instead of number)
        3. Receives error and retries with valid age
        4. Successfully completes registration
        """
        import database
        database.DATABASE_NAME = temp_db

        # Start registration
        client.post('/chat', data=json.dumps({'message': 'start'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1555333444'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'diana@example.com'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'Diana Prince'}),
                   content_type='application/json')

        # Provide invalid age
        response = client.post('/chat',
                              data=json.dumps({'message': 'twenty-five'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'valid age' in data['response'].lower()

        # Retry with valid age
        response = client.post('/chat',
                              data=json.dumps({'message': '25'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'registered' in data['response'].lower()

        # Verify user was created
        user = get_user_by_phone('+1555333444')
        assert user is not None
        assert user['age'] == 25

    def test_session_reset_and_restart(self, client, temp_db):
        """
        E2E Test: User resets session mid-conversation and starts over

        Journey:
        1. User starts registration
        2. Provides some information
        3. Resets session
        4. Starts fresh conversation
        """
        import database
        database.DATABASE_NAME = temp_db

        # Start registration and provide partial info
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1555555555'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'test@example.com'}),
                   content_type='application/json')

        # Reset session
        response = client.post('/reset')
        assert response.status_code == 200

        # Start fresh conversation
        response = client.post('/chat',
                              data=json.dumps({'message': 'new start'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert 'phone number' in data['response'].lower()

        # Verify we're starting from scratch
        with client.session_transaction() as sess:
            assert sess.get('temp_data', {}) == {}

    def test_full_user_lifecycle(self, client, temp_db):
        """
        E2E Test: Complete user lifecycle from registration to multiple updates

        Journey:
        1. New user registers
        2. Views data
        3. Updates email
        4. Views updated data
        5. Updates name and age
        6. Views final data
        7. Resets and logs back in
        """
        import database
        database.DATABASE_NAME = temp_db

        # === Phase 1: Registration ===
        client.post('/chat', data=json.dumps({'message': 'start'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1555777888'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'eve@example.com'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'Eve Anderson'}),
                   content_type='application/json')
        response = client.post('/chat', data=json.dumps({'message': '27'}),
                              content_type='application/json')
        assert 'registered' in json.loads(response.data)['response'].lower()

        # === Phase 2: View initial data ===
        response = client.post('/chat', data=json.dumps({'message': 'view'}),
                              content_type='application/json')
        data = json.loads(response.data)['response']
        assert 'eve@example.com' in data.lower()

        # === Phase 3: Update email ===
        client.post('/chat', data=json.dumps({'message': 'update'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'email'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'eve.updated@example.com'}),
                   content_type='application/json')

        # === Phase 4: Update name ===
        client.post('/chat', data=json.dumps({'message': 'update'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'name'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': 'Eve Thompson'}),
                   content_type='application/json')

        # === Phase 5: View final data ===
        response = client.post('/chat', data=json.dumps({'message': 'view'}),
                              content_type='application/json')
        final_data = json.loads(response.data)['response']
        assert 'eve.updated@example.com' in final_data.lower()
        assert 'eve thompson' in final_data.lower()

        # === Phase 6: Reset and log back in ===
        client.post('/reset')
        client.post('/chat', data=json.dumps({'message': 'hello'}),
                   content_type='application/json')
        response = client.post('/chat', data=json.dumps({'message': '+1555777888'}),
                              content_type='application/json')
        welcome_back = json.loads(response.data)['response']
        assert 'welcome back' in welcome_back.lower()

        # Verify final database state
        user = get_user_by_phone('+1555777888')
        assert user['email'] == 'eve.updated@example.com'
        assert user['name'] == 'Eve Thompson'
        assert user['age'] == 27

    def test_edge_case_special_characters_in_data(self, client, temp_db):
        """
        E2E Test: User enters data with special characters

        Journey:
        1. User registers with special characters in name and email
        2. Successfully stores and retrieves data
        """
        import database
        database.DATABASE_NAME = temp_db

        # Registration with special characters
        client.post('/chat', data=json.dumps({'message': 'hi'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '+1-555-999-0000'}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': "user+test@example.com"}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': "O'Brien-Smith"}),
                   content_type='application/json')
        client.post('/chat', data=json.dumps({'message': '40'}),
                   content_type='application/json')

        # View data
        response = client.post('/chat', data=json.dumps({'message': 'view'}),
                              content_type='application/json')
        data = json.loads(response.data)['response']
        assert "user+test@example.com" in data.lower()
        assert "o'brien-smith" in data.lower()

        # Verify database
        user = get_user_by_phone('+1-555-999-0000')
        assert user is not None
        assert user['email'] == "user+test@example.com"
        assert user['name'] == "O'Brien-Smith"
