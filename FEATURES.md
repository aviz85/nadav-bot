# Advanced Features Documentation

## Structured Output & Function Calling

### Overview
The chatbot now uses structured JSON output from the LLM for robust data handling and validation.

### 1. JSON Extraction with Regex

**Problem**: LLM responses may include:
- Prefix text: "Here's the JSON: {...}"
- Suffix text: "{...} Hope this helps!"
- Broken JSON formatting

**Solution**: Robust JSON extraction using regex

```python
def extract_json_from_text(text):
    """Extract JSON from text with prefix/suffix or formatting issues"""
    # Tries multiple strategies:
    # 1. Direct JSON parse
    # 2. Regex search for {...}
    # 3. Regex search for [...]
    # 4. Fallback handling
```

**Examples:**

Input: `"Sure! Here's the validation: {\"valid\": true, \"message\": \"OK\"}"`
Output: `{"valid": true, "message": "OK"}`

Input: `"The result is: {\"valid\": false, \"message\": \"Error\"}  \nLet me know if you need help!"`
Output: `{"valid": false, "message": "Error"}`

### 2. Structured Validation Responses

**Old Approach:**
```
AI: "VALID" or "INVALID: error message"
Code: Parse with string matching
```

**New Approach (JSON):**
```json
{
  "valid": true,
  "message": "Phone number is valid"
}
```

OR

```json
{
  "valid": false,
  "message": "Email must include @ symbol. Please provide complete email."
}
```

**Benefits:**
- Structured, predictable format
- Easy to parse and handle
- Supports complex error messages
- Machine-readable

### 3. Function Calling Support

**Available Functions:**

#### `call_openrouter_with_functions()`
Enables the LLM to call predefined functions:

```python
functions = [
    {
        "type": "function",
        "function": {
            "name": "save_user_data",
            "description": "Save user registration data",
            "parameters": {
                "type": "object",
                "properties": {
                    "phone": {"type": "string"},
                    "email": {"type": "string"},
                    "name": {"type": "string"},
                    "age": {"type": "integer"}
                },
                "required": ["phone", "email", "name", "age"]
            }
        }
    }
]
```

**Response Format:**
```json
{
  "type": "function_call",
  "function": "save_user_data",
  "arguments": {
    "phone": "+1-555-1234",
    "email": "user@example.com",
    "name": "John Doe",
    "age": 25
  },
  "content": "I've collected all your information. Saving now..."
}
```

### 4. Validation System with JSON

**Flow:**
1. User provides input
2. Send to LLM with structured output request
3. LLM returns JSON: `{"valid": bool, "message": str}`
4. Extract JSON (handles broken format)
5. Proceed or show error

**Code Example:**
```python
# Validate phone number
system_prompt = """Validate phone number.
Respond ONLY with JSON:
{"valid": true, "message": "..."} OR
{"valid": false, "message": "..."}"""

response = call_openrouter(user_input, system_prompt)
result = extract_json_from_text(response)

if result['valid']:
    # Continue
else:
    # Show result['message'] to user
```

## Advanced Validation Examples

### Phone Number Validation

**User Input:** `"abc123"`

**LLM Response:**
```json
{
  "valid": false,
  "message": "That doesn't look like a phone number. Phone numbers should contain digits and may include +, -, or spaces. For example: +1-555-1234 or 5551234. Please provide a valid phone number."
}
```

**User Sees:** The message field content

### Email Validation

**User Input:** `"user@domain"`

**LLM Response:**
```json
{
  "valid": false,
  "message": "Email is missing the top-level domain (like .com, .org, .net). A complete email looks like: user@domain.com. Please provide a complete email address."
}
```

### Name Validation

**User Input:** `"12345"`

**LLM Response:**
```json
{
  "valid": false,
  "message": "A name should contain letters, not just numbers. Please enter your real name (e.g., John Doe)."
}
```

### Age Validation

**User Input:** `"two hundred"`

**LLM Response:**
```json
{
  "valid": false,
  "message": "Please enter your age as a number (e.g., 25, 30, 40). The age should be between 1 and 150."
}
```

## Error Handling

### Robust JSON Parsing

**Scenario 1: LLM adds explanation**
```
Input: "Let me validate that: {\"valid\": true, \"message\": \"OK\"}"
Regex extracts: {\"valid\": true, \"message\": \"OK\"}
Result: Success ✅
```

**Scenario 2: Broken JSON**
```
Input: "{valid: true, message: 'OK'}"  # Missing quotes
Regex attempts extraction
Falls back to string matching
Result: Handled ✅
```

**Scenario 3: No JSON at all**
```
Input: "VALID - looks good!"
JSON extraction fails
Fallback: Check for "VALID" keyword
Result: Handled ✅
```

## Response Format Specification

### For Validation
```json
{
  "valid": boolean,
  "message": string
}
```

### For Function Calls
```json
{
  "type": "function_call",
  "function": "function_name",
  "arguments": {
    "param1": "value1",
    "param2": "value2"
  },
  "content": "Optional text response"
}
```

### For Text Responses
```json
{
  "type": "text",
  "content": "The text response"
}
```

### For Errors
```json
{
  "type": "error",
  "content": "Error message"
}
```

## Integration with State Machine

The structured output integrates seamlessly with the state machine:

```python
# In WAITING_EMAIL state
email = user_message.strip()
is_valid, error_msg = validate_with_llm(email, 'email')

if not is_valid:
    # error_msg contains the JSON message field
    response = error_msg
else:
    # Proceed to next state
    session['state'] = State.WAITING_NAME
```

## Benefits of Structured Output

1. **Reliability**: JSON format is predictable and parseable
2. **Error Handling**: Regex handles malformed responses
3. **Rich Feedback**: Message field can contain detailed guidance
4. **Type Safety**: Boolean for validation, string for messages
5. **Extensibility**: Easy to add more fields (severity, suggestions, etc.)
6. **Function Calling**: Enable LLM to call database functions directly
7. **Debugging**: Structured logs are easier to parse and analyze

## Configuration

### API Call with JSON Mode
```python
data = {
    "model": MODEL_NAME,
    "messages": messages,
    "response_format": {"type": "json_object"}  # Optional
}
```

### Regex Patterns

**Extract object:** `r'\{[\s\S]*\}'`
- Matches first { to last }
- Handles newlines and whitespace

**Extract array:** `r'\[[\s\S]*\]'`
- Matches first [ to last ]
- For array responses

## Testing Structured Output

```bash
# Run validation tests
pytest tests/test_app_unit.py::TestStateMachine -v

# All tests still pass with JSON validation
pytest tests/ -v
```

## Future Enhancements

1. **Schema Validation**: Validate JSON against schemas
2. **Multiple Extractions**: Handle multiple JSON objects
3. **Streaming**: Support streaming JSON responses
4. **Caching**: Cache validation results
5. **Analytics**: Log JSON responses for analysis
6. **Custom Functions**: Add more LLM-callable functions:
   - `update_user_field()`
   - `delete_user()`
   - `search_users()`

---

**Status**: ✅ Implemented and tested
**Impact**: More robust, predictable, and maintainable validation system
