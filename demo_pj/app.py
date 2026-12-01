from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from pathlib import Path
import time

import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

# Add CORS headers manually
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Database setup
DATABASE = 'students.db'

DEFAULT_SUBJECT_MAPPING = {
    'BCA': {
        '1st Year': {
            '1st Sem': [
                'Programming in C',
                'Mathematics I',
                'Digital Electronics',
                'Communication Skills',
                'Computer Fundamentals',
                'Environmental Science'
            ],
            '2nd Sem': [
                'Data Structures',
                'Mathematics II',
                'Object Oriented Programming',
                'Database Management System',
                'Web Technologies',
                'Discrete Mathematics'
            ]
        },
        '2nd Year': {
            '3rd Sem': [
                'Java Programming',
                'Computer Networks',
                'Operating Systems',
                'Software Engineering',
                'Python Programming',
                'Data Structures Lab'
            ],
            '4th Sem': [
                'Mobile Application Development',
                'Cloud Computing',
                'Artificial Intelligence',
                'Machine Learning',
                'Cybersecurity',
                'Web Development'
            ]
        },
        '3rd Year': {
            '5th Sem': [
                'Advanced Java',
                'Big Data Analytics',
                'Internet of Things',
                'Blockchain Technology',
                'Project Management',
                'Software Testing'
            ],
            '6th Sem': [
                'Full Stack Development',
                'DevOps',
                'Data Science',
                'E-commerce',
                'Capstone Project',
                'Internship'
            ]
        }
    },
    'MCA': {
        '1st Year': {
            '1st Sem': [
                'Programming in C',
                'Mathematics I',
                'Digital Electronics',
                'Communication Skills',
                'Computer Fundamentals',
                'Environmental Science'
            ],
            '2nd Sem': [
                'Data Structures',
                'Mathematics II',
                'Object Oriented Programming',
                'Database Management System',
                'Web Technologies',
                'Discrete Mathematics'
            ]
        },
        '2nd Year': {
            '3rd Sem': [
                'Java Programming',
                'Computer Networks',
                'Operating Systems',
                'Software Engineering',
                'Python Programming',
                'Data Structures Lab'
            ],
            '4th Sem': [
                'Mobile Application Development',
                'Cloud Computing',
                'Artificial Intelligence',
                'Machine Learning',
                'Cybersecurity',
                'Web Development'
            ]
        }
    }
}

