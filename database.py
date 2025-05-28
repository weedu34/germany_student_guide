import sqlite3
from datetime import datetime

# Create database connection
def create_database():
    conn = sqlite3.connect('germany_student_guide.db')
    cursor = conn.cursor()
    
    # Table 1: Planning to Arrive
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS planning_to_arrive (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        city_name TEXT NOT NULL,
        visa TEXT,
        health_insurance TEXT,
        accommodation TEXT,
        financial_proof TEXT,
        airplane_ticket TEXT,
        ticket_to_city TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Table 2: Already Arrived
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS arrived (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        city_name TEXT NOT NULL,
        register_residence TEXT,
        open_bank_account TEXT,
        public_transportation TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Table 3: User Data
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS user_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        city TEXT NOT NULL,
        arrival_status TEXT NOT NULL,
        email TEXT,
        contact_number TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    conn.commit()
    conn.close()
    print("Database and tables created successfully!")

# Functions to add data
def add_planning_city(city_name, visa="", health_insurance="", accommodation="", 
                     financial_proof="", airplane_ticket="", ticket_to_city=""):
    conn = sqlite3.connect('germany_student_guide.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    INSERT INTO planning_to_arrive 
    (city_name, visa, health_insurance, accommodation, financial_proof, airplane_ticket, ticket_to_city)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (city_name, visa, health_insurance, accommodation, financial_proof, airplane_ticket, ticket_to_city))
    
    conn.commit()
    conn.close()
    print(f"Added planning data for {city_name}")

def add_arrived_city(city_name, register_residence="", open_bank_account="", public_transportation=""):
    conn = sqlite3.connect('germany_student_guide.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    INSERT INTO arrived 
    (city_name, register_residence, open_bank_account, public_transportation)
    VALUES (?, ?, ?, ?)
    ''', (city_name, register_residence, open_bank_account, public_transportation))
    
    conn.commit()
    conn.close()
    print(f"Added arrival data for {city_name}")

def add_user(first_name, last_name, city, arrival_status, email="", contact_number=""):
    conn = sqlite3.connect('germany_student_guide.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    INSERT INTO user_data 
    (first_name, last_name, city, arrival_status, email, contact_number)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', (first_name, last_name, city, arrival_status, email, contact_number))
    
    conn.commit()
    conn.close()
    print(f"Added user: {first_name} {last_name}")

# Functions to retrieve data
def get_planning_data(city_name):
    conn = sqlite3.connect('germany_student_guide.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM planning_to_arrive WHERE city_name = ?', (city_name,))
    result = cursor.fetchone()
    conn.close()
    return result

def get_arrived_data(city_name):
    conn = sqlite3.connect('germany_student_guide.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM arrived WHERE city_name = ?', (city_name,))
    result = cursor.fetchone()
    conn.close()
    return result

def get_all_cities():
    conn = sqlite3.connect('germany_student_guide.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT DISTINCT city_name FROM planning_to_arrive')
    cities = [row[0] for row in cursor.fetchall()]
    conn.close()
    return cities

def get_all_users():
    conn = sqlite3.connect('germany_student_guide.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM user_data')
    users = cursor.fetchall()
    conn.close()
    return users

# Function to display all data
def display_all_data():
    conn = sqlite3.connect('germany_student_guide.db')
    cursor = conn.cursor()
    
    print("=== PLANNING TO ARRIVE DATA ===")
    cursor.execute('SELECT * FROM planning_to_arrive')
    for row in cursor.fetchall():
        print(row)
    
    print("\n=== ARRIVED DATA ===")
    cursor.execute('SELECT * FROM arrived')
    for row in cursor.fetchall():
        print(row)
    
    print("\n=== USER DATA ===")
    cursor.execute('SELECT * FROM user_data')
    for row in cursor.fetchall():
        print(row)
    
    conn.close()

# Run this to create the database
if __name__ == "__main__":
    create_database()
    
    # Example usage (uncomment to test):
    # add_planning_city("Berlin", "Visa info", "Insurance info", "Housing info", "Financial info", "Flight info", "Transport info")
    # add_arrived_city("Berlin", "Registration info", "Bank info", "Transport info")
    # add_user("John", "Doe", "Berlin", "planning", "john@email.com", "+49123456789")
    # display_all_data()