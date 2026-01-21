from flask import Flask, request, jsonify, send_file, session, redirect, url_for, render_template
from flask_cors import CORS
import mysql.connector
import ollama
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)
app.secret_key = 'your_secret_key_here'

# MySQL Connection Configuration
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'chatbot'
}

# Certificate Configuration
UPLOAD_FOLDER = 'certificates'
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Context storage for both systems
user_context = {}
user_sessions = {}

# Original Course/Faculty Aliases
course_aliases = {
    "Msc Artificial Intelligence": ["ai", "artificial intelligence", "msc ai","tell me about ai"],
    "msc data science": ["data science", "msc ds", "msc data"],
    "msc computer science": ["computer science", "msc cs", "msc comp sci"],
    "mca": ["master of computer applications", "mca course"]
}

faculty_aliases = {
    "Dr. G. Gopinath": ["gopinath", "dr. gopinath", "dr. g. gopinath"],
    "Dr. M. Balamurugan": ["balamurugan", "dr. balamurugan"],
    "Dr. E. George Dharma Prakash Raj": ["george raj", "dr. george", "dr. prakash raj"],
    "Dr. M. Lalli": ["dr. lalli", "lalli"],
    "Dr. B. Smitha Evelin Zoraida": ["smitha zoraida", "dr. smitha", "dr. evelin"],
    "Dr. M. Durairaj": ["durairaj", "dr. durairaj"],
    "Dr. P. Sumathy": ["sumathy", "dr. sumathy"],
    "Dr. K. Muthuramalingam": ["muthuramalingam", "dr. muthuramalingam"]
}

days_of_week = ["monday", "tuesday", "wednesday", "thursday", "friday"]

def get_db_connection():
    return mysql.connector.connect(**db_config)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def match_alias(user_input, aliases):
    user_input = user_input.lower()
    for key, alias_list in aliases.items():
        if user_input in [key.lower()] + [alias.lower() for alias in alias_list]:
            return key
    return None

def get_course_details(course_name):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM courses WHERE LOWER(course_name) = LOWER(%s)", (course_name.lower(),))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result

def get_faculty_details(faculty_name):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM faculty WHERE LOWER(faculty_name) = LOWER(%s)", (faculty_name.lower(),))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result

def get_timetable_for_course(course_name):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM timetable WHERE LOWER(course_name) = LOWER(%s)", (course_name.lower(),))
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return format_timetable(result)

def get_timetable_for_day(course_name, day):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM timetable WHERE LOWER(course_name) = LOWER(%s) AND LOWER(day) = LOWER(%s)", 
                   (course_name.lower(), day.lower()))
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return format_timetable(result)

def get_timetable_for_staff(faculty_name):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM staff_timetable WHERE LOWER(faculty_name) = LOWER(%s)", (faculty_name.lower(),))
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return format_timetable(result)

def get_timetable_for_staff_day(faculty_name, day):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM staff_timetable WHERE LOWER(faculty_name) = LOWER(%s) AND LOWER(day) = LOWER(%s)", 
                   (faculty_name.lower(), day.lower()))
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return format_timetable(result)

def format_timetable(records):
    if not records:
        return "No timetable data available."
    return "\n".join(
        [f"{r['day'].capitalize()} - Period {r['period']}: {r['subject']} ({r['start_time']} - {r['end_time']}) in {r['classroom']}"
         for r in records])

# Original College Chatbot Routes
@app.route("/")
def home():
    return "College Chatbot and Certificate System is running!"

