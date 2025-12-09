import os
import json
import re
import requests
from flask import Flask, request, jsonify, session, render_template
from dotenv import load_dotenv
from database import init_db, get_user_by_phone, create_user, update_user

load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)

OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')
MODEL_NAME = os.getenv('MODEL_NAME', 'x-ai/grok-beta')

# State Machine States
class State:
    INITIAL = 'initial'
    WAITING_PHONE = 'waiting_phone'
    WAITING_EMAIL = 'waiting_email'
    WAITING_NAME = 'waiting_name'
    WAITING_AGE = 'waiting_age'
    REGISTERED = 'registered'
    WAITING_ACTION = 'waiting_action'
    WAITING_UPDATE_FIELD = 'waiting_update_field'
    WAITING_UPDATE_VALUE = 'waiting_update_value'

def extract_json_from_text(text):
    """Extract JSON from text that might have prefix/suffix or be broken"""
    try:
        # Try direct JSON parse first
        return json.loads(text)
    except json.JSONDecodeError:
        # Use regex to find JSON-like structure
        # Look for content between { and }
        json_match = re.search(r'\{[\s\S]*\}', text)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

        # Look for content between [ and ]
        json_match = re.search(r'\[[\s\S]*\]', text)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

        # If all fails, return None
        return None

def call_openrouter(user_message, system_prompt=None, response_format=None):
    """Call OpenRouter API with Grok model"""
    url = "https://openrouter.ai/api/v1/chat/completions"

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_message})

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": MODEL_NAME,
        "messages": messages
    }

    # Add response format for structured output if specified
    if response_format:
        data["response_format"] = response_format

    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content']
    except requests.exceptions.Timeout:
        return "I'm taking a bit longer than usual to respond. Please try again."
    except requests.exceptions.ConnectionError:
        return "I'm having trouble connecting right now. Please check your internet connection and try again."
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            return "Oops! There's an authentication issue. Please contact support."
        elif e.response.status_code == 429:
            return "I'm a bit busy at the moment. Please wait a few seconds and try again."
        else:
            return "I encountered an unexpected issue. Let me try to help you anyway! Please try again or rephrase your message."
    except Exception as e:
        return "Something unexpected happened, but don't worry! Please try again or type 'reset' to start over."

def call_openrouter_with_functions(user_message, system_prompt, functions):
    """Call OpenRouter with function calling capability"""
    url = "https://openrouter.ai/api/v1/chat/completions"

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_message})

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": MODEL_NAME,
        "messages": messages,
        "tools": functions,
        "tool_choice": "auto"
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        result = response.json()['choices'][0]['message']

        # Check if tool was called
        if 'tool_calls' in result and result['tool_calls']:
            return {
                'type': 'function_call',
                'function': result['tool_calls'][0]['function']['name'],
                'arguments': json.loads(result['tool_calls'][0]['function']['arguments']),
                'content': result.get('content', '')
            }
        else:
            return {
                'type': 'text',
                'content': result.get('content', '')
            }
    except requests.exceptions.Timeout:
        return {
            'type': 'error',
            'content': "I'm taking a bit longer than usual. Please try again!"
        }
    except requests.exceptions.ConnectionError:
        return {
            'type': 'error',
            'content': "I'm having connection trouble. Please check your internet and try again."
        }
    except Exception as e:
        return {
            'type': 'error',
            'content': "Something unexpected happened, but don't worry! Please try again."
        }

