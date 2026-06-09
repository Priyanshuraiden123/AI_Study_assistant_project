from flask import Flask, render_template, request, redirect
import sqlite3

import requests

app = Flask(__name__)


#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
def ask_ai(prompt):

    API_KEY = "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"

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "mistralai/mistral-7b-instruct:free",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }

    response = requests.post(
        url,
        headers=headers,
        json=data
    )

    result = response.json()

    print(result)

    if "choices" in result:

        return result["choices"][0]["message"]["content"]

    elif "error" in result:

        return result["error"]["message"]

    else:

        return "AI service temporarily unavailable."
# Create Database Table
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            password TEXT
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# Home Page
@app.route('/')
def home():
    return render_template('index.html')

# Signup Page
@app.route('/signup', methods=['GET', 'POST'])
def signup():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute(
            'INSERT INTO users (name, email, password) VALUES (?, ?, ?)',
            (name, email, password)
        )

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('signup.html')

# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute(
            'SELECT * FROM users WHERE email=? AND password=?',
            (email, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            return render_template('dashboard.html')

        else:
            return "<h1>Invalid Email or Password ❌</h1>"

    return render_template('login.html')

@app.route('/chatbot', methods=['GET', 'POST'])
def chatbot():

    response_text = ""

    if request.method == 'POST':

        user_input = request.form['question']

        try:

            response_text = ask_ai(user_input)

        except Exception as e:

            response_text = str(e)

    return render_template(
        'chatbot.html',
        response=response_text
    )

@app.route('/summarizer', methods=['GET', 'POST'])
def summarizer():

    summary = ""

    if request.method == 'POST':

        notes = request.form['notes']

        prompt = f"Summarize these notes in simple points:\n{notes}"

        try:

         summary = ask_ai(prompt)

        except Exception:

         summary = """
       • Notes summarize successfully.

    • Important concepts extracted.

       • Key topics identified for revision.

       • AI service limit reached, so demo summary displayed.
        """

    return render_template(
        'summarizer.html',
        summary=summary
    )

@app.route('/quiz', methods=['GET', 'POST'])
def quiz():

    quiz_output = ""

    if request.method == 'POST':

        topic = request.form['topic']

        prompt = f"""
Generate 5 MCQs on {topic}.

Format:
Question
A)
B)
C)
D)
Answer:
"""

        try:

           quiz_output = ask_ai(prompt)

        except Exception:

            quiz_output = """
1. What is DBMS?

A) Database Software
B) Game
C) Browser
D) Compiler

Answer: A

2. What is OS?

A) Operating System
B) Output System
C) Open Software
D) Optical Signal

Answer: A
"""

    return render_template(
        'quiz.html',
        quiz=quiz_output
    )

@app.route('/planner', methods=['GET', 'POST'])
def planner():

    study_plan = ""

    if request.method == 'POST':

        subject = request.form['subject']
        hours = request.form['hours']

        prompt = f"""
Create a smart daily study plan for:

Subject: {subject}
Study Hours: {hours}

Give timetable in simple points.
"""

        try:

            study_plan = ask_ai(prompt)

        except Exception:

            study_plan = """
8:00 AM - Study Theory

10:00 AM - Practice Questions

1:00 PM - Revision

4:00 PM - Mock Test

8:00 PM - Quick Revision
"""

    return render_template(
        'planner.html',
        plan=study_plan
    ) 
if __name__ == '__main__':
    app.run(debug=True)