from flask import Flask, render_template, request, jsonify, session, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
# ✅ Use absolute path
basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'germany_student_guide.db')
print(db_path)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class UserData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    arrival_status = db.Column(db.String(50), nullable=False)  # 'planning' or 'arrived'
    email = db.Column(db.String(120), nullable=False)
    contact_number = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class PlanningToArrive(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    city_name = db.Column(db.String(100), nullable=False)
    visa = db.Column(db.String(500), nullable=False)
    health_insurance = db.Column(db.String(500), nullable=False)
    accommodation = db.Column(db.String(500), nullable=False)
    financial_proof = db.Column(db.String(500), nullable=False)
    airplane_ticket = db.Column(db.String(500), nullable=False)
    ticket_to_city = db.Column(db.String(500), nullable=False)

class Arrived(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    city_name = db.Column(db.String(100), nullable=False)
    register_residence = db.Column(db.String(500), nullable=False)
    open_bank_account = db.Column(db.String(500), nullable=False)
    public_transportation = db.Column(db.String(500), nullable=False)

# Chat flow states
CHAT_STATES = {
    'START': 'start',
    'FIRST_NAME': 'first_name',
    'LAST_NAME': 'last_name',
    'CITY': 'city',
    'ARRIVAL_STATUS': 'arrival_status',
    'EMAIL': 'email',
    'CONTACT': 'contact',
    'COMPLETE': 'complete'
}

@app.route('/')
def index():
    session['chat_state'] = CHAT_STATES['START']
    session['user_data'] = {}
    return render_template('chat.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_input = request.json.get('message', '').strip()
    chat_state = session.get('chat_state', CHAT_STATES['START'])
    user_data = session.get('user_data', {})
    
    response = {}
    
    if chat_state == CHAT_STATES['START']:
        response = {
            'message': "Hello! Welcome to our assistance chatbot. I'll help you with your journey. Let's start with some basic information. What's your first name?",
            'type': 'text'
        }
        session['chat_state'] = CHAT_STATES['FIRST_NAME']
    
    elif chat_state == CHAT_STATES['FIRST_NAME']:
        if user_input:
            user_data['first_name'] = user_input
            session['user_data'] = user_data
            response = {
                'message': f"Nice to meet you, {user_input}! What's your last name?",
                'type': 'text'
            }
            session['chat_state'] = CHAT_STATES['LAST_NAME']
        else:
            response = {
                'message': "Please enter your first name.",
                'type': 'text'
            }
    
    elif chat_state == CHAT_STATES['LAST_NAME']:
        if user_input:
            user_data['last_name'] = user_input
            session['user_data'] = user_data
            response = {
                'message': f"Thank you, {user_data['first_name']} {user_input}! Which city are you planning to visit or have arrived in?",
                'type': 'text'
            }
            session['chat_state'] = CHAT_STATES['CITY']
        else:
            response = {
                'message': "Please enter your last name.",
                'type': 'text'
            }
    
    elif chat_state == CHAT_STATES['CITY']:
        if user_input:
            user_data['city'] = user_input
            session['user_data'] = user_data
            response = {
                'message': f"Great! You mentioned {user_input}. What's your current status?",
                'type': 'buttons',
                'buttons': [
                    {'text': 'Planning to Arrive', 'value': 'planning'},
                    {'text': 'Already Arrived', 'value': 'arrived'}
                ]
            }
            session['chat_state'] = CHAT_STATES['ARRIVAL_STATUS']
        else:
            response = {
                'message': "Please enter the city name.",
                'type': 'text'
            }
    
    elif chat_state == CHAT_STATES['ARRIVAL_STATUS']:
        if user_input in ['planning', 'arrived']:
            user_data['arrival_status'] = user_input
            session['user_data'] = user_data
            status_text = "planning to arrive" if user_input == 'planning' else "already arrived"
            response = {
                'message': f"Got it! You are {status_text} in {user_data['city']}. What's your email address?",
                'type': 'text'
            }
            session['chat_state'] = CHAT_STATES['EMAIL']
        else:
            response = {
                'message': "Please select your arrival status using the buttons above.",
                'type': 'text'
            }
    
    elif chat_state == CHAT_STATES['EMAIL']:
        if user_input and '@' in user_input:
            user_data['email'] = user_input
            session['user_data'] = user_data
            response = {
                'message': "Perfect! Finally, what's your contact number?",
                'type': 'text'
            }
            session['chat_state'] = CHAT_STATES['CONTACT']
        else:
            response = {
                'message': "Please enter a valid email address.",
                'type': 'text'
            }
    
    elif chat_state == CHAT_STATES['CONTACT']:
        if user_input:
            user_data['contact_number'] = user_input
            session['user_data'] = user_data
            
            # Save to database
            try:
                print(f"Attempting to save user data: {user_data}")  # Debug log
                
                # Check if email already exists
                existing_user = UserData.query.filter_by(email=user_data['email']).first()
                if existing_user:
                    print(f"Email {user_data['email']} already exists in database")  # Debug log
                    response = {
                        'message': f"This email ({user_data['email']}) is already registered. Please provide a different email address.",
                        'type': 'text'
                    }
                    session['chat_state'] = CHAT_STATES['EMAIL']  # Go back to email step
                else:
                    print("Creating new user...")  # Debug log
                    new_user = UserData(
                        first_name=user_data['first_name'],
                        last_name=user_data['last_name'],
                        city=user_data['city'],
                        arrival_status=user_data['arrival_status'],
                        email=user_data['email'],
                        contact_number=user_data['contact_number']
                    )
                    print(f"New user object created: {new_user}")  # Debug log
                    
                    db.session.add(new_user)
                    print("User added to session")  # Debug log
                    
                    db.session.commit()
                    print(f"User committed to database with ID: {new_user.id}")  # Debug log
                    
                    # Verify the save worked
                    saved_user = UserData.query.filter_by(email=user_data['email']).first()
                    if saved_user:
                        print(f"Verification: User successfully saved with ID {saved_user.id}")
                    else:
                        print("WARNING: User not found after save!")
                    
                    session['chat_state'] = CHAT_STATES['COMPLETE']
                    session['user_id'] = new_user.id
                    
                    response = {
                        'message': f"Thank you {user_data['first_name']}! Your information has been saved successfully (ID: {new_user.id}). Now let me show you the relevant resources for your situation in {user_data['city']}.",
                        'type': 'text',
                        'redirect': '/resources'
                    }
                
            except Exception as e:
                print(f"Database error occurred: {str(e)}")  # Debug log
                print(f"User data that failed to save: {user_data}")  # Debug log
                import traceback
                print(f"Full traceback: {traceback.format_exc()}")  # Debug log
                response = {
                    'message': f"Sorry, there was an error saving your information: {str(e)}. Please try again.",
                    'type': 'text'
                }
        else:
            response = {
                'message': "Please enter your contact number.",
                'type': 'text'
            }
    
    return jsonify(response)

@app.route('/resources')
def resources():
    user_id = session.get('user_id')
    if not user_id:
        return redirect('/')
    
    user = db.session.get(UserData, user_id)
    if not user:
        return redirect('/')
    
    resources_data = None
    resource_type = ""
    
    if user.arrival_status == 'planning':
        resources_data = PlanningToArrive.query.filter_by(city_name=user.city).first()
        resource_type = "Planning to Arrive"
    else:
        resources_data = Arrived.query.filter_by(city_name=user.city).first()
        resource_type = "Already Arrived"
    
    return render_template('resources.html', 
                         user=user, 
                         resources=resources_data, 
                         resource_type=resource_type)

@app.route('/admin')
def admin():
    return render_template('admin.html')

@app.route('/admin/add_planning', methods=['POST'])
def add_planning_data():
    data = request.json
    new_planning = PlanningToArrive(
        city_name=data['city_name'],
        visa=data['visa'],
        health_insurance=data['health_insurance'],
        accommodation=data['accommodation'],
        financial_proof=data['financial_proof'],
        airplane_ticket=data['airplane_ticket'],
        ticket_to_city=data['ticket_to_city']
    )
    db.session.add(new_planning)
    db.session.commit()
    return jsonify({'status': 'success'})

@app.route('/admin/add_arrived', methods=['POST'])
def add_arrived_data():
    data = request.json
    new_arrived = Arrived(
        city_name=data['city_name'],
        register_residence=data['register_residence'],
        open_bank_account=data['open_bank_account'],
        public_transportation=data['public_transportation']
    )
    db.session.add(new_arrived)
    db.session.commit()
    return jsonify({'status': 'success'})

@app.route('/admin/delete_user/<email>')
def delete_user_by_email(email):
    """Delete a specific user by email - for testing purposes"""
    try:
        user = UserData.query.filter_by(email=email).first()
        if user:
            db.session.delete(user)
            db.session.commit()
            return jsonify({'status': 'success', 'message': f'User with email {email} deleted successfully'})
        else:
            return jsonify({'status': 'error', 'message': f'No user found with email {email}'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/admin/reset_db')
def reset_database():
    """Reset database - use with caution!"""
    try:
        db.drop_all()
        db.create_all()
        init_sample_data()
        return jsonify({'status': 'success', 'message': 'Database reset successfully'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/test_db_insert')
def test_db_insert():
    """Test route to manually insert data and verify database works"""
    try:
        # Create a test user
        test_user = UserData(
            first_name="Test",
            last_name="User",
            city="TestCity",
            arrival_status="planning",
            email=f"test_{datetime.now().strftime('%H%M%S')}@example.com",
            contact_number="1234567890"
        )
        
        print(f"Creating test user: {test_user}")
        db.session.add(test_user)
        db.session.commit()
        print(f"Test user saved with ID: {test_user.id}")
        
        # Immediately try to retrieve it
        saved_user = UserData.query.filter_by(email=test_user.email).first()
        if saved_user:
            return jsonify({
                'status': 'success',
                'message': 'Test user created and retrieved successfully',
                'user_data': {
                    'id': saved_user.id,
                    'name': f"{saved_user.first_name} {saved_user.last_name}",
                    'email': saved_user.email,
                    'city': saved_user.city,
                    'status': saved_user.arrival_status
                }
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'User was created but could not be retrieved'
            })
            
    except Exception as e:
        import traceback
        return jsonify({
            'status': 'error',
            'message': str(e),
            'traceback': traceback.format_exc()
        })

@app.route('/admin/create_tables')
def create_tables():
    """Manually create all database tables"""
    try:
        # Drop all tables first
        db.drop_all()
        # Create all tables
        db.create_all()
        # Add sample data
        init_sample_data()
        
        # Verify tables were created
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        table_names = inspector.get_table_names()
        
        return jsonify({
            'status': 'success', 
            'message': 'All tables created successfully',
            'tables_created': table_names
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/debug')
def debug_info():
    """Debug route to check database status"""
    import os
    from sqlalchemy import inspect
    try:
        # Get absolute path of database
        db_path = os.path.abspath('germany_student_guide.db')
        db_exists = os.path.exists(db_path)
        
        # Check what tables exist
        inspector = inspect(db.engine)
        table_names = inspector.get_table_names()
        
        # Initialize counts
        user_count = 0
        planning_count = 0
        arrived_count = 0
        users_data = []
        
        # Only query if tables exist
        if 'user_data' in table_names:
            user_count = UserData.query.count()
            all_users = UserData.query.all()
            for user in all_users:
                users_data.append({
                    'id': user.id,
                    'name': f"{user.first_name} {user.last_name}",
                    'email': user.email,
                    'city': user.city,
                    'status': user.arrival_status,
                    'contact': user.contact_number,
                    'created': user.created_at.strftime('%Y-%m-%d %H:%M:%S')
                })
        
        if 'planning_to_arrive' in table_names:
            planning_count = PlanningToArrive.query.count()
            
        if 'arrived' in table_names:
            arrived_count = Arrived.query.count()
        
        return jsonify({
            'database_path': db_path,
            'database_exists': db_exists,
            'current_directory': os.getcwd(),
            'tables_in_database': table_names,
            'users_count': user_count,
            'planning_resources': planning_count,
            'arrived_resources': arrived_count,
            'all_users': users_data,
            'status': 'Database connection OK'
        })
    except Exception as e:
        import traceback
        return jsonify({
            'error': str(e), 
            'current_directory': os.getcwd(),
            'traceback': traceback.format_exc()
        })

@app.route('/admin/view_users')
def view_users():
    users = UserData.query.all()
    return render_template('view_users.html', users=users)

@app.route('/admin/view_planning')
def view_planning():
    planning_data = PlanningToArrive.query.all()
    return render_template('view_planning.html', planning_data=planning_data)

@app.route('/admin/view_arrived')
def view_arrived():
    arrived_data = Arrived.query.all()
    return render_template('view_arrived.html', arrived_data=arrived_data)

def init_sample_data():
    # Add sample data for testing
    if not PlanningToArrive.query.first():
        planning_berlin = PlanningToArrive(
            city_name='Berlin',
            visa='https://berlin.diplo.de/visa-info',
            health_insurance='https://www.tk.de/en/international-visitors',
            accommodation='https://www.wg-gesucht.de/',
            financial_proof='https://www.germany.travel/en/planning/entry-requirements.html',
            airplane_ticket='https://www.lufthansa.com/',
            ticket_to_city='https://www.bvg.de/en'
        )
        
        planning_munich = PlanningToArrive(
            city_name='Munich',
            visa='https://munich.diplo.de/visa-info',
            health_insurance='https://www.aok.de/en/',
            accommodation='https://www.immobilienscout24.de/',
            financial_proof='https://www.germany.travel/en/planning/entry-requirements.html',
            airplane_ticket='https://www.lufthansa.com/',
            ticket_to_city='https://www.mvg.de/en'
        )
        
        arrived_berlin = Arrived(
            city_name='Berlin',
            register_residence='https://service.berlin.de/dienstleistung/120686/',
            open_bank_account='https://www.deutsche-bank.de/pk/konto-und-karte/konten-im-ueberblick/das-junge-konto.html',
            public_transportation='https://www.bvg.de/en/subscriptions-and-tickets'
        )
        
        arrived_munich = Arrived(
            city_name='Munich',
            register_residence='https://www.muenchen.de/rathaus/Stadtverwaltung/Kreisverwaltungsreferat/Buergerbuero/',
            open_bank_account='https://www.sparkasse-muenchen.de/',
            public_transportation='https://www.mvg.de/en/tickets-and-fares'
        )
        
        db.session.add_all([planning_berlin, planning_munich, arrived_berlin, arrived_munich])
        db.session.commit()

if __name__ == '__main__':
    with app.app_context():
        # Force database recreation
        #db.drop_all()
        db.create_all()
        #init_sample_data()
        print("Database recreated from scratch!")
    app.run(debug=True)