from dotenv import load_dotenv
import os

load_dotenv()


SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM","HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
DATABASE_URL = os.getenv("DATABASE_URL")
RESET_TOKEN_EXPIRATION_MINUTES = int(os.getenv("RESET_TOKEN_EXPIRATION_MINUTES", "60"))
RESET_PASSWORD_URL = os.getenv("RESET_PASSWORD_URL")
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
SENDGRID_FROM_EMAIL = os.getenv("SENDGRID_FROM_EMAIL")
RESET_MAX_ATTEMPTS = int(os.getenv("RESET_MAX_ATTEMPTS", "3"))
RESET_WINDOW_MINUTES = int(os.getenv("RESET_WINDOW_MINUTES", "15"))

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8000/auth/google/callback")

PRODUCTS_API_URL = os.getenv("PRODUCTS_API_URL", "https://products-d72j.onrender.com")
API_BASE_URL = os.getenv("API_BASE_URL", "https://user-bbey.onrender.com")
