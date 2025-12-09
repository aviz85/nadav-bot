import pytest
import sqlite3
from database import (
    init_db, get_user_by_phone, create_user,
    update_user, get_db
)

class TestDatabase:
    """Unit tests for database.py"""

    def test_init_db_creates_table(self, temp_db):
        """Test that init_db creates the users table"""
        import database
        database.DATABASE_NAME = temp_db

        with database.get_db() as conn:
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
            )
            result = cursor.fetchone()
            assert result is not None
            assert result['name'] == 'users'

    def test_create_user_success(self, temp_db):
        """Test creating a new user"""
        import database
        database.DATABASE_NAME = temp_db

        user_id = create_user(
            phone_number="+1234567890",
            email="test@example.com",
            name="Test User",
            age=25
        )

        assert user_id is not None
        assert user_id > 0

    def test_create_user_duplicate_phone(self, temp_db):
        """Test that duplicate phone numbers raise an error"""
        import database
        database.DATABASE_NAME = temp_db

        create_user(
            phone_number="+1234567890",
            email="test1@example.com",
            name="User One",
            age=25
        )

        # Try to create another user with the same phone
        with pytest.raises(sqlite3.IntegrityError):
            create_user(
                phone_number="+1234567890",
                email="test2@example.com",
                name="User Two",
                age=30
            )

    def test_get_user_by_phone_exists(self, temp_db):
        """Test retrieving an existing user by phone"""
        import database
        database.DATABASE_NAME = temp_db

        # Create a user
        create_user(
            phone_number="+1234567890",
            email="test@example.com",
            name="Test User",
            age=25
        )

        # Retrieve the user
        user = get_user_by_phone("+1234567890")

        assert user is not None
        assert user['phone_number'] == "+1234567890"
        assert user['email'] == "test@example.com"
        assert user['name'] == "Test User"
        assert user['age'] == 25

    def test_get_user_by_phone_not_exists(self, temp_db):
        """Test retrieving a non-existent user returns None"""
        import database
        database.DATABASE_NAME = temp_db

        user = get_user_by_phone("+9999999999")
        assert user is None

    def test_update_user_email(self, temp_db):
        """Test updating user email"""
        import database
        database.DATABASE_NAME = temp_db

        # Create a user
        create_user(
            phone_number="+1234567890",
            email="old@example.com",
            name="Test User",
            age=25
        )

        # Update email
        result = update_user("+1234567890", email="new@example.com")
        assert result is True

        # Verify update
        user = get_user_by_phone("+1234567890")
        assert user['email'] == "new@example.com"

    def test_update_user_name(self, temp_db):
        """Test updating user name"""
        import database
        database.DATABASE_NAME = temp_db

        create_user(
            phone_number="+1234567890",
            email="test@example.com",
            name="Old Name",
            age=25
        )

        result = update_user("+1234567890", name="New Name")
        assert result is True

        user = get_user_by_phone("+1234567890")
        assert user['name'] == "New Name"

    def test_update_user_age(self, temp_db):
        """Test updating user age"""
        import database
        database.DATABASE_NAME = temp_db

        create_user(
            phone_number="+1234567890",
            email="test@example.com",
            name="Test User",
            age=25
        )

        result = update_user("+1234567890", age=30)
        assert result is True

        user = get_user_by_phone("+1234567890")
        assert user['age'] == 30

    def test_update_user_multiple_fields(self, temp_db):
        """Test updating multiple fields at once"""
        import database
        database.DATABASE_NAME = temp_db

        create_user(
            phone_number="+1234567890",
            email="old@example.com",
            name="Old Name",
            age=25
        )

        result = update_user(
            "+1234567890",
            email="new@example.com",
            name="New Name",
            age=30
        )
        assert result is True

        user = get_user_by_phone("+1234567890")
        assert user['email'] == "new@example.com"
        assert user['name'] == "New Name"
        assert user['age'] == 30

    def test_update_user_no_fields(self, temp_db):
        """Test update with no valid fields returns False"""
        import database
        database.DATABASE_NAME = temp_db

        create_user(
            phone_number="+1234567890",
            email="test@example.com",
            name="Test User",
            age=25
        )

        result = update_user("+1234567890")
        assert result is False

    def test_update_user_invalid_fields(self, temp_db):
        """Test update with invalid fields are ignored"""
        import database
        database.DATABASE_NAME = temp_db

        create_user(
            phone_number="+1234567890",
            email="test@example.com",
            name="Test User",
            age=25
        )

        result = update_user(
            "+1234567890",
            invalid_field="value",
            another_invalid="value2"
        )
        assert result is False

    def test_get_db_context_manager(self, temp_db):
        """Test that get_db context manager works correctly"""
        import database
        database.DATABASE_NAME = temp_db

        with database.get_db() as conn:
            assert conn is not None
            cursor = conn.execute("SELECT 1")
            result = cursor.fetchone()
            assert result[0] == 1

    def test_user_created_at_timestamp(self, temp_db):
        """Test that created_at timestamp is set automatically"""
        import database
        database.DATABASE_NAME = temp_db

        create_user(
            phone_number="+1234567890",
            email="test@example.com",
            name="Test User",
            age=25
        )

        user = get_user_by_phone("+1234567890")
        assert user['created_at'] is not None

    def test_create_user_with_none_values(self, temp_db):
        """Test creating user with optional None values"""
        import database
        database.DATABASE_NAME = temp_db

        user_id = create_user(
            phone_number="+1234567890",
            email=None,
            name=None,
            age=None
        )

        assert user_id is not None
        user = get_user_by_phone("+1234567890")
        assert user['phone_number'] == "+1234567890"
        assert user['email'] is None
        assert user['name'] is None
        assert user['age'] is None
