from flask import Flask, render_template, request, redirect, session
import json
import os

app = Flask(__name__)
app.secret_key = 'acupuncture-secret-key-123'

# Load acupuncture data with error handling
DATA = {}

def init_data():
    global DATA
    try:
        json_path = os.path.join(os.path.dirname(__file__), 'acupuncture_data.json')
        print(f"Loading from: {json_path}")
        with open(json_path, 'r', encoding='utf-8') as f:
            DATA = json.load(f)
        print(f"Loaded! Systems: {list(DATA.keys())}")
    except FileNotFoundError:
        print("ERROR: acupuncture_data.json not found!")
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON - {e}")
    except Exception as e:
        print(f"ERROR: {e}")

init_data()

def get_all_diseases():
    diseases = set()
    for system in DATA.values():
        if isinstance(system, dict):
            for disease in system.keys():
                diseases.add(disease)
    return sorted(diseases)

def get_treatment(disease):
    for system, diseases in DATA.items():
        if isinstance(diseases, dict) and disease in diseases:
            return disease, system, diseases[disease]
    return None, None, None

@app.route('/')
def index():
    if 'logged_in' not in session:
        return redirect('/login')
    
    diseases = get_all_diseases()
    print(f"Index: {len(diseases)} diseases")
    return render_template('index.html', diseases=diseases)

@app.route('/search', methods=['POST'])
def search():
    if 'logged_in' not in session:
        return redirect('/login')
    
    disease = request.form.get('disease')
    if not disease:
        return redirect('/')
    
    disease_name, system, treatments = get_treatment(disease)
    print(f"Search: {disease} -> {system}")
    
    if treatments:
        return render_template('result.html', 
                           disease=disease_name, 
                           system=system, 
                           treatments=treatments)
    else:
        return render_template('index.html', 
                          diseases=get_all_diseases(), 
                          error="No treatment found")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == 'admin' and password == '1234':
            session['logged_in'] = True
            return redirect('/')
        else:
            return render_template('login.html', error="Invalid credentials")
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.errorhandler(404)
def not_found(e):
    return "Page not found", 404

@app.errorhandler(500)
def server_error(e):
    return "Server error", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)