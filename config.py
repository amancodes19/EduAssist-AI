import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "EduAssist AI"
DATABASE_PATH = "database/student.db"
UPLOAD_FOLDER = "uploads"

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")