def validate_with_llm(user_input, field_type):
    """Use LLM to validate user input with structured JSON output"""
    validation_prompts = {
        'phone': """You are validating a phone number input.
Check if the input looks like a valid phone number (can include +, -, spaces, numbers).
Respond ONLY with JSON in this exact format:
{"valid": true, "message": "Phone number is valid"} OR
{"valid": false, "message": "Explanation of what's wrong and ask for proper phone number"}""",

        'email': """You are validating an email address input.
Check if the input looks like a valid email (should have @ and a domain).
Respond ONLY with JSON in this exact format:
{"valid": true, "message": "Email is valid"} OR
{"valid": false, "message": "Explanation of what's wrong and ask for proper email"}""",

        'name': """You are validating a person's name input.
Check if the input looks like a valid name (at least 2 characters, not just numbers).
Respond ONLY with JSON in this exact format:
{"valid": true, "message": "Name is valid"} OR
{"valid": false, "message": "Explanation of what's wrong and ask for proper name"}""",

        'age': """You are validating an age input.
Check if the input is a reasonable age number (1-150).
Respond ONLY with JSON in this exact format:
{"valid": true, "message": "Age is valid"} OR
{"valid": false, "message": "Explanation of what's wrong and ask for valid age"}""",

        'address': """You are validating an address input.
Check if the input looks like a reasonable address (at least some text).
Respond ONLY with JSON in this exact format:
{"valid": true, "message": "Address is valid"} OR
{"valid": false, "message": "Explanation of what's wrong and ask for proper address"}""",

        'occupation': """You are validating an occupation/job title input.
Check if the input looks like a reasonable occupation (at least 2 characters).
Respond ONLY with JSON in this exact format:
{"valid": true, "message": "Occupation is valid"} OR
{"valid": false, "message": "Explanation of what's wrong and ask for proper occupation"}""",

        'notes': """You are validating notes/memo input.
Notes can be any text. Just check it's not empty.
Respond ONLY with JSON in this exact format:
{"valid": true, "message": "Notes are valid"} OR
{"valid": false, "message": "Please provide some text for your notes"}"""
    }

    system_prompt = validation_prompts.get(field_type, "Validate the user input.")
    ai_response = call_openrouter(user_input, system_prompt)

    # Extract JSON from response (handles prefix/suffix)
    result = extract_json_from_text(ai_response)

    # Check if we got an error response
    if isinstance(ai_response, str) and ("I'm" in ai_response or "trouble" in ai_response or "unexpected" in ai_response):
        # This is a friendly error message from API call
        return False, ai_response

    if result and isinstance(result, dict):
        is_valid = result.get('valid', False)
        message = result.get('message', '')
        return is_valid, None if is_valid else message
    else:
        # Fallback to old method if JSON parsing fails
        if 'VALID' in ai_response.upper() and 'INVALID' not in ai_response.upper():
            return True, None
        else:
            error_msg = ai_response.replace('INVALID:', '').strip()
            return False, error_msg if error_msg else "Hmm, that doesn't look quite right. Could you try again?"

def generate_llm_response(context, user_message=None):
    """Generate response using LLM based on context"""
    system_prompt = f"""You are a friendly registration chatbot assistant.
Based on the context, generate a natural, conversational response.
Keep responses concise (2-3 sentences max).
Be warm and helpful.

Context: {context}"""

    prompt = user_message if user_message else context
    return call_openrouter(prompt, system_prompt)