DEFAULT_TIMETABLE = {
    'BCA': {
        '1st Year': {
            '1st Sem': {
                'Monday': ['Programming in C', 'Mathematics I', 'Digital Electronics', 'Communication Skills', 'Computer Fundamentals', 'Environmental Science'],
                'Tuesday': ['Mathematics I', 'Programming in C', 'Communication Skills', 'Digital Electronics', 'Environmental Science', 'Computer Fundamentals'],
                'Wednesday': ['Digital Electronics', 'Computer Fundamentals', 'Programming in C', 'Environmental Science', 'Communication Skills', 'Mathematics I'],
                'Thursday': ['Computer Fundamentals', 'Environmental Science', 'Mathematics I', 'Programming in C', 'Digital Electronics', 'Communication Skills'],
                'Friday': ['Programming in C', 'Digital Electronics', 'Communication Skills', 'Mathematics I', 'Computer Fundamentals', 'Environmental Science']
            },
            '2nd Sem': {
                'Monday': ['Data Structures', 'Mathematics II', 'Object Oriented Programming', 'Database Management System', 'Web Technologies', 'Discrete Mathematics'],
                'Tuesday': ['Mathematics II', 'Data Structures', 'Database Management System', 'Object Oriented Programming', 'Discrete Mathematics', 'Web Technologies'],
                'Wednesday': ['Object Oriented Programming', 'Web Technologies', 'Data Structures', 'Discrete Mathematics', 'Database Management System', 'Mathematics II'],
                'Thursday': ['Web Technologies', 'Discrete Mathematics', 'Mathematics II', 'Data Structures', 'Object Oriented Programming', 'Database Management System'],
                'Friday': ['Data Structures', 'Database Management System', 'Web Technologies', 'Mathematics II', 'Object Oriented Programming', 'Discrete Mathematics']
            }
        },
        '2nd Year': {
            '3rd Sem': {
                'Monday': ['Java Programming', 'Computer Networks', 'Operating Systems', 'Software Engineering', 'Python Programming', 'Data Structures Lab'],
                'Tuesday': ['Operating Systems', 'Java Programming', 'Database Management System', 'Computer Networks', 'Software Engineering', 'Python Programming'],
                'Wednesday': ['Data Structures Lab', 'Communication Skills', 'Operating Systems', 'Java Programming', 'Digital Electronics', 'Computer Networks'],
                'Thursday': ['Python Programming', 'Database Management System', 'Object Oriented Programming', 'Software Engineering', 'Operating Systems', 'Computer Networks'],
                'Friday': ['Java Programming', 'Data Structures Lab', 'Python Programming', 'Digital Electronics', 'Software Engineering', 'Object Oriented Programming']
            },
            '4th Sem': {
                'Monday': ['Mobile Application Development', 'Cloud Computing', 'Artificial Intelligence', 'Machine Learning', 'Cybersecurity', 'Web Development'],
                'Tuesday': ['Cloud Computing', 'Web Development', 'Mobile Application Development', 'Cybersecurity', 'Machine Learning', 'Artificial Intelligence'],
                'Wednesday': ['Artificial Intelligence', 'Web Development', 'E-commerce', 'Cloud Computing', 'Cybersecurity', 'Mobile Application Development'],
                'Thursday': ['Machine Learning', 'Mobile Application Development', 'Cybersecurity', 'Web Development', 'Cloud Computing', 'Artificial Intelligence'],
                'Friday': ['Web Development', 'Machine Learning', 'Cybersecurity', 'Artificial Intelligence', 'Mobile Application Development', 'E-commerce']
            }
        },
        '3rd Year': {
            '5th Sem': {
                'Monday': ['Advanced Java', 'Big Data Analytics', 'Internet of Things', 'Blockchain Technology', 'Project Management', 'Software Testing'],
                'Tuesday': ['Big Data Analytics', 'Advanced Java', 'Blockchain Technology', 'Internet of Things', 'Software Testing', 'Project Management'],
                'Wednesday': ['Internet of Things', 'Project Management', 'Advanced Java', 'Software Testing', 'Big Data Analytics', 'Blockchain Technology'],
                'Thursday': ['Blockchain Technology', 'Software Testing', 'Project Management', 'Advanced Java', 'Internet of Things', 'Big Data Analytics'],
                'Friday': ['Advanced Java', 'Project Management', 'Software Testing', 'Big Data Analytics', 'Internet of Things', 'Blockchain Technology']
            },
            '6th Sem': {
                'Monday': ['Full Stack Development', 'DevOps', 'Data Science', 'E-commerce', 'Capstone Project', 'Internship'],
                'Tuesday': ['DevOps', 'E-commerce', 'Full Stack Development', 'Data Science', 'Internship', 'Capstone Project'],
                'Wednesday': ['Data Science', 'Capstone Project', 'DevOps', 'Internship', 'Full Stack Development', 'E-commerce'],
                'Thursday': ['E-commerce', 'Internship', 'Capstone Project', 'Full Stack Development', 'DevOps', 'Data Science'],
                'Friday': ['Full Stack Development', 'Capstone Project', 'E-commerce', 'DevOps', 'Data Science', 'Internship']
            }
        }
    },
    'MCA': {
        '1st Year': {
            '1st Sem': {
                'Monday': ['Programming in C', 'Mathematics I', 'Digital Electronics', 'Communication Skills', 'Computer Fundamentals', 'Environmental Science'],
                'Tuesday': ['Mathematics I', 'Communication Skills', 'Programming in C', 'Digital Electronics', 'Environmental Science', 'Computer Fundamentals'],
                'Wednesday': ['Computer Fundamentals', 'Programming in C', 'Mathematics I', 'Digital Electronics', 'Communication Skills', 'Environmental Science'],
                'Thursday': ['Digital Electronics', 'Environmental Science', 'Computer Fundamentals', 'Programming in C', 'Mathematics I', 'Communication Skills'],
                'Friday': ['Programming in C', 'Digital Electronics', 'Environmental Science', 'Computer Fundamentals', 'Communication Skills', 'Mathematics I']
            },
            '2nd Sem': {
                'Monday': ['Data Structures', 'Mathematics II', 'Object Oriented Programming', 'Database Management System', 'Web Technologies', 'Discrete Mathematics'],
                'Tuesday': ['Mathematics II', 'Database Management System', 'Data Structures', 'Object Oriented Programming', 'Discrete Mathematics', 'Web Technologies'],
                'Wednesday': ['Object Oriented Programming', 'Web Technologies', 'Mathematics II', 'Discrete Mathematics', 'Database Management System', 'Data Structures'],
                'Thursday': ['Web Technologies', 'Discrete Mathematics', 'Database Management System', 'Mathematics II', 'Object Oriented Programming', 'Data Structures'],
                'Friday': ['Data Structures', 'Object Oriented Programming', 'Web Technologies', 'Mathematics II', 'Database Management System', 'Discrete Mathematics']
            }
        },
        '2nd Year': {
            '3rd Sem': {
                'Monday': ['Java Programming', 'Computer Networks', 'Operating Systems', 'Software Engineering', 'Python Programming', 'Data Structures Lab'],
                'Tuesday': ['Computer Networks', 'Software Engineering', 'Java Programming', 'Operating Systems', 'Data Structures Lab', 'Python Programming'],
                'Wednesday': ['Operating Systems', 'Data Structures Lab', 'Computer Networks', 'Java Programming', 'Software Engineering', 'Python Programming'],
                'Thursday': ['Software Engineering', 'Python Programming', 'Data Structures Lab', 'Computer Networks', 'Java Programming', 'Operating Systems'],
                'Friday': ['Java Programming', 'Operating Systems', 'Python Programming', 'Software Engineering', 'Computer Networks', 'Data Structures Lab']
            },
            '4th Sem': {
                'Monday': ['Mobile Application Development', 'Cloud Computing', 'Artificial Intelligence', 'Machine Learning', 'Cybersecurity', 'Web Development'],
                'Tuesday': ['Cloud Computing', 'Mobile Application Development', 'Machine Learning', 'Artificial Intelligence', 'Web Development', 'Cybersecurity'],
                'Wednesday': ['Artificial Intelligence', 'Web Development', 'Cloud Computing', 'Cybersecurity', 'Machine Learning', 'Mobile Application Development'],
                'Thursday': ['Machine Learning', 'Cybersecurity', 'Artificial Intelligence', 'Cloud Computing', 'Web Development', 'Mobile Application Development'],
                'Friday': ['Web Development', 'Artificial Intelligence', 'Cybersecurity', 'Machine Learning', 'Cloud Computing', 'Mobile Application Development']
            }
        }
    }
}


