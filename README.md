# State-Machine Chatbot

A Flask-based chatbot with state machine logic that handles user registration and data management. The chatbot integrates with OpenRouter's Grok AI model for natural language understanding.

## Features

- User registration with phone number, email, name, and age
- **AI-Powered Input Validation**: Uses LLM (Grok) to validate all user inputs intelligently
- **Smart Error Messages**: LLM provides contextual feedback when input is invalid
- **Missing Information Detection**: Automatically asks for missing or incomplete data
- SQLite database for persistent storage
- State-machine based conversation flow
- View and update user data
- Simple and clean HTML/CSS UI
- AI-powered intent recognition using Grok

## Setup

1. Activate the virtual environment:
```bash
source venv/bin/activate
```

2. Run the application:
```bash
python app.py
```

3. Open your browser and navigate to:
```
http://localhost:5000
```

## How It Works

### State Machine Flow:

1. **Initial State**: Bot welcomes the user and asks for phone number
2. **Phone Check**:
   - If registered: Move to action menu
   - If not registered: Start registration process
3. **Registration Flow**: Collect email → name → age
4. **Action Menu**: User can view or update their data
5. **Update Flow**: Select field → provide new value

### Database Schema:

```sql
users (
    id INTEGER PRIMARY KEY,
    phone_number TEXT UNIQUE,
    email TEXT,
    name TEXT,
    age INTEGER,
    created_at TIMESTAMP
)
```

## AI-Powered Validation

The chatbot uses OpenRouter API with Grok model for:

### Input Validation
Each user input is validated using LLM with specialized system prompts:
- **Phone Number**: Checks format, presence of digits, valid structure
- **Email**: Validates presence of @, domain, proper format
- **Name**: Ensures meaningful names (not just numbers or special chars)
- **Age**: Validates numeric input and reasonable range (1-150)

### Smart Feedback
When input is invalid, the LLM provides:
- Clear explanation of what's wrong
- Specific guidance on what's needed
- Helpful examples when appropriate

### Intent Recognition
- Understands natural language queries ("show me my info", "I want to change my email")
- Disambiguates unclear requests
- Provides fallback options when intent is unclear

## Project Structure

```
nadav-bot/
├── app.py              # Flask application with state machine
├── database.py         # SQLite database helpers
├── templates/
│   └── index.html      # Chat UI
├── .env                # API keys (not committed)
├── requirements.txt    # Python dependencies
├── chatbot.db          # SQLite database (created on first run)
└── venv/              # Virtual environment
```

## Usage Example

1. User starts chat
2. Bot asks for phone number
3. If new user:
   - Collect email, name, age
   - Save to database
4. If existing user:
   - Show welcome message
5. User can:
   - Type "view" or "1" to see their data
   - Type "update" or "2" to modify data
6. Use "Reset" button to start over

## Environment Variables

- `OPENROUTER_API_KEY`: Your OpenRouter API key
- `MODEL_NAME`: AI model to use (default: x-ai/grok-beta)
