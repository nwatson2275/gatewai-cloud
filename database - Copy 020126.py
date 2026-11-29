import sqlite3
import os
from datetime import datetime

# --- 1. DATABASE PATH HELPERS ---
def get_project_db_path(base_dir, project_name):
    """Constructs the path to the project-specific database."""
    proj_dir = os.path.join(base_dir, project_name)
    if not os.path.exists(proj_dir):
        os.makedirs(proj_dir)
    return os.path.join(proj_dir, "project.db")

def get_system_db_path(base_dir):
    """Constructs the path to the global system database."""
    if not os.path.exists(base_dir):
        os.makedirs(base_dir)
    return os.path.join(base_dir, "system.db")

def add_ai_managed_column(db_path):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    try:
        c.execute("ALTER TABLE memory_slots ADD COLUMN ai_managed BOOLEAN DEFAULT FALSE")
        conn.commit()
        print("Added 'ai_managed' column to memory_slots")
    except sqlite3.OperationalError as e:
        print(f"Column 'ai_managed' likely already exists: {e}")
    conn.close()

def create_ai_edits_table(db_path):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS ai_edits (
            edit_id INTEGER PRIMARY KEY AUTOINCREMENT,
            slot_name TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            old_content TEXT,
            new_content TEXT,
            edit_summary TEXT,
            FOREIGN KEY (slot_name) REFERENCES memory_slots(slot_name)
        )
    """)
    conn.commit()
    conn.close()

# database.py

def get_ai_edit_history(db_path, slot_name):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("SELECT edit_id, timestamp, old_content, new_content, edit_summary FROM ai_edits WHERE slot_name = ? ORDER BY timestamp DESC", (slot_name,))
    rows = c.fetchall()
    conn.close()
    # Convert rows to a list of dictionaries
    history = []
    for row in rows:
        history.append({
            'edit_id': row[0],
            'timestamp': row[1],
            'old_content': row[2],
            'new_content': row[3],
            'edit_summary': row[4]
        })
    return history

def undo_ai_edit(db_path, edit_id, slot_name):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    # 1. Get the old_content
    c.execute("SELECT old_content FROM ai_edits WHERE edit_id = ?", (edit_id,))
    result = c.fetchone()
    if result:
        old_content = result[0]

        # 2. Update the memory_slots table with the old_content
        c.execute("UPDATE memory_slots SET content = ? WHERE slot_name = ?", (old_content, slot_name))

        # 3. Delete the edit from ai_edits
        c.execute("DELETE FROM ai_edits WHERE edit_id = ?", (edit_id,))

        conn.commit()
    else:
        print(f"Edit with id {edit_id} not found.")
    conn.close()

def set_ai_managed_status(db_path, slot_name, ai_managed):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("UPDATE memory_slots SET ai_managed = ? WHERE slot_name = ?", (ai_managed, slot_name))
    conn.commit()
    conn.close()

def migrate_db(db_path):
    add_ai_managed_column(db_path)
    create_ai_edits_table(db_path)



# --- 2. DATABASE INITIALIZATION & MIGRATION ---
def _add_column_if_not_exists(cursor, table_name, column_name, column_def):
    """Utility to safely add a column to a table if it doesn't exist."""
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [row[1] for row in cursor.fetchall()]
    if column_name not in columns:
        cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_def}")
        print(f"Added column '{column_name}' to table '{table_name}'.")

