import sqlite3

DB_NAME = "jobs.db"


def create_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            position TEXT NOT NULL,
            status TEXT NOT NULL,
            date TEXT NOT NULL,
            notes TEXT
        )
    """)

    conn.commit()
    conn.close()


def add_job(company, position, status, date, notes):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO jobs (company, position, status, date, notes)
        VALUES (?, ?, ?, ?, ?)
    """, (company, position, status, date, notes))

    conn.commit()
    conn.close()
def get_all_jobs():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, company, position, status, date, notes
        FROM jobs
    """)

    jobs = cursor.fetchall()

    conn.close()

    return jobs
def update_job(job_id, company, position, status, date, notes):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE jobs
        SET company = ?,
            position = ?,
            status = ?,
            date = ?,
            notes = ?
        WHERE id = ?
    """, (company, position, status, date, notes, job_id))

    conn.commit()
    conn.close()   
def delete_job_db(job_id):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM jobs
        WHERE id = ?
    """, (job_id,))

    conn.commit()
    conn.close()    
def get_dashboard_stats():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    stats = {}

    cursor.execute("SELECT COUNT(*) FROM jobs")
    stats["applications"] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM jobs WHERE status='Interview'")
    stats["interviews"] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM jobs WHERE status='Offer'")
    stats["offers"] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM jobs WHERE status='Rejected'")
    stats["rejected"] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM jobs WHERE status='Applied'")
    stats["applied"] = cursor.fetchone()[0]

    conn.close()

    return stats