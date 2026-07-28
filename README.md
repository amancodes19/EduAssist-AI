# EduAssist AI

EduAssist AI is a Streamlit student-support application with secure local accounts, Groq-powered study tools, PDF summaries, study planning, and saved chat history.

## Features

- Bcrypt-hashed login and signup with duplicate-user protection
- Ask AI with recent saved chat context
- Notes generator with in-memory PDF download
- Quiz generator
- Text-based PDF summarizer (10 MB maximum; uploads are never written to disk)
- Study planner
- Persistent chat history for the current SQLite database

## Local setup

1. Create and activate a Python 3.12 virtual environment.
2. Run `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and add a Groq API key.
4. Start the application with `streamlit run app.py`.

`database/student.db` is created automatically on first start. Set `EDUASSIST_DB_PATH` to use another writable SQLite location.

## Streamlit Cloud deployment

1. Push this repository without `.env` or database files.
2. In **App settings → Secrets**, add:

   ```toml
   GROQ_API_KEY = "your-groq-api-key"
   # Optional model override:
   # GROQ_MODEL = "llama-3.3-70b-versatile"
   ```

3. Deploy with `app.py` as the entrypoint. `runtime.txt` selects Python 3.12.

Streamlit Cloud permits SQLite writes while an app instance is running, but its local filesystem is ephemeral. Accounts and chat history reset when the instance is rebuilt or restarted; use a persistent external database for durable multi-instance production data.

## Security notes

- Passwords are hashed with bcrypt; plaintext passwords are never stored.
- Database queries are parameterized.
- Groq failures are rendered as safe, actionable messages without exposing API keys.
- Keep `.env` and database backups out of source control.