def seed_timetable_entries(cursor):
    cursor.execute('SELECT COUNT(*) FROM timetable_entries')
    if cursor.fetchone()[0] == 0:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        for course, years in DEFAULT_TIMETABLE.items():
            for year, semesters in years.items():
                for semester, days in semesters.items():
                    for day_index, day in enumerate(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'], start=1):
                        subjects = days.get(day, [])
                        for slot_order, subject in enumerate(subjects, start=1):
                            cursor.execute('''
                                INSERT OR IGNORE INTO timetable_entries (course, year, semester, day, day_index, slot_order, slot_label, slot_type, subject, teacher, created_date)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (
                                course,
                                year,
                                semester,
                                day,
                                day_index,
                                slot_order,
                                ['9:00 - 10:00', '10:15 - 11:15', '11:30 - 12:30', '1:30 - 2:30', '2:45 - 3:45', '4:00 - 5:00'][slot_order - 1],
                                'class',
                                subject,
                                'Prof. Assigned',
                                now
                            ))


def get_db_connection():
    return sqlite3.connect(DATABASE, timeout=30)


def build_subject_mapping(rows):
    mapping = {}
    for row in rows:
        course = row['course']
        year = row['year']
        semester = row['semester']
        subject = row['subject']
        mapping.setdefault(course, {}).setdefault(year, {}).setdefault(semester, []).append(subject)

    for course in mapping:
        for year in mapping[course]:
            for semester in mapping[course][year]:
                mapping[course][year][semester] = sorted(set(mapping[course][year][semester]))
    return mapping


def seed_subject_mapping(cursor):
    cursor.execute('SELECT COUNT(*) FROM subject_mapping')
    if cursor.fetchone()[0] == 0:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        for course, years in DEFAULT_SUBJECT_MAPPING.items():
            for year, semesters in years.items():
                for semester, subjects in semesters.items():
                    for subject in subjects:
                        cursor.execute('''
                            INSERT OR IGNORE INTO subject_mapping (course, year, semester, subject, created_date)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (course, year, semester, subject, now))


def init_db():
    conn = None
    try:
        with sqlite3.connect(DATABASE, timeout=30) as conn:
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            c.execute('''
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    student_id TEXT NOT NULL UNIQUE,
                    course TEXT NOT NULL,
                    year TEXT NOT NULL,
                    password TEXT NOT NULL,
                    registered_date TEXT NOT NULL
                )
            ''')
            c.execute('''
                CREATE TABLE IF NOT EXISTS teachers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    teacher_id TEXT NOT NULL UNIQUE,
                    subject TEXT NOT NULL,
                    password TEXT NOT NULL,
                    registered_date TEXT NOT NULL
                )
            ''')
            c.execute('''
                CREATE TABLE IF NOT EXISTS subjects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    code TEXT NOT NULL UNIQUE,
                    description TEXT,
                    created_date TEXT NOT NULL
                )
            ''')
            c.execute('''
                CREATE TABLE IF NOT EXISTS subject_mapping (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    course TEXT NOT NULL,
                    year TEXT NOT NULL,
                    semester TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    created_date TEXT NOT NULL,
                    UNIQUE(course, year, semester, subject)
                )
            ''')
            c.execute('''
                CREATE TABLE IF NOT EXISTS timetable_entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    course TEXT NOT NULL,
                    year TEXT NOT NULL,
                    semester TEXT NOT NULL,
                    day TEXT NOT NULL,
                    day_index INTEGER NOT NULL,
                    slot_order INTEGER NOT NULL,
                    slot_label TEXT NOT NULL,
                    slot_type TEXT NOT NULL,
                    subject TEXT,
                    teacher TEXT,
                    created_date TEXT NOT NULL,
                    UNIQUE(course, year, semester, day, slot_order)
                )
            ''')
            c.execute('SELECT COUNT(*) FROM subjects')
            if c.fetchone()[0] == 0:
                c.executemany('''
                    INSERT INTO subjects (name, code, description, created_date)
                    VALUES (?, ?, ?, ?)
                ''', [
                    ('Computer Science', 'CS101', 'Core computer science fundamentals', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                    ('Mathematics', 'MA101', 'Foundation mathematics for all students', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                    ('Physics', 'PH101', 'Physics concepts and laboratory work', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
                ])
            seed_subject_mapping(c)
            seed_timetable_entries(c)
            # Cleanup any legacy MCA mappings beyond the current 2-year, 4-semester structure
            c.execute('DELETE FROM subject_mapping WHERE course = ? AND year NOT IN (?, ?)', ('MCA', '1st Year', '2nd Year'))
            c.execute('DELETE FROM subject_mapping WHERE course = ? AND year = ? AND semester NOT IN (?, ?)', ('MCA', '1st Year', '1st Sem', '2nd Sem'))
            c.execute('DELETE FROM subject_mapping WHERE course = ? AND year = ? AND semester NOT IN (?, ?)', ('MCA', '2nd Year', '3rd Sem', '4th Sem'))
            conn.commit()
    except Exception as e:
        print(f"init_db error: {e}")
        raise
    finally:
        if conn:
            conn.close()

# Initialize database on startup
init_db()

# Serve static files
@app.route('/')
def serve_index():
    return send_from_directory('.', 'welcome.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

def log( message ):
    print(message)

# API Endpoints
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    role = data.get('role', 'student')
    log(f"Registering {role}: {data}")
    conn = None

    try:
        with sqlite3.connect(DATABASE, timeout=30) as conn:
            conn.row_factory = sqlite3.Row
            c = conn.cursor()

            if role == 'student':
                c.execute('''
                    INSERT INTO students (name, email, student_id, course, year, password, registered_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    data['name'],
                    data['email'],
                    data['id'],
                    data['course'],
                    data['year'],
                    data['password'],
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                ))
            else:  # teacher
                c.execute('''
                    INSERT INTO teachers (name, email, teacher_id, subject, password, registered_date)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    data['name'],
                    data['email'],
                    data['id'],
                    data['subject'],
                    data['password'],
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                ))

            conn.commit()
            print(f"{role.capitalize()} registered successfully!")
            return jsonify({'success': True, 'message': f'{role.capitalize()} registered successfully!'})

    except sqlite3.IntegrityError:
        print("ID already registered!")
        return jsonify({'success': False, 'message': 'ID already registered!'})
    except sqlite3.OperationalError as e:
        print(f"/api/register OperationalError: {e}")
        return jsonify({'success': False, 'message': f'Database locked in /api/register: {e}'})
    except Exception as e:
        print(f"Error registering: {e}")
        return jsonify({'success': False, 'message': str(e)})
    finally:
        if conn:
            conn.close()

@app.route('/api/students', methods=['GET'])
def get_students():
    conn = None
    try:
        print("Getting students from database...")
        with sqlite3.connect(DATABASE, timeout=30) as conn:
            conn.row_factory = sqlite3.Row
            students = conn.execute('SELECT name, email, student_id, course, year, registered_date FROM students ORDER BY id DESC').fetchall()

        print(f"Found {len(students)} students")
        return jsonify([dict(s) for s in students])
    except sqlite3.OperationalError as e:
        print(f"/api/students OperationalError: {e}")
        return jsonify({'error': f'Database locked in /api/students: {e}'})
    except Exception as e:
        print(f"Error getting students: {e}")
        return jsonify({'error': str(e)})
    finally:
        if conn:
            conn.close()

@app.route('/api/teachers', methods=['GET'])
def get_teachers():
    conn = None
    try:
        with sqlite3.connect(DATABASE, timeout=30) as conn:
            conn.row_factory = sqlite3.Row
            teachers = conn.execute('SELECT name, email, teacher_id, subject, registered_date FROM teachers ORDER BY id DESC').fetchall()
        return jsonify([dict(t) for t in teachers])
    except sqlite3.OperationalError as e:
        print(f"/api/teachers OperationalError: {e}")
        return jsonify({'error': f'Database locked in /api/teachers: {e}'})
    except Exception as e:
        return jsonify({'error': str(e)})
    finally:
        if conn:
            conn.close()

@app.route('/api/subjects', methods=['GET'])
def get_subjects():
    conn = None
    try:
        with sqlite3.connect(DATABASE, timeout=30) as conn:
            conn.row_factory = sqlite3.Row
            subjects = conn.execute('SELECT name, code, description, created_date FROM subjects ORDER BY id DESC').fetchall()
        return jsonify([dict(s) for s in subjects])
    except sqlite3.OperationalError as e:
        print(f"/api/subjects GET OperationalError: {e}")
        return jsonify({'error': f'Database locked in /api/subjects: {e}'})
    except Exception as e:
        return jsonify({'error': str(e)})
    finally:
        if conn:
            conn.close()

@app.route('/api/subjects', methods=['POST'])
def add_subject():
    data = request.json
    conn = None
    try:
        with sqlite3.connect(DATABASE, timeout=30) as conn:
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            c.execute('''
                INSERT INTO subjects (name, code, description, created_date)
                VALUES (?, ?, ?, ?)
            ''', (
                data['name'],
                data['code'],
                data.get('description', ''),
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
            conn.commit()
            return jsonify({'success': True, 'message': 'Subject added successfully!'})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Subject name or code already exists!'})
    except sqlite3.OperationalError as e:
        print(f"/api/subjects POST OperationalError: {e}")
        return jsonify({'success': False, 'message': f'Database locked in /api/subjects: {e}'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})
    finally:
        if conn:
            conn.close()

@app.route('/api/subject-mapping', methods=['GET'])
def get_subject_mapping():
    conn = None
    try:
        course = request.args.get('course')
        year = request.args.get('year')
        semester = request.args.get('semester')

        with sqlite3.connect(DATABASE, timeout=30) as conn:
            conn.row_factory = sqlite3.Row
            query = 'SELECT course, year, semester, subject FROM subject_mapping'
            params = []

            if course or year or semester:
                conditions = []
                if course:
                    conditions.append('course = ?')
                    params.append(course)
                if year:
                    conditions.append('year = ?')
                    params.append(year)
                if semester:
                    conditions.append('semester = ?')
                    params.append(semester)
                query += ' WHERE ' + ' AND '.join(conditions)

            query += ' ORDER BY course, year, semester, subject'
            rows = conn.execute(query, params).fetchall()

        return jsonify(build_subject_mapping(rows))
    except sqlite3.OperationalError as e:
        print(f"/api/subject-mapping GET OperationalError: {e}")
        return jsonify({'error': f'Database locked in /api/subject-mapping: {e}'})
    except Exception as e:
        return jsonify({'error': str(e)})
    finally:
        if conn:
            conn.close()

@app.route('/api/timetable', methods=['GET'])
def get_timetable():
    conn = None
    try:
        course = request.args.get('course')
        year = request.args.get('year')
        semester = request.args.get('semester')

        if not course or not year or not semester:
            return jsonify({'error': 'course, year, and semester are required'}), 400

        with sqlite3.connect(DATABASE, timeout=30) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                '''SELECT day, day_index, slot_order, slot_label, slot_type, subject, teacher
                   FROM timetable_entries
                   WHERE course = ? AND year = ? AND semester = ?
                   ORDER BY day_index, slot_order''',
                (course, year, semester)
            ).fetchall()

        timetable = {}
        for row in rows:
            row = dict(row)
            timetable.setdefault(row['day'], []).append({
                'slot_order': row['slot_order'],
                'slot_label': row['slot_label'],
                'slot_type': row['slot_type'],
                'subject': row['subject'],
                'teacher': row['teacher']
            })

        return jsonify({'course': course, 'year': year, 'semester': semester, 'timetable': timetable})
    except sqlite3.OperationalError as e:
        print(f"/api/timetable OperationalError: {e}")
        return jsonify({'error': f'Database locked in /api/timetable: {e}'})
    except Exception as e:
        return jsonify({'error': str(e)})
    finally:
        if conn:
            conn.close()

@app.route('/api/subject-mapping', methods=['POST'])
def add_subject_mapping():
    data = request.json
    course = data.get('course')
    year = data.get('year')
    semester = data.get('semester')
    subject = data.get('subject')

    if not course or not year or not semester or not subject:
        return jsonify({'success': False, 'message': 'Course, year, semester, and subject are required.'}), 400

    conn = None
    try:
        with sqlite3.connect(DATABASE, timeout=30) as conn:
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            existing = c.execute(
                'SELECT id FROM subject_mapping WHERE course = ? AND year = ? AND semester = ? AND subject = ?',
                (course, year, semester, subject)
            ).fetchone()
            if existing:
                return jsonify({'success': False, 'message': 'This subject mapping already exists.'}), 409

            c.execute('''
                INSERT INTO subject_mapping (course, year, semester, subject, created_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                course,
                year,
                semester,
                subject,
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
            conn.commit()
            return jsonify({'success': True, 'message': 'Subject mapping added successfully!'})
    except sqlite3.OperationalError as e:
        print(f"/api/subject-mapping POST OperationalError: {e}")
        return jsonify({'success': False, 'message': f'Database locked in /api/subject-mapping: {e}'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})
    finally:
        if conn:
            conn.close()

@app.route('/api/students/<student_id>', methods=['DELETE'])
def delete_student(student_id):
    print("i am in api/students")
    conn = None
    try:
        with sqlite3.connect(DATABASE, timeout=30) as conn:
            conn.row_factory = sqlite3.Row
            conn.execute('DELETE FROM students WHERE student_id = ?', (student_id,))
            conn.commit()
        return jsonify({'success': True, 'message': 'Student deleted!'})
    except sqlite3.OperationalError as e:
        print(f"/api/students DELETE OperationalError: {e}")
        return jsonify({'success': False, 'message': f'Database locked in /api/students DELETE: {e}'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})
    finally:
        if conn:
            conn.close()

@app.route('/api/teachers/<teacher_id>', methods=['DELETE'])
def delete_teacher(teacher_id):
    conn = None
    try:
        with sqlite3.connect(DATABASE, timeout=30) as conn:
            conn.row_factory = sqlite3.Row
            conn.execute('DELETE FROM teachers WHERE teacher_id = ?', (teacher_id,))
            conn.commit()
        return jsonify({'success': True, 'message': 'Teacher deleted!'})
    except sqlite3.OperationalError as e:
        print(f"/api/teachers DELETE OperationalError: {e}")
        return jsonify({'success': False, 'message': f'Database locked in /api/teachers DELETE: {e}'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    app.run(debug=True, port=8000)


# --- Media upload support for College Diary ---
UPLOAD_FOLDER = Path('uploads')
UPLOAD_FOLDER.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {
    'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp',
    'mp4', 'webm', 'ogg', 'mov', 'avi'
}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/upload_media', methods=['POST'])
def upload_media():
    files = request.files.getlist('media')
    if not files:
        return jsonify({'paths': []}), 200

    saved_paths = []
    for f in files:
        if f and allowed_file(f.filename):
            filename = secure_filename(f.filename)
            name = f"{int(time.time() * 1000)}_{filename}"
            dest = UPLOAD_FOLDER / name
            f.save(dest)
            saved = dest.exists()
            print(f"upload_media: saved file {dest} exists={saved}")
            saved_paths.append(name)

    return jsonify({'paths': saved_paths}), 200


@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(str(UPLOAD_FOLDER), filename)
