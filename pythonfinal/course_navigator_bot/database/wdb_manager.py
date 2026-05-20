import sqlite3
from datetime import datetime

DB_PATH = "navigator.db"

def init_db():
    """Инициализация базы данных и создание таблиц."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Таблица пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            registration_date TEXT
        )
    ''')
    
    # Таблица избранных курсов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            course_name TEXT,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
        )
    ''')
    
    # Таблица истории сообщений (Логирование)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS message_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            role TEXT,
            message_text TEXT,
            timestamp TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def register_user(user_id, username, first_name):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('''
        INSERT OR IGNORE INTO users (user_id, username, first_name, registration_date)
        VALUES (?, ?, ?, ?)
    ''', (user_id, username, first_name, date_str))
    conn.commit()
    conn.close()

def log_message(user_id, role, text):
    """Сохранение истории диалога (Запросы и Ответы)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('''
        INSERT INTO message_history (user_id, role, message_text, timestamp)
        VALUES (?, ?, ?, ?)
    ''', (user_id, role, text, timestamp))
    conn.commit()
    conn.close()

def add_to_favorites(user_id, course_name):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Проверим, нет ли уже такого курса в избранном
    cursor.execute("SELECT id FROM favorites WHERE user_id = ? AND course_name = ?", (user_id, course_name))
    if not cursor.fetchone():
        cursor.execute("INSERT INTO favorites (user_id, course_name) VALUES (?, ?)", (user_id, course_name))
        conn.commit()
        conn.close()
        return True
    conn.close()
    return False

def get_favorites(user_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT course_name FROM favorites WHERE user_id = ?", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def clear_favorites(user_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM favorites WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()