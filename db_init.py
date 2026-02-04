import mysql.connector

def init_database():
    # Connect to MySQL server (without database)
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='Vroomvroom1!'
    )
    cursor = conn.cursor()
    
    # Create database
    cursor.execute("CREATE DATABASE IF NOT EXISTS hospital_queue")
    cursor.execute("USE hospital_queue")
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS departments (
            dept_id INT AUTO_INCREMENT PRIMARY KEY,
            dept_name VARCHAR(100) NOT NULL,
            dept_code VARCHAR(10) NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS counters (
            counter_id INT AUTO_INCREMENT PRIMARY KEY,
            counter_number INT NOT NULL,
            dept_id INT,
            status VARCHAR(20) DEFAULT 'Available',
            FOREIGN KEY (dept_id) REFERENCES departments(dept_id) ON DELETE CASCADE
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tokens (
            token_id INT AUTO_INCREMENT PRIMARY KEY,
            token_number VARCHAR(20) NOT NULL,
            patient_name VARCHAR(100) NOT NULL,
            dept_id INT,
            counter_id INT,
            priority VARCHAR(20) DEFAULT 'Normal',
            status VARCHAR(20) DEFAULT 'Waiting',
            issued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            called_at TIMESTAMP NULL,
            completed_at TIMESTAMP NULL,
            FOREIGN KEY (dept_id) REFERENCES departments(dept_id) ON DELETE CASCADE,
            FOREIGN KEY (counter_id) REFERENCES counters(counter_id) ON DELETE SET NULL
        )
    ''')
    
    # Insert sample data
    cursor.execute("INSERT IGNORE INTO departments (dept_name, dept_code) VALUES ('Emergency', 'EM')")
    cursor.execute("INSERT IGNORE INTO departments (dept_name, dept_code) VALUES ('Cardiology', 'CA')")
    cursor.execute("INSERT IGNORE INTO departments (dept_name, dept_code) VALUES ('Orthopedics', 'OR')")
    
    cursor.execute("INSERT IGNORE INTO counters (counter_number, dept_id) VALUES (1, 1)")
    cursor.execute("INSERT IGNORE INTO counters (counter_number, dept_id) VALUES (2, 1)")
    cursor.execute("INSERT IGNORE INTO counters (counter_number, dept_id) VALUES (1, 2)")
    
    # Create view
    cursor.execute('''
        CREATE OR REPLACE VIEW DailySummary AS
        SELECT 
            d.dept_name,
            COUNT(t.token_id) as total_tokens,
            COUNT(CASE WHEN t.status = 'Completed' THEN 1 END) as completed_tokens
        FROM departments d
        LEFT JOIN tokens t ON d.dept_id = t.dept_id AND DATE(t.issued_at) = CURDATE()
        GROUP BY d.dept_id, d.dept_name
    ''')
    
    conn.commit()
    conn.close()
    print("MySQL database initialized successfully!")

if __name__ == '__main__':
    init_database()