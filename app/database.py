import sqlite3
import os

# Путь к файлу базы данных
DB_NAME = os.getenv("DB_PATH", "diary_M_S_7.db")

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Таблица книг
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books_M_S_7 (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            status TEXT DEFAULT 'planned',
            rating INTEGER
        )
    """)
    
    # Таблица заметок, привязанная к книге
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes_M_S_7 (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            page INTEGER,
            FOREIGN KEY (book_id) REFERENCES books_M_S_7 (id)
        )
    """)
    
    conn.commit()
    conn.close()
