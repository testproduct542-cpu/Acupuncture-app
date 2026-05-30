from flask import Flask, render_template, request, redirect, url_for, session
import json
import os

app = Flask(__name__)
app.secret_key = 'mysecretkey123'

# Load acupuncture data
def load_acupuncture_data():
    with open('acupuncture_data.json', 'r', encoding='utf-8') as f:
        return json.load(f)

DATA = load_acupuncture_data()

@app.route('/')
def index():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    return render_template('index.html', conditions=list(DATA.keys()))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        with open('users.json', 'r') as f:
            users = json.load(f)
        
        if username in users and users[username] == password:
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error="Wrong username or password")
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/api/treat', methods=['POST'])
def get_treatment():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    user_input = request.form.get('disease')
    result = DATA.get(user_input)
    
    if result:
        return render_template('result.html', disease=user_input, patterns=result)
    else:
        return render_template('index.html', error="Condition not found", conditions=list(DATA.keys()))

if __name__ == '__main__':
    app.run(debug=True)