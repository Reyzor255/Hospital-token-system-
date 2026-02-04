from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
import mysql.connector
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Vroomvroom1!',
    'database': 'hospital_queue'
}

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

@app.route('/')
def index():
    return render_template('index.html')

# CRUD Operations for Tokens
@app.route('/tokens')
def tokens():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT t.*, d.dept_name, c.counter_number 
        FROM tokens t 
        JOIN departments d ON t.dept_id = d.dept_id 
        LEFT JOIN counters c ON t.counter_id = c.counter_id 
        ORDER BY t.issued_at DESC
    """)
    tokens = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('tokens.html', tokens=tokens)

@app.route('/tokens/create', methods=['GET', 'POST'])
def create_token():
    if request.method == 'POST':
        conn = get_db_connection()
        cursor = conn.cursor()
        
        patient_name = request.form['patient_name']
        dept_id = request.form['dept_id']
        priority = request.form['priority']
        
        # Generate token number
        cursor.execute("SELECT dept_code FROM departments WHERE dept_id = %s", (dept_id,))
        dept_code = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM tokens WHERE dept_id = %s AND DATE(issued_at) = CURDATE()", (dept_id,))
        count = cursor.fetchone()[0] + 1
        token_number = f"{dept_code}{str(count).zfill(3)}"
        
        cursor.execute(
            "INSERT INTO tokens (token_number, patient_name, dept_id, priority) VALUES (%s, %s, %s, %s)",
            (token_number, patient_name, dept_id, priority)
        )
        conn.commit()
        cursor.close()
        conn.close()
        flash('Token created successfully!')
        return redirect(url_for('tokens'))
    
    # GET request - show form
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM departments")
    departments = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('create_token.html', departments=departments)

@app.route('/tokens/<int:token_id>/update', methods=['GET', 'POST'])
def update_token(token_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    if request.method == 'POST':
        status = request.form['status']
        counter_id = request.form.get('counter_id') or None
        
        update_data = {'status': status, 'counter_id': counter_id}
        
        if status == 'In Progress':
            update_data['called_at'] = datetime.now()
        elif status == 'Completed':
            update_data['completed_at'] = datetime.now()
        
        set_clause = ', '.join([f"{k} = %s" for k in update_data.keys()])
        values = list(update_data.values()) + [token_id]
        
        cursor.execute(f"UPDATE tokens SET {set_clause} WHERE token_id = %s", values)
        conn.commit()
        flash('Token updated successfully!')
        return redirect(url_for('tokens'))
    
    # GET request
    cursor.execute("SELECT * FROM tokens WHERE token_id = %s", (token_id,))
    token = cursor.fetchone()
    cursor.execute("SELECT * FROM counters WHERE dept_id = %s", (token['dept_id'],))
    counters = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('update_token.html', token=token, counters=counters)

@app.route('/tokens/<int:token_id>/delete', methods=['POST'])
def delete_token(token_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tokens WHERE token_id = %s", (token_id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash('Token deleted successfully!')
    return redirect(url_for('tokens'))

# Live Dashboard
@app.route('/dashboard')
def dashboard():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get live dashboard data using JOIN
    cursor.execute("""
        SELECT 
            d.dept_name,
            COUNT(t.token_id) as total_tokens,
            COUNT(CASE WHEN t.status = 'Waiting' THEN 1 END) as waiting,
            COUNT(CASE WHEN t.status = 'In Progress' THEN 1 END) as in_progress,
            COUNT(CASE WHEN t.status = 'Completed' THEN 1 END) as completed,
            COUNT(CASE WHEN c.status = 'Available' THEN 1 END) as available_counters,
            COUNT(CASE WHEN c.status = 'Busy' THEN 1 END) as busy_counters
        FROM departments d
        LEFT JOIN tokens t ON d.dept_id = t.dept_id AND DATE(t.issued_at) = CURDATE()
        LEFT JOIN counters c ON d.dept_id = c.dept_id
        GROUP BY d.dept_id, d.dept_name
        ORDER BY total_tokens DESC
    """)
    dashboard_data = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('dashboard.html', data=dashboard_data)

# Reports Page
@app.route('/reports')
def reports():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Daily summary using the view
    cursor.execute("SELECT * FROM DailySummary")
    daily_summary = cursor.fetchall()
    
    # Average wait times by department
    cursor.execute("""
        SELECT 
            d.dept_name,
            COUNT(t.token_id) as total_completed,
            AVG(TIMESTAMPDIFF(MINUTE, t.issued_at, t.called_at)) as avg_wait_time,
            AVG(TIMESTAMPDIFF(MINUTE, t.called_at, t.completed_at)) as avg_service_time
        FROM departments d
        JOIN tokens t ON d.dept_id = t.dept_id
        WHERE t.status = 'Completed' AND DATE(t.issued_at) = CURDATE()
        GROUP BY d.dept_id, d.dept_name
        HAVING total_completed > 0
        ORDER BY avg_wait_time DESC
    """)
    wait_times = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('reports.html', daily_summary=daily_summary, wait_times=wait_times)

# API endpoint for real-time updates
@app.route('/api/dashboard')
def api_dashboard():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT 
            COUNT(CASE WHEN status = 'Waiting' THEN 1 END) as waiting,
            COUNT(CASE WHEN status = 'In Progress' THEN 1 END) as in_progress,
            COUNT(CASE WHEN status = 'Completed' THEN 1 END) as completed
        FROM tokens 
        WHERE DATE(issued_at) = CURDATE()
    """)
    stats = cursor.fetchone()
    cursor.close()
    conn.close()
    return jsonify(stats)

if __name__ == '__main__':
    app.run(debug=True)