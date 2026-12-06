import os
import threading
from contextlib import contextmanager
from werkzeug.security import generate_password_hash
from config import Config

_init_lock = threading.Lock()
_pool_lock = threading.Lock()
_db_initialized = False
_mysql_pool = None
_pg_pool = None


def get_db_engine():
    if Config.DATABASE_URL and Config.DATABASE_URL.startswith('postgresql://'):
        return 'postgres'
    return 'mysql'


def _get_mysql_pool():
    global _mysql_pool
    if _mysql_pool is None:
        with _pool_lock:
            if _mysql_pool is None:
                from mysql.connector import pooling
                pool_size = min(max(Config.DB_POOL_SIZE, 1), 32)
                _mysql_pool = pooling.MySQLConnectionPool(
                    pool_name='civicconnect_pool',
                    pool_size=pool_size,
                    pool_reset_session=True,
                    host=Config.DB_HOST,
                    user=Config.DB_USER,
                    password=Config.DB_PASSWORD,
                    database=Config.DB_NAME,
                    port=Config.DB_PORT,
                    connection_timeout=10,
                )
    return _mysql_pool


def _get_pg_pool():
    global _pg_pool
    if _pg_pool is None:
        with _pool_lock:
            if _pg_pool is None:
                from psycopg.rows import dict_row
                from psycopg_pool import ConnectionPool
                pool_size = max(Config.DB_POOL_SIZE, 3)
                _pg_pool = ConnectionPool(
                    conninfo=Config.DATABASE_URL,
                    min_size=0,
                    max_size=pool_size,
                    max_idle=30,
                    max_lifetime=300,
                    timeout=10,
                    reconnect_timeout=15,
                    check=ConnectionPool.check_connection,
                    kwargs={'row_factory': dict_row, 'connect_timeout': 10},
                )
    return _pg_pool


def _reset_pg_pool():
    global _pg_pool
    with _pool_lock:
        if _pg_pool is not None:
            try:
                _pg_pool.close()
            except Exception:
                pass
            _pg_pool = None


def get_db_connection():
    engine = get_db_engine()
    if engine == 'postgres':
        import psycopg
        from psycopg.rows import dict_row
        return psycopg.connect(Config.DATABASE_URL, row_factory=dict_row, connect_timeout=10)

    import mysql.connector
    try:
        conn = _get_mysql_pool().get_connection()
        if not conn.is_connected():
            conn.reconnect(attempts=2, delay=1)
        return conn
    except mysql.connector.Error:
        return mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            port=Config.DB_PORT,
            connection_timeout=10,
        )


@contextmanager
def _managed_connection():
    engine = get_db_engine()
    if engine == 'postgres':
        import psycopg
        pool_ctx = None
        conn = None
        try:
            pool_ctx = _get_pg_pool().connection()
            conn = pool_ctx.__enter__()
            if conn.closed:
                pool_ctx.__exit__(None, None, None)
                pool_ctx = None
                raise psycopg.OperationalError("Pooled connection was closed")
        except Exception:
            if pool_ctx is not None:
                try:
                    pool_ctx.__exit__(None, None, None)
                except Exception:
                    pass
                pool_ctx = None
            _reset_pg_pool()
            conn = get_db_connection()
            try:
                yield conn, 'postgres'
            finally:
                conn.close()
            return

        exc_info = (None, None, None)
        try:
            yield conn, 'postgres'
        except BaseException as exc:
            exc_info = (type(exc), exc, exc.__traceback__)
            raise
        finally:
            pool_ctx.__exit__(*exc_info)
        return

    conn = get_db_connection()
    try:
        yield conn, 'mysql'
    finally:
        conn.close()


def query_db(query, args=(), one=False):
    with _managed_connection() as (conn, engine):
        if engine == 'postgres':
            with conn.cursor() as cursor:
                cursor.execute(query, args)
                rv = cursor.fetchall()
                return (rv[0] if rv else None) if one else rv

        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, args)
            rv = cursor.fetchall()
            return (rv[0] if rv else None) if one else rv
        finally:
            cursor.close()


def modify_db(query, args=()):
    with _managed_connection() as (conn, engine):
        if engine == 'postgres':
            with conn.cursor() as cursor:
                try:
                    cursor.execute(query, args)
                    conn.commit()
                    return cursor.rowcount
                except Exception:
                    conn.rollback()
                    raise

        cursor = conn.cursor()
        try:
            cursor.execute(query, args)
            conn.commit()
            last_id = cursor.lastrowid
            row_count = cursor.rowcount
            return last_id if last_id else row_count
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()