def init_db(db_path):
    """Initializes the database, creating tables and adding new columns if needed."""
    with sqlite3.connect(db_path) as conn:
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS memory_slots (
                slot_name TEXT PRIMARY KEY,
                content TEXT,
                slot_type TEXT,
                description TEXT,
                scope TEXT,
                owner_id TEXT,
                last_updated TIMESTAMP
            )
        """)

        # --- [NEW] DTN METADATA MIGRATION ---
        # Safely add the new columns for the Distributed Truth Network
        _add_column_if_not_exists(c, 'memory_slots', 'is_distributed', 'BOOLEAN DEFAULT 0')
        _add_column_if_not_exists(c, 'memory_slots', 'part_of_dtn', 'BOOLEAN DEFAULT 0')

        conn.commit()

# This function remains for legacy projects but is less critical now.
def migrate_flat_files(project_dir, db_path):
    """One-time migration of legacy flat files to the SQLite database."""
    # This function would need to be updated if we expect flat files to have this new metadata,
    # but for now, we assume it's for migrating old data which will have default False values.
    pass 

# --- 3. CORE CRUD OPERATIONS (Create, Read, Update, Delete) ---
# database.py
def save_slot(proj_db, sys_db, slot_name, content, slot_type, description, scope, owner_id='system', is_distributed=False, part_of_dtn=False, ai_managed=False, old_content=None, edit_summary=None):
    # Determine which database to connect to based on scope
    target_db_path = sys_db if scope == 'global' else proj_db
    if not target_db_path:
        print(f"ERROR: No database path provided for scope '{scope}' for slot '{slot_name}'. Skipping save.")
        return

    conn = sqlite3.connect(target_db_path)
    c = conn.cursor()
    try:
        # Check if the slot already exists
        c.execute("SELECT content FROM memory_slots WHERE slot_name = ?", (slot_name,))
        existing_row = c.fetchone()
        old_content = existing_row[0] if existing_row else None

        # If the slot exists and ai_managed is True, log the edit
        if old_content is not None and ai_managed:
            c.execute("INSERT INTO ai_edits (slot_name, old_content, new_content, edit_summary) VALUES (?, ?, ?, ?)",
                      (slot_name, old_content, content, edit_summary))

        # Update or Insert the slot
        c.execute("""
            INSERT INTO memory_slots (slot_name, content, slot_type, description, scope, owner_id, is_distributed, part_of_dtn, ai_managed)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(slot_name) DO UPDATE SET
                content = excluded.content,
                slot_type = excluded.slot_type,
                description = excluded.description,
                scope = excluded.scope,
                owner_id = excluded.owner_id,
                is_distributed = excluded.is_distributed,
                part_of_dtn = excluded.part_of_dtn,
                ai_managed = excluded.ai_managed
        """, (slot_name, content, slot_type, description, scope, owner_id, int(is_distributed), int(part_of_dtn), ai_managed))

        conn.commit()
    except Exception as e:
        print(f"Database save error: {e}")
    finally:
        conn.close()
        

def load_all_slots(proj_db=None, sys_db=None, active_lens=None):
    """Loads all relevant slots from a database, now including DTN and ai_managed metadata."""
    slots_meta = {}
    db_paths = [p for p in [proj_db, sys_db] if p]

    for db_path in db_paths:
        if not os.path.exists(db_path): continue
        with sqlite3.connect(db_path) as conn:
            c = conn.cursor()
            # Select all slots, filtering by lens if applicable
            query = """
                SELECT 
                    slot_name, content, slot_type, description, scope, owner_id, last_updated,
                    is_distributed, part_of_dtn, ai_managed
                FROM memory_slots 
                WHERE scope != 'lens' OR (scope = 'lens' AND owner_id = ?)
            """
            # If no lens is active, we need a query that gets non-lens slots
            if not active_lens:
                query = "SELECT slot_name, content, slot_type, description, scope, owner_id, last_updated, is_distributed, part_of_dtn, ai_managed FROM memory_slots WHERE scope != 'lens'"
                params = []
            else:
                params = [active_lens]

            c.execute(query, params)
            rows = c.fetchall()

            for row in rows:
                slot_name = row[0]
                # Project DB always overrides System DB if a slot with the same name exists
                if slot_name not in slots_meta:
                    slots_meta[slot_name] = {
                        "slot_name": slot_name,
                        "content": row[1],
                        "slot_type": row[2],
                        "description": row[3],
                        "scope": row[4],
                        "owner_id": row[5],
                        "last_updated": row[6],
                        "is_distributed": bool(row[7]), # Cast to boolean
                        "part_of_dtn": bool(row[8]),     # Cast to boolean
                        "ai_managed": bool(row[9]) # Cast to boolean and retrieve
                    }
    return slots_meta
    
def delete_slot(proj_db, sys_db, slot_name, scope):
    """Deletes a slot from the appropriate database based on its scope."""
    db_path = sys_db if scope == 'global' else proj_db
    if not db_path or not os.path.exists(db_path): return

    with sqlite3.connect(db_path) as conn:
        c = conn.cursor()
        c.execute("DELETE FROM memory_slots WHERE slot_name = ?", (slot_name,))
        conn.commit()
