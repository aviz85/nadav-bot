# Chatbot Usage Guide

## Quick Start

1. **Activate virtual environment:**
```bash
source venv/bin/activate
```

2. **Run the application:**
```bash
python app.py
```

3. **Open your browser:**
```
http://localhost:5000
```

## Using the Chatbot

### First-Time Registration

**Step 1: Start Conversation**
- Type anything to begin (e.g., "Hello", "Hi", "Start")
- Bot will ask for your phone number

**Step 2: Provide Phone Number**
- Enter your phone number (e.g., "+1-555-1234", "555-1234")
- AI validates the format
- If invalid, you'll get helpful feedback

**Step 3: Email Address** (if new user)
- Provide your email (e.g., "user@example.com")
- Must include @ and domain
- AI checks for completeness

**Step 4: Your Name**
- Enter your full name (e.g., "John Doe")
- Must be at least 2 characters
- AI rejects just numbers or symbols

**Step 5: Your Age**
- Enter your age as a number (e.g., "25")
- Must be between 1-150
- AI validates range

**Step 6: Confirmation**
- You're registered!
- Can now view or update your data

### Returning User

**Login:**
- Start conversation
- Provide phone number
- Bot recognizes you and says "Welcome back!"

**Actions:**
1. **View Data**: Type "view", "show my data", "1"
2. **Update Data**: Type "update", "change my data", "2"

### Viewing Your Data

Simply type:
- "view my data"
- "show my information"
- "1"
- Or any variation

Bot displays:
```
Phone: +1-555-1234
Email: user@example.com
Name: John Doe
Age: 25
```

### Updating Your Data

**Step 1: Request Update**
- Type "update", "change", or "2"
- Bot asks what field to update

**Step 2: Choose Field**
- Type: "email", "name", or "age"
- Bot asks for new value

**Step 3: Provide New Value**
- Enter the new value
- AI validates it
- Bot confirms update

**Example Update Flow:**
```
You: update
Bot: What would you like to update? (email, name, or age)

You: email
Bot: What's your new email?

You: newemail@example.com
Bot: Your email has been updated successfully!
```

## AI Validation Examples

### Valid Inputs ✅
- **Phone**: "+1-555-1234", "555-1234", "5551234"
- **Email**: "user@example.com", "name.test@domain.co.uk"
- **Name**: "John Doe", "María García", "李明"
- **Age**: "25", "18", "65"

### Invalid Inputs ❌ (with AI feedback)

**Invalid Phone:**
```
You: abc123
Bot: INVALID: That doesn't look like a phone number.
     Please provide a valid phone number with digits
     (e.g., +1-555-1234 or 555-1234)
```

**Invalid Email:**
```
You: testexample
Bot: INVALID: Missing @ symbol and domain.
     Please provide a complete email address
     (e.g., user@example.com)
```

**Invalid Name:**
```
You: 12345
Bot: INVALID: Name should contain letters, not just numbers.
     Please enter your actual name.
```

**Invalid Age:**
```
You: two hundred
Bot: INVALID: Please enter your age as a number
     between 1 and 150.
```

## Natural Language Understanding

The chatbot understands various ways to express intent:

### View Data
- "show my information"
- "let me see my data"
- "what's my info"
- "display my profile"
- "1"

### Update Data
- "I want to change my email"
- "update my information"
- "modify my data"
- "edit my profile"
- "2"

## Reset Session

Click the **Reset** button to:
- Clear your session
- Start a fresh conversation
- Log in as a different user

## Tips for Best Experience

1. **Be Clear**: While the AI understands natural language, clear inputs work best
2. **Follow Prompts**: The bot guides you step-by-step
3. **Correct Mistakes**: If you enter wrong data, the AI will ask again
4. **Use Reset**: If you get stuck, use the Reset button

## Common Scenarios

### Scenario 1: Fix a Typo
```
You: (start and provide phone)
Bot: Please provide your email

You: test@exmple.com  (typo!)
Bot: (AI might catch the missing 'a' in example)

After registration:
You: update
Bot: What would you like to update?

You: email
Bot: What's your new email?

You: test@example.com
Bot: Your email has been updated successfully!
```

### Scenario 2: Multiple Updates
```
You: update
Bot: What would you like to update?

You: email
... (update email)

You: update
Bot: What would you like to update?

You: name
... (update name)

You: update
Bot: What would you like to update?

You: age
... (update age)

You: view
Bot: (shows all updated information)
```

### Scenario 3: Natural Conversation
```
You: Hey there!
Bot: Welcome! ... Please provide your phone number

You: My number is 555-1234
Bot: (validates and continues)

You: The email is john@example.com
Bot: Great! Now, what's your name?

You: Call me John
Bot: Nice to meet you! What's your age?

You: I'm 30 years old
Bot: Perfect! You're now registered!
```

## Troubleshooting

### Problem: AI validation too slow
- **Cause**: API call to OpenRouter takes 1-2 seconds
- **Solution**: This is normal; wait for response

### Problem: Can't update data
- **Solution**: Make sure you're logged in (provided phone number)

### Problem: Validation keeps failing
- **Solution**: Follow the AI's guidance carefully; it explains what's wrong

### Problem: Lost session
- **Solution**: Click Reset and start over

## Data Privacy

- Data stored locally in SQLite database
- No data sent anywhere except OpenRouter for validation
- Phone number used as unique identifier
- No passwords required (demo purposes)

## Developer Notes

### Testing the Validation
Try these to see AI validation in action:

**Phone Numbers:**
- Valid: "+1-555-1234", "5551234", "555-123-4567"
- Invalid: "abc", "phone", "12"

**Emails:**
- Valid: "test@example.com", "user+tag@domain.co.uk"
- Invalid: "test", "test@", "@example.com"

**Names:**
- Valid: "John", "María García", "李明"
- Invalid: "123", "!!!", "a"

**Ages:**
- Valid: "25", "18", "100"
- Invalid: "abc", "200", "-5"

---

**Enjoy your AI-powered chatbot!** 🤖
