# Hospital Queue Token Management System

A comprehensive Flask-based web application for managing patient queues in a multi-department hospital environment.

## Features

- **Database Architecture**: 4 related tables with proper constraints
- **Business Logic**: Automated triggers and views
- **CRUD Operations**: Complete token management
- **Live Dashboard**: Real-time queue monitoring
- **Reports**: Daily summaries and analytics

## Setup Instructions

### 1. Database Setup
```bash
# Install MySQL and create database
mysql -u root -p
CREATE DATABASE hospital_queue;
```

### 2. Python Environment
```bash
# Install dependencies
pip install -r requirements.txt
```

### 3. Initialize Database
```bash
# Run database initialization script
python db_init.py
```

### 4. Run Application
```bash
# Start Flask application
python app.py
```

## Database Schema

### Tables
- **departments**: Hospital departments (Emergency, Cardiology, etc.)
- **counters**: Service counters per department
- **staff**: Hospital staff assigned to counters
- **tokens**: Patient queue tokens
- **token_audit**: Completed token logs

### Key Features
- Foreign key constraints with CASCADE delete
- Automated triggers for status updates
- Daily summary view for reporting
- Realistic sample data (100+ records)

## Application Routes

- `/` - Home page
- `/tokens` - Token management (CRUD)
- `/dashboard` - Live department status
- `/reports` - Daily analytics and summaries

## Technical Implementation

### Triggers
1. **update_counter_status**: Auto-updates counter status when tokens are assigned
2. **log_completed_tokens**: Logs completed tokens to audit table

### Views
- **DailySummary**: Aggregated daily statistics per department

### Complex Queries
- JOIN operations across multiple tables
- Aggregate functions (COUNT, AVG)
- Real-time dashboard updates