from flask import Flask, request, jsonify
import os
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'defaultsecret')

# Koneksi PostgreSQL
DATABASE_URL = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

# Buat tabel jika belum ada
with conn.cursor() as cur:
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id SERIAL PRIMARY KEY,
            title TEXT NOT NULL,
            completed BOOLEAN DEFAULT FALSE
        );
    """)
    conn.commit()

@app.route('/')
def index():
    return jsonify({
        "app": "To-Do List",
        "status": "aktif",
        "version": "1.0.0"
    })

@app.route('/health')
def health():
    return jsonify({"status": "sehat"})

@app.route('/tasks', methods=['GET', 'POST'])
def tasks():
    with conn.cursor() as cur:
        if request.method == 'POST':
            data = request.get_json()
            title = data.get('title')
            cur.execute("INSERT INTO tasks (title) VALUES (%s) RETURNING *;", (title,))
            new_task = cur.fetchone()
            conn.commit()
            return jsonify(new_task), 201
        else:  # GET
            cur.execute("SELECT * FROM tasks;")
            tasks_list = cur.fetchall()
            return jsonify(tasks_list)

@app.route('/tasks/<int:task_id>', methods=['PUT', 'DELETE'])
def task_detail(task_id):
    with conn.cursor() as cur:
        if request.method == 'PUT':
            data = request.get_json()
            completed = data.get('completed', False)
            cur.execute("UPDATE tasks SET completed=%s WHERE id=%s RETURNING *;", (completed, task_id))
            updated_task = cur.fetchone()
            conn.commit()
            if updated_task:
                return jsonify(updated_task)
            else:
                return jsonify({"error": "Task not found"}), 404
        else:  # DELETE
            cur.execute("DELETE FROM tasks WHERE id=%s RETURNING *;", (task_id,))
            deleted_task = cur.fetchone()
            conn.commit()
            if deleted_task:
                return jsonify(deleted_task)
            else:
                return jsonify({"error": "Task not found"}), 404

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)