@app.route("/chat", methods=["POST"])
def chatbot():
    try:
        data = request.json
        user_message = data.get("message", "").strip().lower()
        user_id = data.get("user_id", "default_user")
        
        # Certificate download flow
        if user_id in user_sessions:
            session = user_sessions[user_id]
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            try:
                if session.get("step") == "certificate_type":
                    if user_message in ["tc", "transfer certificate"]:
                        session["certificate_type"] = "transfer_certificate_url"
                    elif user_message in ["consolidated", "consolidate"]:
                        session["certificate_type"] = "consolidated_marksheet_url"
                    elif user_message in ["provisional"]:
                        session["certificate_type"] = "provisional_certificate_url"
                    else:
                        return jsonify({"answer": "Invalid certificate type. Please choose TC, Consolidated, or Provisional."})
                    session["step"] = "name"
                    return jsonify({"answer": "Please enter your full name."})
                
                elif session.get("step") == "name":
                    session["name"] = user_message
                    session["step"] = "roll_number"
                    return jsonify({"answer": "Please enter your roll number."})
                
                elif session.get("step") == "roll_number":
                    session["roll_number"] = user_message
                    session["step"] = "dob"
                    return jsonify({"answer": "Please enter your date of birth (YYYY-MM-DD)."})
                
                elif session.get("step") == "dob":
                    session["dob"] = user_message
                    session["step"] = "confirm"
                    return jsonify({
                        "answer": f"Just to confirm:\n\nName: {session['name']}\nRoll Number: {session['roll_number']}\nDOB: {session['dob']}\nCertificate: {session['certificate_type']}\n\nIs that correct? (yes/no)"
                    })
                
                elif session.get("step") == "confirm":
                    if user_message == "yes":
                        query = f"""
                            SELECT {session['certificate_type']} AS certificate_url 
                            FROM alumni_certificates 
                            WHERE roll_number = %s AND date_of_birth = %s AND LOWER(name) = %s
                        """
                        cursor.execute(query, (session["roll_number"], session["dob"], session["name"].lower()))
                        result = cursor.fetchone()
                        del user_sessions[user_id]
                        if result:
                            return jsonify({"answer": f"✅ Here is your certificate: <a href='{result['certificate_url'].strip()}' target='_blank'>Download Certificate</a>"})
                        else:
                            return jsonify({"answer": "❌ Alumni details not found. Please check your information and try again."})
                    elif user_message == "no":
                        user_sessions[user_id] = {"step": "retry"}
                        return jsonify({"answer": "Do you want to try downloading the certificate again? (yes/no)"})
                
                elif session.get("step") == "retry":
                    if user_message == "yes":
                        user_sessions[user_id] = {"step": "certificate_type"}
                        return jsonify({"answer": "Which certificate do you need? (TC, Consolidated, or Provisional)?"})
                    elif user_message == "no":
                        del user_sessions[user_id]
                        return jsonify({"answer": "Hello! How can I assist you today?"})
                    else:
                        return jsonify({"answer": "Please type 'yes' to restart or 'no' to exit."})
            finally:
                cursor.close()
                conn.close()
        
        # Original college chatbot functionality
        if user_id not in user_context:
            user_context[user_id] = {}

        last_question = user_context[user_id].get("last_question", None)
        requested_day = user_context[user_id].get("requested_day", None)

        # Certificate download trigger
        if any(word in user_message for word in ["certificate", "tc", "transfer certificate", "consolidated", "provisional"]):
            user_sessions[user_id] = {"step": "certificate_type"}
            return jsonify({"answer": "Which certificate do you need? (TC, Consolidated, or Provisional)?"})

        # Timetable Queries
        for day in days_of_week:
            if f"timetable for {day}" in user_message or f"{day} timetable" in user_message:
                user_context[user_id]["requested_day"] = day
                user_context[user_id]["last_question"] = "ask_student_or_staff"
                return jsonify({"response": "Are you a student or staff?"})

        if "timetable" in user_message and not any(day in user_message for day in days_of_week):
            user_context[user_id]["requested_day"] = None
            user_context[user_id]["last_question"] = "ask_student_or_staff"
            return jsonify({"response": "Are you a student or staff?"})

        if last_question == "ask_student_or_staff":
            if "student" in user_message:
                user_context[user_id]["role"] = "student"
                user_context[user_id]["last_question"] = "ask_course"
                return jsonify({"response": "Which course are you studying?"})
            elif "staff" in user_message:
                user_context[user_id]["role"] = "staff"
                user_context[user_id]["last_question"] = "ask_staff_name"
                return jsonify({"response": "Please tell your name."})

        elif last_question == "ask_course":
            course_name = user_message.upper()
            user_context[user_id]["course"] = course_name
            if requested_day:
                timetable = get_timetable_for_day(course_name, requested_day)
            else:
                timetable = get_timetable_for_course(course_name)
            user_context[user_id]["last_question"] = None
            return jsonify({"response": timetable})

        elif last_question == "ask_staff_name":
            faculty_name = user_message
            user_context[user_id]["faculty_name"] = faculty_name
            if requested_day:
                staff_timetable = get_timetable_for_staff_day(faculty_name, requested_day)
            else:
                staff_timetable = get_timetable_for_staff(faculty_name)
            user_context[user_id]["last_question"] = None
            return jsonify({"response": staff_timetable})

        # General queries for courses
        course_queries = ["what courses do you offer", "courses", "list courses"]
        if any(query in user_message for query in course_queries):
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT course_name FROM courses")
            courses = [row["course_name"] for row in cursor.fetchall()]
            cursor.close()
            conn.close()
            return jsonify({"response": "<br>".join(courses)})

        # General queries for faculty
        faculty_queries = ["who are the faculty members", "faculty", "list faculty"]
        if any(query in user_message for query in faculty_queries):
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT faculty_name FROM faculty")
            faculty = [row["faculty_name"] for row in cursor.fetchall()]
            cursor.close()
            conn.close()
            return jsonify({"response": "<br>".join(faculty)})

        # Specific course details
        matched_course = match_alias(user_message, course_aliases)
        if matched_course:
            course_details = get_course_details(matched_course)
            if course_details:
                syllabus_link = f'<a href="{course_details["syllabus_url"]}" target="_blank">📄 Syllabus PDF</a>'
                reply = (f"📚 <b>{course_details['course_name']}</b><br>"
                         f"ℹ️ {course_details['description']}<br>"
                         f"{syllabus_link}")
                return jsonify({"response": reply})

        # Specific faculty details
        matched_faculty = match_alias(user_message, faculty_aliases)
        if matched_faculty:
            faculty_details = get_faculty_details(matched_faculty)
            if faculty_details:
                pdf_link = f'<a href="{faculty_details["faculty_pdf"]}" target="_blank">📄 Faculty Profile PDF</a>'
                reply = (f"👨‍🏫 <b>{faculty_details['faculty_name']}</b><br>"
                         f"🏢 Department: {faculty_details['department']}<br>"
                         f"📧 Email: {faculty_details['email']}<br>"
                         f"📞 Phone: {faculty_details['phone']}<br>"
                         f"{pdf_link}")
                return jsonify({"response": reply})

        # Fallback to AI
        ollama_response = ollama.chat(model="llama3", messages=[{"role": "user", "content": user_message}])
        return jsonify({"response": ollama_response["message"]["content"]})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Original Certificate Download Routes
