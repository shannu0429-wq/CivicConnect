import os
import datetime
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, '.env'), override=False)


def _env_bool(name, default=False):
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in ('true', '1', 't', 'yes')


def _normalize_database_url(url):
    if not url:
        return None
    url = url.strip()
    if url.startswith('postgres://'):
        url = 'postgresql://' + url[len('postgres://'):]
    return url


class Config:
    BASE_DIR = BASE_DIR
    IS_PRODUCTION = bool(os.getenv('RENDER')) or os.getenv('FLASK_ENV', '').lower() == 'production'

    SECRET_KEY = os.getenv('SECRET_KEY') or 'civicconnect_dev_only_fallback_key_change_me'

    DATABASE_URL = _normalize_database_url(os.getenv('DATABASE_URL'))
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'civicconnect_db')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    DB_POOL_SIZE = int(os.getenv('DB_POOL_SIZE', 5))

    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER') or os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 10 * 1024 * 1024))
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

    WTF_CSRF_ENABLED = _env_bool('WTF_CSRF_ENABLED', True)
    WTF_CSRF_TIME_LIMIT = None

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = os.getenv('SESSION_COOKIE_SAMESITE', 'Lax')
    SESSION_COOKIE_SECURE = _env_bool('SESSION_COOKIE_SECURE', IS_PRODUCTION)
    PERMANENT_SESSION_LIFETIME = datetime.timedelta(days=7)

    CORS_ORIGINS = [o.strip() for o in os.getenv('CORS_ORIGINS', '').split(',') if o.strip()]
