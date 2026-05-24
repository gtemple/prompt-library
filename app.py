import os
import sqlite3
from flask import Flask, request, jsonify, render_template, g

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prompts.db')

app = Flask(__name__, template_folder='templates')

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def clean_tags(tags_str):
    if not tags_str:
        return ""
    # split, strip, and filter out empty items
    tags_list = [t.strip() for t in tags_str.split(',') if t.strip()]
    return ", ".join(tags_list)

def init_db():
    # Ensure database file path is writeable and directory exists
    db_dir = os.path.dirname(DATABASE)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir)
        
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        # Create prompts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prompts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                tags TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        db.commit()
        
        # Check if we should insert seed data
        cursor.execute('SELECT COUNT(*) as count FROM prompts')
        count = cursor.fetchone()['count']
        if count == 0:
            seed_prompts = [
                (
                    "Python Scripting Boilerplate",
                    "Write a clean, modular Python script that incorporates:\n1. argparse for command line arguments\n2. logging for debug/info levels\n3. rich exception handling\n4. main function pattern with standard entrypoint",
                    "python, scripting, boilerplate"
                ),
                (
                    "SQL Query Optimizer",
                    "Analyze the following SQL query for performance bottlenecks. Suggest improvements including indexing strategies, query rewrites (e.g., using CTEs, avoiding subqueries in WHERE clauses), and database engine statistics optimizations.\n\nQuery to analyze:\n[INSERT QUERY HERE]",
                    "sql, database, performance"
                ),
                (
                    "Center a Div CSS Flexbox & Grid",
                    "How do I center a div horizontally and vertically using both Flexbox and CSS Grid? Provide minimal, clean code snippets for both techniques, including parent container styles and item styles.",
                    "css, HTML, frontend, center-div"
                ),
                (
                    "Refactor for Clean Code",
                    "Review the following code and refactor it for readability, maintainability, and efficiency. Follow SOLID principles and language-specific style guides (e.g., PEP 8 for Python). Explain the reason for each change in bullet points.\n\nCode to review:\n[INSERT CODE HERE]",
                    "refactoring, clean-code, code-review"
                )
            ]
            cursor.executemany(
                'INSERT INTO prompts (title, body, tags) VALUES (?, ?, ?)',
                seed_prompts
            )
            db.commit()
            print("Seed data inserted successfully.")

# Initialize the DB schema & seed data
init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/prompts', methods=['GET'])
def get_prompts():
    db = get_db()
    cursor = db.cursor()
    
    tag = request.args.get('tag', '').strip()
    q = request.args.get('q', '').strip()
    
    if tag:
        # Search by tag
        cursor.execute('''
            SELECT id, title, body, tags, created_at 
            FROM prompts 
            WHERE tags LIKE ? 
            ORDER BY id DESC
        ''', (f'%{tag}%',))
    elif q:
        # Search title, body, or tags
        cursor.execute('''
            SELECT id, title, body, tags, created_at 
            FROM prompts 
            WHERE title LIKE ? OR body LIKE ? OR tags LIKE ? 
            ORDER BY id DESC
        ''', (f'%{q}%', f'%{q}%', f'%{q}%'))
    else:
        # Fetch all
        cursor.execute('SELECT id, title, body, tags, created_at FROM prompts ORDER BY id DESC')
        
    rows = cursor.fetchall()
    prompts = []
    for r in rows:
        tags_raw = r['tags']
        tags_list = [t.strip() for t in tags_raw.split(',') if t.strip()] if tags_raw else []
        prompts.append({
            'id': r['id'],
            'title': r['title'],
            'body': r['body'],
            'tags': tags_list,
            'created_at': r['created_at']
        })
    return jsonify(prompts)

@app.route('/api/prompts/<int:prompt_id>', methods=['GET'])
def get_prompt(prompt_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT id, title, body, tags, created_at FROM prompts WHERE id = ?', (prompt_id,))
    row = cursor.fetchone()
    if not row:
        return jsonify({'error': 'Prompt not found'}), 404
        
    tags_raw = row['tags']
    tags_list = [t.strip() for t in tags_raw.split(',') if t.strip()] if tags_raw else []
    
    return jsonify({
        'id': row['id'],
        'title': row['title'],
        'body': row['body'],
        'tags': tags_list,
        'created_at': row['created_at']
    })

@app.route('/api/prompts', methods=['POST'])
def create_prompt():
    data = request.get_json() or {}
    title = data.get('title', '').strip()
    body = data.get('body', '').strip()
    tags_raw = data.get('tags', '').strip()
    
    if not title:
        return jsonify({'error': 'Title is required'}), 400
    if not body:
        return jsonify({'error': 'Prompt body is required'}), 400
        
    cleaned = clean_tags(tags_raw)
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        'INSERT INTO prompts (title, body, tags) VALUES (?, ?, ?)',
        (title, body, cleaned)
    )
    db.commit()
    new_id = cursor.lastrowid
    
    tags_list = [t.strip() for t in cleaned.split(',') if t.strip()] if cleaned else []
    
    return jsonify({
        'id': new_id,
        'title': title,
        'body': body,
        'tags': tags_list,
        'message': 'Prompt created successfully'
    }), 201

@app.route('/api/prompts/<int:prompt_id>', methods=['PUT'])
def update_prompt(prompt_id):
    db = get_db()
    cursor = db.cursor()
    
    # Check existence
    cursor.execute('SELECT id FROM prompts WHERE id = ?', (prompt_id,))
    if not cursor.fetchone():
        return jsonify({'error': 'Prompt not found'}), 404
        
    data = request.get_json() or {}
    title = data.get('title', '').strip()
    body = data.get('body', '').strip()
    tags_raw = data.get('tags', '').strip()
    
    if not title:
        return jsonify({'error': 'Title is required'}), 400
    if not body:
        return jsonify({'error': 'Prompt body is required'}), 400
        
    cleaned = clean_tags(tags_raw)
    
    cursor.execute(
        'UPDATE prompts SET title = ?, body = ?, tags = ? WHERE id = ?',
        (title, body, cleaned, prompt_id)
    )
    db.commit()
    
    tags_list = [t.strip() for t in cleaned.split(',') if t.strip()] if cleaned else []
    
    return jsonify({
        'id': prompt_id,
        'title': title,
        'body': body,
        'tags': tags_list,
        'message': 'Prompt updated successfully'
    }), 200

@app.route('/api/prompts/<int:prompt_id>', methods=['DELETE'])
def delete_prompt(prompt_id):
    db = get_db()
    cursor = db.cursor()
    
    # Check existence
    cursor.execute('SELECT id FROM prompts WHERE id = ?', (prompt_id,))
    if not cursor.fetchone():
        return jsonify({'error': 'Prompt not found'}), 404
        
    cursor.execute('DELETE FROM prompts WHERE id = ?', (prompt_id,))
    db.commit()
    
    return jsonify({
        'id': prompt_id,
        'message': 'Prompt deleted successfully'
    }), 200

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5001, debug=True)
