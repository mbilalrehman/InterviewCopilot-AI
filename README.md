# InterviewCopilot-AI
InterviewCopilot AI (CV-Aware Interview Coach)

This is a full-stack, generative AI application that acts as a professional, CV-aware interview coach. The project is built with a Flask (Python) backend and a dynamic HTML/JS/Tailwind frontend.

The AI is powered by Google's gemini-2.5-flash-preview-09-2025 model.

Features

CV-Aware: User can upload their CV (PDF/DOCX), which is read by the backend (pypdf, python-docx).

Role-Specific: User specifies the job role they are interviewing for.

Dynamic System Prompt: The backend combines the user's CV text and the job role into a complex "system prompt" to guide the AI.

Interactive Chat: A clean, responsive chat interface (HTML/JS/Tailwind).

Stateful Memory: The chat history is maintained using Flask Sessions, allowing the AI to remember the entire conversation.

Tech Stack

Backend: Python, Flask, Gunicorn

AI: Google Gemini API (gemini-2.5-flash-preview-09-2025)

Frontend: HTML, Tailwind CSS, JavaScript (Fetch API)

CV Parsing: pypdf, python-docx

Deployment: (Coming Soon - AWS EC2)

How to Run (Local)

Clone the repository:

git clone [your-repo-link]
cd InterviewCopilot-AI


Create and activate a virtual environment:

python -m venv venv
source venv/bin/activate  # (Mac/Linux)
.\venv\Scripts\activate   # (Windows)


Install dependencies:

pip install -r requirements.txt


Set your Gemini API Key in your terminal:

# (Windows CMD)
set GEMINI_API_KEY=AIzaSy...[your_key]

# (PowerShell)
$env:GEMINI_API_KEY="AIzaSy...[your_key]"


Run the Flask app:

python app.py


Open your browser to http://127.0.0.1:5000.
