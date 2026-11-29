import sqlite3
import os

# CONFIG
BASE_PROJECT_DIR = "Projects"
# UPDATE THIS to match your specific project folder name exactly as it appears in your file explorer
ACTIVE_PROJECT = "Extra Intelligence platform" 

# PATHS
# Note: Based on your error, your DB is named 'project_data.db' not 'project_memory.db'
proj_db = os.path.join(BASE_PROJECT_DIR, ACTIVE_PROJECT, "project_data.db")
sys_db = os.path.join("System", "system_data.db")

def clean_database(db_path, label):
    if not os.path.exists(db_path):
        print(f"❌ {label} not found at {db_path}")
        return

    print(f"\n--- SCANNING {label} ({db_path}) ---")
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    try:
        # Select by rowid (implicit ID) if explicit ID doesn't exist
        c.execute("SELECT rowid, slot_name, slot_type, scope FROM memory_slots")
        rows = c.fetchall()
        
        if not rows:
            print("   (Empty)")
        else:
            print(f"{'ROWID':<8} {'NAME':<30} {'TYPE':<10} {'SCOPE':<10}")
            print("-" * 60)
            for r in rows:
                print(f"{r[0]:<8} {r[1]:<30} {r[2]:<10} {r[3]:<10}")

            while True:
                choice = input(f"\nEnter ROWID to delete from {label} (or 'q' to skip): ")
                if choice.lower() == 'q': break
                
                try:
                    target_id = int(choice)
                    # Use rowid to delete specifically
                    c.execute("DELETE FROM memory_slots WHERE rowid=?", (target_id,))
                    conn.commit()
                    print(f"✅ Deleted Item with ROWID {target_id}")
                except ValueError:
                    print("Invalid input. Please enter a number.")
                    
    except Exception as e:
        print(f"Error reading {label}: {e}")
    finally:
        conn.close()

# RUN
clean_database(proj_db, "PROJECT DB")
clean_database(sys_db, "SYSTEM DB")

print("\n✨ Done. Restart your Streamlit app to see changes.")