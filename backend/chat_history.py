
import sqlite3
from pathlib import Path

# Store the database inside the backend folder
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "chat_history.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection



def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    # Store each PDF conversation
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            document_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Store questions and AI answers
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            sources TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE
        )
    """)

    connection.commit()
    connection.close()


def create_conversation(title, document_path=None):
    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO conversations (title, document_path)
        VALUES (?, ?)
    """, (title, document_path))

    conversation_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return conversation_id


def save_message(conversation_id, role, content, sources=None):
    import json

    connection = get_connection()

    cursor = connection.cursor()

    sources_json = json.dumps(sources) if sources is not None else None

    cursor.execute("""
        INSERT INTO messages
        (conversation_id, role, content, sources)
        VALUES (?, ?, ?, ?)
    """, (conversation_id, role, content, sources_json))

    cursor.execute("""
        UPDATE conversations
        SET updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (conversation_id,))

    connection.commit()
    connection.close()


def get_all_conversations():
    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM conversations
        ORDER BY updated_at DESC, id DESC
    """)

    conversations = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return conversations


def get_conversation_messages(conversation_id):
    import json

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM messages
        WHERE conversation_id = ?
        ORDER BY id ASC
    """, (conversation_id,))

    messages = []

    for row in cursor.fetchall():
        message = dict(row)

        if message["sources"]:
            message["sources"] = json.loads(message["sources"])
        else:
            message["sources"] = []

        messages.append(message)

    connection.close()

    return messages


def get_conversation(conversation_id):
    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM conversations
        WHERE id = ?
    """, (conversation_id,))

    row = cursor.fetchone()

    connection.close()

    return dict(row) if row else None

    # Store questions and AI answers
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            sources TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE
        )
    """)

    connection.commit()
    connection.close()


def delete_conversation(conversation_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM conversations
        WHERE id = ?
    """, (conversation_id,))

    deleted = cursor.rowcount > 0

    connection.commit()
    connection.close()

    return deleted
