import os
import google.generativeai as genai
from flask import Flask, request, render_template, jsonify, session
from pypdf import PdfReader
from docx import Document
import mimetypes

# --- 1. Flask App Setup ---
app = Flask(__name__, template_folder='templates', static_folder='static')
# A secret key is required for Flask sessions (to store chat history)
app.secret_key = 'bilal-super-secret-key-12345' 

# --- 2. Gemini API Setup ---
try:
    # IMPORTANT: Set your API Key in your terminal before running
    API_KEY = os.environ["GEMINI_API_KEY"]
    genai.configure(api_key=API_KEY)
except KeyError:
    print("!!! IMPORTANT: 'GEMINI_API_KEY' environment variable is not set.")
    print("!!! Please run this command in your terminal (with your key):")
    print("!!! (Windows CMD): set GEMINI_API_KEY=AIzaSy...[your_key]")
    print("!!! (PowerShell): $env:GEMINI_API_KEY=\"AIzaSy...[your_key]\"")
    API_KEY = None # Set to None to prevent crashes

# --- 3. (THE FIX) Helper Function to make chat history "JSON Serializable" ---
def history_to_serializable(history):
    """
    Converts Gemini's complex 'Content' objects into a simple,
    JSON-safe list of dictionaries that Flask's session can store.
    """
    serializable = []
    for msg in history:
        # Check if parts exist and have text
        parts_text = [part.text for part in msg.parts if hasattr(part, 'text')]
        serializable.append({
            'role': msg.role,
            'parts': parts_text
        })
    return serializable

# --- 4. Helper Function (to read CV files) ---
def read_cv(file_storage):
    """Extracts text from PDF or DOCX files."""
    text = ""
    try:
        # Guess the file type
        mime_type, _ = mimetypes.guess_type(file_storage.filename)
        
        if mime_type == 'application/pdf':
            reader = PdfReader(file_storage.stream)
            for page in reader.pages:
                text += page.extract_text() or ""
        elif mime_type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
            doc = Document(file_storage.stream)
            for para in doc.paragraphs:
                text += para.text + "\n"
        else:
            return f"Error: Unsupported file type ({mime_type}). Please upload PDF or DOCX."
            
    except Exception as e:
        return f"Error reading file: {str(e)}"
    return text

# --- 5. Main Routes (Web Pages) ---

@app.route('/')
def index():
    """Renders the main homepage."""
    session.clear() # Clear old chat history for a fresh start
    return render_template('index.html')

@app.route('/start_interview', methods=['POST'])
def start_interview():
    """Starts the interview (called by the 'Start' button)."""
    if not API_KEY:
        return jsonify({'message': 'Error: Server is not configured with a GEMINI_API_KEY.'}), 500

    try:
        role = request.form.get('role', 'Generalist')
        cv_text = ""
        
        # Check if a CV file was uploaded
        if 'cv_file' in request.files:
            cv_file = request.files['cv_file']
            if cv_file.filename != '':
                cv_text = read_cv(cv_file)
                if "Error:" in cv_text:
                    # If file reading failed, return the error
                    return jsonify({'message': cv_text}), 400

        # --- This is the AI's "Brain" (System Prompt) ---
        # (Note: gemini-pro uses 'system_instruction' differently, 
        # so we will build the history manually)
        
        system_prompt = f"""
        You are 'InterviewCopilot', a professional UK-based technical recruiter and interview coach.
        Your goal is to conduct a realistic and challenging interview.

        USER'S DETAILS:
        1.  Interviewing for Role: {role}
        2.  User's CV: {cv_text if cv_text else 'No CV provided'}

        YOUR RULES (Very Important):
        1.  Tailor your questions to the specific '{role}' and the user's CV (if provided).
        2.  Ask ONLY ONE (1) question at a time.
        3.  When the user answers, provide constructive feedback (1-2 lines) on what was good and what could be improved.
        4.  IMMEDIATELY after giving feedback, ask the next question.
        5.  Start now: Introduce yourself, thank the user for the role/cv, and ask your first question.
        """

        # --- MODEL NAME CHANGED ---
        # Using 'gemini-pro', the 100% free model that doesn't need a billing account.
        model = genai.GenerativeModel(model_name='models/gemini-2.5-flash-preview-09-2025')
        
        # 'gemini-pro' works best when the system prompt is part of the first message.
        initial_history = [
            {'role': 'user', 'parts': [system_prompt, "START_INTERVIEW_NOW"]}
        ]
        
        # Start the chat session
        chat_session = model.start_chat(history=initial_history)
        
        # Get the first response (AI introduces itself and asks Q1)
        response = chat_session.send_message("OK") # Send a dummy message to get the first response

        # --- THIS IS THE FIX ---
        # Save the JSON-safe version of the history to the session
        session['chat_history'] = history_to_serializable(chat_session.history)
        
        return jsonify({'message': response.text})

    except Exception as e:
        # Print the real error to the terminal for debugging
        print(f"!!! ERROR in /start_interview: {str(e)}")
        return jsonify({'message': f'Server Error: {str(e)}'}), 500

@app.route('/chat', methods=['POST'])
def chat():
    """Handles the back-and-forth chat messages."""
    if 'chat_history' not in session:
        return jsonify({'message': 'Error: Interview session not found. Please start over.'}), 400

    try:
        user_message = request.json['message']
        
        # Load the simple, JSON-safe history from the session
        history = session['chat_history']
        
        # --- MODEL NAME CHANGED ---
        model = genai.GenerativeModel(model_name='models/gemini-2.5-flash-preview-09-2025')
        chat_session = model.start_chat(history=history) # Re-initialize with history

        # Get the AI's next response
        response = chat_session.send_message(user_message)
        
        # --- THIS IS THE FIX ---
        # Save the updated, JSON-safe history back to the session
        session['chat_history'] = history_to_serializable(chat_session.history)
        
        return jsonify({'message': response.text})

    except Exception as e:
        # Print the real error to the terminal
        print(f"!!! ERROR in /chat: {str(e)}")
        return jsonify({'message': f'Server Error: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)