@app.route('/alumni_login', methods=['GET', 'POST'])
def alumni_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM alumni WHERE email = %s AND password = %s', (email, password))
        alumni = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if alumni:
            session['alumni_id'] = alumni['id']
            session['alumni_name'] = alumni['name']
            return redirect(url_for('alumni_dashboard'))
        else:
            return render_template('alumni_login.html', error='Invalid credentials')
    
    return render_template('alumni_login.html')

@app.route('/alumni_dashboard')
def alumni_dashboard():
    if 'alumni_id' not in session:
        return redirect(url_for('alumni_login'))
    
    alumni_id = session['alumni_id']
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM certificates WHERE alumni_id = %s', (alumni_id,))
    certificates = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('alumni_dashboard.html', 
                         name=session['alumni_name'],
                         certificates=certificates)

@app.route('/download_certificate/<int:certificate_id>')
def download_certificate(certificate_id):
    if 'alumni_id' not in session:
        return redirect(url_for('alumni_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM certificates WHERE id = %s AND alumni_id = %s', 
                  (certificate_id, session['alumni_id']))
    certificate = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if certificate:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], certificate['file_name'])
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
    
    return "Certificate not found or unauthorized access", 404

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('alumni_login'))

if __name__ == '__main__':
    app.run(debug=True)