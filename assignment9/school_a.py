import sqlite3

# Connect to the database (creates ../db/school.db the first time).
# The db folder is git-ignored, so the database itself never gets pushed.
with sqlite3.connect("../db/school.db") as conn:
    print("Database created and connected successfully.")
    cursor = conn.cursor()

    # IF NOT EXISTS so the script can be run more than once
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Students (
        student_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        age INTEGER,
        major TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Courses (
        course_id INTEGER PRIMARY KEY,
        course_name TEXT NOT NULL UNIQUE,
        instructor_name TEXT
    )
    """)

    # Join table for the many-to-many between Students and Courses
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Enrollments (
        enrollment_id INTEGER PRIMARY KEY,
        student_id INTEGER,
        course_id INTEGER,
        FOREIGN KEY (student_id) REFERENCES Students (student_id),
        FOREIGN KEY (course_id) REFERENCES Courses (course_id)
    )
    """)

    print("Tables created successfully.")

# the with block commits but doesn't close the connection
conn.close()