POSTGRES_SCHEMA_STATEMENTS = [
    """
    CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(100) NOT NULL UNIQUE,
        phone VARCHAR(20) NOT NULL,
        password VARCHAR(255) NOT NULL,
        role VARCHAR(20) NOT NULL DEFAULT 'citizen' CHECK (role IN ('citizen', 'admin')),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS complaints (
        id SERIAL PRIMARY KEY,
        complaint_id VARCHAR(20) NOT NULL UNIQUE,
        user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        title VARCHAR(150) NOT NULL,
        description TEXT NOT NULL,
        category VARCHAR(50) NOT NULL,
        location VARCHAR(200) NOT NULL,
        image VARCHAR(255) DEFAULT NULL,
        priority VARCHAR(20) NOT NULL DEFAULT 'Medium' CHECK (priority IN ('Low', 'Medium', 'High', 'Urgent')),
        status VARCHAR(20) NOT NULL DEFAULT 'Submitted' CHECK (status IN ('Submitted', 'Verified', 'In Progress', 'Resolved', 'Rejected')),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_complaint_id ON complaints (complaint_id)",
    "CREATE INDEX IF NOT EXISTS idx_user_id ON complaints (user_id)",
    "CREATE INDEX IF NOT EXISTS idx_status ON complaints (status)",
    "CREATE INDEX IF NOT EXISTS idx_category ON complaints (category)",
    """
    CREATE TABLE IF NOT EXISTS complaint_history (
        id SERIAL PRIMARY KEY,
        complaint_id VARCHAR(20) NOT NULL REFERENCES complaints(complaint_id) ON DELETE CASCADE,
        updated_by INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        old_status VARCHAR(50) NOT NULL,
        new_status VARCHAR(50) NOT NULL,
        remarks TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_history_complaint ON complaint_history (complaint_id)",
    "CREATE INDEX IF NOT EXISTS idx_history_updater ON complaint_history (updated_by)",
    """
    CREATE OR REPLACE FUNCTION update_complaints_updated_at()
    RETURNS TRIGGER AS $$
    BEGIN
        NEW.updated_at = CURRENT_TIMESTAMP;
        RETURN NEW;
    END;
    $$ LANGUAGE plpgsql
    """,
    "DROP TRIGGER IF EXISTS trg_complaints_updated_at ON complaints",
    """
    CREATE TRIGGER trg_complaints_updated_at
    BEFORE UPDATE ON complaints
    FOR EACH ROW
    EXECUTE FUNCTION update_complaints_updated_at()
    """,
]

MYSQL_SCHEMA_STATEMENTS = [
    """
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(100) NOT NULL UNIQUE,
        phone VARCHAR(20) NOT NULL,
        password VARCHAR(255) NOT NULL,
        role ENUM('citizen', 'admin') NOT NULL DEFAULT 'citizen',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    """
    CREATE TABLE IF NOT EXISTS complaints (
        id INT AUTO_INCREMENT PRIMARY KEY,
        complaint_id VARCHAR(20) NOT NULL UNIQUE,
        user_id INT NOT NULL,
        title VARCHAR(150) NOT NULL,
        description TEXT NOT NULL,
        category VARCHAR(50) NOT NULL,
        location VARCHAR(200) NOT NULL,
        image VARCHAR(255) DEFAULT NULL,
        priority ENUM('Low', 'Medium', 'High', 'Urgent') DEFAULT 'Medium',
        status ENUM('Submitted', 'Verified', 'In Progress', 'Resolved', 'Rejected') DEFAULT 'Submitted',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        INDEX idx_complaint_id (complaint_id),
        INDEX idx_user_id (user_id),
        INDEX idx_status (status),
        INDEX idx_category (category),
        CONSTRAINT fk_complaints_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    """
    CREATE TABLE IF NOT EXISTS complaint_history (
        id INT AUTO_INCREMENT PRIMARY KEY,
        complaint_id VARCHAR(20) NOT NULL,
        updated_by INT NOT NULL,
        old_status VARCHAR(50) NOT NULL,
        new_status VARCHAR(50) NOT NULL,
        remarks TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_history_complaint (complaint_id),
        INDEX idx_history_updater (updated_by),
        CONSTRAINT fk_history_complaint FOREIGN KEY (complaint_id) REFERENCES complaints(complaint_id) ON DELETE CASCADE,
        CONSTRAINT fk_history_updater FOREIGN KEY (updated_by) REFERENCES users(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
]


def ensure_db_initialized(force=False):
    global _db_initialized
    if _db_initialized and not force:
        return True

    with _init_lock:
        if _db_initialized and not force:
            return True

        engine = get_db_engine()
        with _managed_connection() as (conn, _):
            if engine == 'postgres':
                with conn.cursor() as cursor:
                    try:
                        cursor.execute("SELECT pg_advisory_lock(72002026)")
                        for stmt in POSTGRES_SCHEMA_STATEMENTS:
                            cursor.execute(stmt)
                        conn.commit()
                    except Exception:
                        conn.rollback()
                        raise
                    finally:
                        try:
                            cursor.execute("SELECT pg_advisory_unlock(72002026)")
                            conn.commit()
                        except Exception:
                            conn.rollback()
            else:
                cursor = conn.cursor()
                try:
                    for stmt in MYSQL_SCHEMA_STATEMENTS:
                        cursor.execute(stmt)
                    conn.commit()
                except Exception:
                    conn.rollback()
                    raise
                finally:
                    cursor.close()

        ensure_initial_admin()
        _db_initialized = True
        return True


def ensure_initial_admin():
    admin_email = os.getenv('ADMIN_EMAIL', '').strip().lower()
    admin_password = os.getenv('ADMIN_PASSWORD', '').strip()
    if not admin_email or not admin_password:
        return False

    admin_name = os.getenv('ADMIN_NAME', 'System Administrator').strip() or 'System Administrator'
    admin_phone = os.getenv('ADMIN_PHONE', '0000000000').strip() or '0000000000'

    existing = query_db("SELECT id FROM users WHERE email = %s", (admin_email,), one=True)
    if existing:
        return False

    hashed_pw = generate_password_hash(admin_password)
    modify_db(
        "INSERT INTO users (name, email, phone, password, role) VALUES (%s, %s, %s, %s, %s)",
        (admin_name, admin_email, admin_phone, hashed_pw, 'admin'),
    )
    return True


def init_db(schema_path=None):
    if get_db_engine() == 'postgres' or not schema_path:
        return ensure_db_initialized(force=True)

    import mysql.connector
    conn = mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        port=Config.DB_PORT,
        connection_timeout=10,
    )
    cursor = conn.cursor()
    try:
        with open(schema_path, 'r', encoding='utf-8') as f:
            content = f.read()
        statements = content.split(';')
        for stmt in statements:
            cleaned = stmt.strip()
            if cleaned:
                cursor.execute(cleaned)
        conn.commit()
    finally:
        cursor.close()
        conn.close()
