import sqlite3
from datetime import datetime
import os

# Database file path
db_path = "germany_student_guide.db"

def create_tables():
    """Create all necessary tables"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create user_data table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name VARCHAR(100) NOT NULL,
            last_name VARCHAR(100) NOT NULL,
            city VARCHAR(100) NOT NULL,
            arrival_status VARCHAR(50) NOT NULL,
            email VARCHAR(120) NOT NULL,
            contact_number VARCHAR(20) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create planning_to_arrive table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS planning_to_arrive (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city_name VARCHAR(100) NOT NULL,
            visa VARCHAR(500) NOT NULL,
            health_insurance VARCHAR(500) NOT NULL,
            accommodation VARCHAR(500) NOT NULL,
            financial_proof VARCHAR(500) NOT NULL,
            airplane_ticket VARCHAR(500) NOT NULL,
            ticket_to_city VARCHAR(500) NOT NULL
        )
    ''')
    
    # Create arrived table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS arrived (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city_name VARCHAR(100) NOT NULL,
            register_residence VARCHAR(500) NOT NULL,
            open_bank_account VARCHAR(500) NOT NULL,
            public_transportation VARCHAR(500) NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Tables created successfully!")

def add_test_users():
    """Add test user data"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    test_users = [
        ('John', 'Doe', 'Berlin', 'planning', 'john.doe@email.com', '+49123456789'),
        ('Jane', 'Smith', 'Munich', 'arrived', 'jane.smith@email.com', '+49987654321'),
        ('Ahmed', 'Ali', 'Hamburg', 'planning', 'ahmed.ali@email.com', '+49555666777'),
        ('Maria', 'Garcia', 'Frankfurt', 'arrived', 'maria.garcia@email.com', '+49111222333'),
        ('Raj', 'Patel', 'Cologne', 'planning', 'raj.patel@email.com', '+49444555666')
    ]
    
    cursor.executemany('''
        INSERT INTO user_data (first_name, last_name, city, arrival_status, email, contact_number)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', test_users)
    
    conn.commit()
    conn.close()
    print(f"✅ Added {len(test_users)} test users!")

def add_planning_resources():
    """Add planning to arrive resources"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    planning_data = [
        ('Berlin', 
         'https://berlin.diplo.de/visa-info',
         'https://www.tk.de/en/international-visitors',
         'https://www.wg-gesucht.de/',
         'https://www.germany.travel/en/planning/entry-requirements.html',
         'https://www.lufthansa.com/',
         'https://www.bvg.de/en'),
        
        ('Munich',
         'https://munich.diplo.de/visa-info',
         'https://www.aok.de/en/',
         'https://www.immobilienscout24.de/',
         'https://www.germany.travel/en/planning/entry-requirements.html',
         'https://www.lufthansa.com/',
         'https://www.mvg.de/en'),
        
        ('Hamburg',
         'https://hamburg.diplo.de/visa-info',
         'https://www.dak.de/en/',
         'https://www.immowelt.de/',
         'https://www.germany.travel/en/planning/entry-requirements.html',
         'https://www.lufthansa.com/',
         'https://www.hvv.de/en'),
        
        ('Frankfurt',
         'https://frankfurt.diplo.de/visa-info',
         'https://www.barmer.de/en/',
         'https://www.ebay-kleinanzeigen.de/',
         'https://www.germany.travel/en/planning/entry-requirements.html',
         'https://www.lufthansa.com/',
         'https://www.rmv.de/en'),
        
        ('Cologne',
         'https://cologne.diplo.de/visa-info',
         'https://www.techniker-krankenkasse.de/en/',
         'https://www.studenten-wg.de/',
         'https://www.germany.travel/en/planning/entry-requirements.html',
         'https://www.lufthansa.com/',
         'https://www.kvb.koeln/en/')
    ]
    
    cursor.executemany('''
        INSERT INTO planning_to_arrive (city_name, visa, health_insurance, accommodation, financial_proof, airplane_ticket, ticket_to_city)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', planning_data)
    
    conn.commit()
    conn.close()
    print(f"✅ Added planning resources for {len(planning_data)} cities!")

def add_arrived_resources():
    """Add already arrived resources"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    arrived_data = [
        ('Berlin',
         'https://service.berlin.de/dienstleistung/120686/',
         'https://www.deutsche-bank.de/pk/konto-und-karte/konten-im-ueberblick/das-junge-konto.html',
         'https://www.bvg.de/en/subscriptions-and-tickets'),
        
        ('Munich',
         'https://www.muenchen.de/rathaus/Stadtverwaltung/Kreisverwaltungsreferat/Buergerbuero/',
         'https://www.sparkasse-muenchen.de/',
         'https://www.mvg.de/en/tickets-and-fares'),
        
        ('Hamburg',
         'https://www.hamburg.de/behoerdenfinder/',
         'https://www.haspa.de/en/',
         'https://www.hvv.de/en/tickets'),
        
        ('Frankfurt',
         'https://www.frankfurt.de/english',
         'https://www.commerzbank.de/en/',
         'https://www.rmv.de/en/tickets'),
        
        ('Cologne',
         'https://www.stadt-koeln.de/english/',
         'https://www.sparkasse-koelnbonn.de/',
         'https://www.kvb.koeln/en/tickets/')
    ]
    
    cursor.executemany('''
        INSERT INTO arrived (city_name, register_residence, open_bank_account, public_transportation)
        VALUES (?, ?, ?, ?)
    ''', arrived_data)
    
    conn.commit()
    conn.close()
    print(f"✅ Added arrived resources for {len(arrived_data)} cities!")

def view_all_data():
    """Display all data in the database"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n" + "="*80)
    print("📊 DATABASE CONTENTS")
    print("="*80)
    
    # Show users
    print("\n👥 USERS:")
    cursor.execute("SELECT * FROM user_data")
    users = cursor.fetchall()
    if users:
        print("ID | Name | City | Status | Email | Contact")
        print("-" * 60)
        for user in users:
            print(f"{user[0]} | {user[1]} {user[2]} | {user[3]} | {user[4]} | {user[5]} | {user[6]}")
    else:
        print("No users found")
    
    # Show planning resources
    print(f"\n📋 PLANNING RESOURCES:")
    cursor.execute("SELECT * FROM planning_to_arrive")
    planning = cursor.fetchall()
    if planning:
        for plan in planning:
            print(f"City: {plan[1]}")
            print(f"  Visa: {plan[2]}")
            print(f"  Insurance: {plan[3]}")
            print(f"  Accommodation: {plan[4]}")
            print("-" * 40)
    else:
        print("No planning resources found")
    
    # Show arrived resources
    print(f"\n✅ ARRIVED RESOURCES:")
    cursor.execute("SELECT * FROM arrived")
    arrived = cursor.fetchall()
    if arrived:
        for arr in arrived:
            print(f"City: {arr[1]}")
            print(f"  Register: {arr[2]}")
            print(f"  Bank: {arr[3]}")
            print(f"  Transport: {arr[4]}")
            print("-" * 40)
    else:
        print("No arrived resources found")
    
    conn.close()

def get_database_stats():
    """Get database statistics"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM user_data")
    user_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM planning_to_arrive")
    planning_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM arrived")
    arrived_count = cursor.fetchone()[0]
    
    conn.close()
    
    print(f"\n📈 DATABASE STATISTICS:")
    print(f"Users: {user_count}")
    print(f"Planning Resources: {planning_count}")
    print(f"Arrived Resources: {arrived_count}")
    print(f"Database Location: {os.path.abspath(db_path)}")

def main():
    """Main function to populate database"""
    print("🚀 Populating Germany Student Guide Database...")
    print(f"📁 Database location: {os.path.abspath(db_path)}")
    
    # Create tables
    create_tables()
    
 
    
    # Show statistics
    get_database_stats()
    
    # Show all data
    view_all_data()
    
    print(f"\n🎉 Database population complete!")
    print(f"💾 Database file: {os.path.abspath(db_path)}")

if __name__ == "__main__":
    main()