def handle_state_machine(user_message):
    """Handle state machine logic"""
    state = session.get('state', State.INITIAL)
    temp_data = session.get('temp_data', {})

    response = ""

    if state == State.INITIAL:
        session['state'] = State.WAITING_PHONE
        context = "User just started the conversation. Greet them warmly and ask for their phone number to check if they're registered."
        response = generate_llm_response(context, user_message)

    elif state == State.WAITING_PHONE:
        phone = user_message.strip()

        # Validate phone number with LLM
        is_valid, error_msg = validate_with_llm(phone, 'phone')

        if not is_valid:
            response = error_msg
        else:
            user = get_user_by_phone(phone)

            if user:
                session['user_phone'] = phone
                session['state'] = State.WAITING_ACTION
                context = f"User {user.get('name', 'User')} just logged in with phone {phone}. Welcome them back and ask what they'd like to do: view their data or update it."
                response = generate_llm_response(context)
            else:
                temp_data['phone_number'] = phone
                session['temp_data'] = temp_data
                session['state'] = State.WAITING_EMAIL
                context = "User is not registered yet. Tell them you'll help them get set up and ask for their email address."
                response = generate_llm_response(context)

    elif state == State.WAITING_EMAIL:
        email = user_message.strip()

        # Validate email with LLM
        is_valid, error_msg = validate_with_llm(email, 'email')

        if not is_valid:
            response = error_msg
        else:
            temp_data['email'] = email
            session['temp_data'] = temp_data
            session['state'] = State.WAITING_NAME
            context = f"User provided email {email}. Acknowledge it positively and ask for their name."
            response = generate_llm_response(context)

    elif state == State.WAITING_NAME:
        name = user_message.strip()

        # Validate name with LLM
        is_valid, error_msg = validate_with_llm(name, 'name')

        if not is_valid:
            response = error_msg
        else:
            temp_data['name'] = name
            session['temp_data'] = temp_data
            session['state'] = State.WAITING_AGE
            context = f"User's name is {name}. Greet them by name warmly and ask for their age."
            response = generate_llm_response(context)

    elif state == State.WAITING_AGE:
        age_input = user_message.strip()

        # Validate age with LLM
        is_valid, error_msg = validate_with_llm(age_input, 'age')

        if not is_valid:
            response = error_msg
        else:
            try:
                age = int(age_input)
                temp_data['age'] = age

                try:
                    # Create user in database
                    create_user(
                        phone_number=temp_data['phone_number'],
                        email=temp_data['email'],
                        name=temp_data['name'],
                        age=temp_data['age']
                    )

                    session['user_phone'] = temp_data['phone_number']
                    session['state'] = State.WAITING_ACTION
                    session['temp_data'] = {}

                    context = f"User {temp_data['name']} successfully registered! Celebrate this and ask what they'd like to do: view their data or update it."
                    response = generate_llm_response(context)
                except Exception as db_error:
                    context = "There was a database error saving the user. Explain this gently and suggest using 'reset' to start over."
                    response = generate_llm_response(context)
            except ValueError:
                response = "Please enter a valid age (numbers only):"

    elif state == State.WAITING_ACTION:
        user_phone = session.get('user_phone')
        user_intent = user_message.lower()

        if 'view' in user_intent or 'show' in user_intent or 'data' in user_intent or '1' in user_intent:
            try:
                user = get_user_by_phone(user_phone)
                if user:
                    user_data = f"""Phone: {user['phone_number']}, Email: {user['email']}, Name: {user['name']}, Age: {user['age']}
Address: {user.get('address', 'Not set')}, Occupation: {user.get('occupation', 'Not set')}
Notes: {user.get('notes', 'No notes')}"""
                    context = f"Show the user their data in a friendly, organized way:\n{user_data}\n\nThen ask what else they'd like to do."
                    response = generate_llm_response(context)
                else:
                    context = "Couldn't find user data. Apologize and suggest they reset and try again."
                    response = generate_llm_response(context)
            except Exception:
                context = "Database error retrieving user data. Apologize and ask them to try again."
                response = generate_llm_response(context)

        elif 'update' in user_intent or 'change' in user_intent or 'edit' in user_intent or '2' in user_intent:
            session['state'] = State.WAITING_UPDATE_FIELD
            context = "User wants to update their data. List available fields: email, name, age, address, occupation, or notes (for saving memos). Ask which one they'd like to update."
            response = generate_llm_response(context)

        else:
            # Use AI to understand intent
            try:
                system_prompt = "You are a helpful assistant. The user wants to either 'view their data' or 'update their data'. Determine their intent and respond with either 'VIEW' or 'UPDATE' or 'UNCLEAR'. Be brief."
                ai_response = call_openrouter(user_message, system_prompt)

                if 'VIEW' in ai_response.upper():
                    try:
                        user = get_user_by_phone(user_phone)
                        response = f"Here's your information:\n\n📞 Phone: {user['phone_number']}\n📧 Email: {user['email']}\n👤 Name: {user['name']}\n🎂 Age: {user['age']}\n\nWhat else would you like to do?"
                    except Exception:
                        response = "I'm having trouble getting your data. Please try again!"
                elif 'UPDATE' in ai_response.upper():
                    session['state'] = State.WAITING_UPDATE_FIELD
                    response = "What would you like to update? (email, name, or age)"
                else:
                    response = "I didn't quite catch that! Would you like to:\n1. View your data\n2. Update your data"
            except Exception:
                response = "I'm not sure what you'd like to do. Would you like to:\n1. View your data\n2. Update your data"

    elif state == State.WAITING_UPDATE_FIELD:
        field = user_message.lower().strip()
        # Support both "notes" and "memo/memos" as field names
        if field in ['memo', 'memos']:
            field = 'notes'

        if field in ['email', 'name', 'age', 'address', 'occupation', 'notes']:
            temp_data['update_field'] = field
            session['temp_data'] = temp_data
            session['state'] = State.WAITING_UPDATE_VALUE

            if field == 'notes':
                context = "User wants to save notes/memos. Ask them to type their note or memo."
            else:
                context = f"User wants to update their {field}. Ask for the new {field} value."
            response = generate_llm_response(context)
        else:
            context = "User provided invalid field name. Kindly remind them to choose: email, name, age, address, occupation, or notes."
            response = generate_llm_response(context)

    elif state == State.WAITING_UPDATE_VALUE:
        field = temp_data.get('update_field')
        value = user_message.strip()

        # Validate based on field type
        is_valid, error_msg = validate_with_llm(value, field if field != 'email' else 'email')

        if not is_valid:
            response = error_msg
        else:
            if field == 'age':
                try:
                    value = int(value)
                except ValueError:
                    response = "Please enter a valid age (numbers only):"
                    return response

            try:
                user_phone = session.get('user_phone')
                update_user(user_phone, **{field: value})

                session['state'] = State.WAITING_ACTION
                session['temp_data'] = {}
                context = f"User successfully updated their {field} to {value}. Celebrate and ask what else they'd like to do."
                response = generate_llm_response(context)
            except Exception:
                context = f"Error updating {field}. Apologize and suggest trying again or resetting."
                response = generate_llm_response(context)

    return response

@app.route('/')
def index():
    """Serve the HTML UI"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    data = request.json
    user_message = data.get('message', '')

    if not user_message:
        return jsonify({'error': 'No message provided'}), 400

    response = handle_state_machine(user_message)

    return jsonify({
        'response': response,
        'state': session.get('state'),
        'state_name': session.get('state', 'unknown')  # For debugging
    })

@app.route('/reset', methods=['POST'])
def reset():
    """Reset the session"""
    session.clear()
    return jsonify({'message': 'Session reset successfully'})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=8000)
