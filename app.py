from flask import Flask, render_template, request, jsonify, session, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Database configuration with absolute path
basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'germany_student_guide.db')
print(f"Database path: {db_path}")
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
    'USER_TYPE': 'user_type',
    'LOGIN_EMAIL': 'login_email',
    'FIRST_NAME': 'first_name',
    'LAST_NAME': 'last_name',
    'CITY': 'city',
    'ARRIVAL_STATUS': 'arrival_status',
    'EMAIL': 'email',
    'CONTACT': 'contact',
    'COMPLETE': 'complete',
    'RETURNING_USER': 'returning_user',
    'UPDATE_CITY': 'update_city',
    'UPDATE_STATUS': 'update_status',
    'UPDATE_CONTACT': 'update_contact'
}

# Routes
@app.route('/')
def index():
    session['chat_state'] = CHAT_STATES['START']
    session['user_data'] = {}
    session.pop('user_id', None)
    return render_template('chat.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_input = request.json.get('message', '').strip()
    chat_state = session.get('chat_state', CHAT_STATES['START'])
    user_data = session.get('user_data', {})
    
    response = {}
    
    # Initial welcome and user type selection
    if chat_state == CHAT_STATES['START']:
        response = {
            'message': "🌍 Welcome to Germany Student Guide! I'm here to help you with your journey to Germany. Are you a new user or do you already have an account with us?",
            'type': 'buttons',
            'buttons': [
                {'text': '🆕 New User', 'value': 'new_user'},
                {'text': '👤 Already Registered', 'value': 'returning_user'}
            ]
        }
        session['chat_state'] = CHAT_STATES['USER_TYPE']
    
    elif chat_state == CHAT_STATES['USER_TYPE']:
        if user_input == 'new_user':
            response = {
                'message': "Great! Let's get you registered. I'll need some basic information from you. What's your first name?",
                'type': 'text'
            }
            session['chat_state'] = CHAT_STATES['FIRST_NAME']
        elif user_input == 'returning_user':
            response = {
                'message': "Welcome back! Please enter the email address you used when you registered with us.",
                'type': 'text'
            }
            session['chat_state'] = CHAT_STATES['LOGIN_EMAIL']
        else:
            response = {
                'message': "Please select whether you're a new user or already registered using the buttons above.",
                'type': 'text'
            }
    
    # Login flow for returning users
    elif chat_state == CHAT_STATES['LOGIN_EMAIL']:
        if user_input and '@' in user_input:
            existing_user = UserData.query.filter_by(email=user_input.strip()).first()
            if existing_user:
                session['user_id'] = existing_user.id
                session['chat_state'] = CHAT_STATES['RETURNING_USER']
                response = {
                    'message': f"Welcome back, {existing_user.first_name} {existing_user.last_name}! 🎉\n\nI found your information:\n• City: {existing_user.city}\n• Status: {'Planning to Arrive' if existing_user.arrival_status == 'planning' else 'Already Arrived'}\n• Email: {existing_user.email}\n\nWhat would you like to do?",
                    'type': 'buttons',
                    'buttons': [
                        {'text': '📋 Show My Resources', 'value': 'show_resources'},
                        {'text': '✏️ Update My Information', 'value': 'update_info'},
                        {'text': '🔄 Start Fresh Registration', 'value': 'new_registration'}
                    ]
                }
            else:
                response = {
                    'message': f"I couldn't find an account with the email '{user_input}'. Would you like to register as a new user or try a different email?",
                    'type': 'buttons',
                    'buttons': [
                        {'text': '🆕 Register as New User', 'value': 'new_user'},
                        {'text': '📧 Try Different Email', 'value': 'retry_email'}
                    ]
                }
        else:
            response = {
                'message': "Please enter a valid email address.",
                'type': 'text'
            }
    
    # Returning user menu
    elif chat_state == CHAT_STATES['RETURNING_USER']:
        if user_input == 'show_resources':
            response = {
                'message': "Perfect! Let me show you your personalized resources based on your profile.",
                'type': 'text',
                'redirect': '/resources'
            }
        elif user_input == 'update_info':
            response = {
                'message': "I'll help you update your information. What would you like to update?",
                'type': 'buttons',
                'buttons': [
                    {'text': '🏙️ Update City', 'value': 'update_city'},
                    {'text': '✈️ Update Arrival Status', 'value': 'update_status'},
                    {'text': '📞 Update Contact Info', 'value': 'update_contact'}
                ]
            }
        elif user_input == 'update_city':
            response = {
                'message': "What's your new city? Please enter the city name:",
                'type': 'text'
            }
            session['chat_state'] = CHAT_STATES['UPDATE_CITY']
        elif user_input == 'update_status':
            response = {
                'message': "What's your current arrival status?",
                'type': 'buttons',
                'buttons': [
                    {'text': 'Planning to Arrive', 'value': 'planning'},
                    {'text': 'Already Arrived', 'value': 'arrived'}
                ]
            }
            session['chat_state'] = CHAT_STATES['UPDATE_STATUS']
        elif user_input == 'update_contact':
            response = {
                'message': "Please enter your new contact number:",
                'type': 'text'
            }
            session['chat_state'] = CHAT_STATES['UPDATE_CONTACT']
        elif user_input == 'new_registration':
            session['user_data'] = {}
            session.pop('user_id', None)
            response = {
                'message': "Starting fresh registration! What's your first name?",
                'type': 'text'
            }
            session['chat_state'] = CHAT_STATES['FIRST_NAME']
        elif user_input == 'retry_email':
            response = {
                'message': "Please enter your registered email address:",
                'type': 'text'
            }
            session['chat_state'] = CHAT_STATES['LOGIN_EMAIL']
        elif user_input == 'main_menu':
            user_id = session.get('user_id')
            if user_id:
                user = db.session.get(UserData, user_id)
                if user:
                    response = {
                        'message': f"Welcome back to the main menu, {user.first_name}! What would you like to do?",
                        'type': 'buttons',
                        'buttons': [
                            {'text': '📋 Show My Resources', 'value': 'show_resources'},
                            {'text': '✏️ Update My Information', 'value': 'update_info'},
                            {'text': '🔄 Start Fresh Registration', 'value': 'new_registration'}
                        ]
                    }
                else:
                    response = {
                        'message': "Please log in again.",
                        'type': 'text'
                    }
                    session['chat_state'] = CHAT_STATES['START']
            else:
                response = {
                    'message': "Please log in first.",
                    'type': 'text'
                }
                session['chat_state'] = CHAT_STATES['START']
        else:
            response = {
                'message': "Please select an option using the buttons above.",
                'type': 'text'
            }
    
    # New user registration flow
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
                print(f"Attempting to save user data: {user_data}")
                
                # Check if email already exists
                existing_user = UserData.query.filter_by(email=user_data['email']).first()
                if existing_user:
                    print(f"Email {user_data['email']} already exists in database")
                    response = {
                        'message': f"This email ({user_data['email']}) is already registered. Please provide a different email address.",
                        'type': 'text'
                    }
                    session['chat_state'] = CHAT_STATES['EMAIL']
                else:
                    print("Creating new user...")
                    new_user = UserData(
                        first_name=user_data['first_name'],
                        last_name=user_data['last_name'],
                        city=user_data['city'],
                        arrival_status=user_data['arrival_status'],
                        email=user_data['email'],
                        contact_number=user_data['contact_number']
                    )
                    
                    db.session.add(new_user)
                    db.session.commit()
                    print(f"User committed to database with ID: {new_user.id}")
                    
                    session['chat_state'] = CHAT_STATES['COMPLETE']
                    session['user_id'] = new_user.id
                    
                    response = {
                        'message': f"Thank you {user_data['first_name']}! Your information has been saved successfully. Now let me show you the relevant resources for your situation in {user_data['city']}.",
                        'type': 'text',
                        'redirect': '/resources'
                    }
                
            except Exception as e:
                print(f"Database error occurred: {str(e)}")
                import traceback
                print(f"Full traceback: {traceback.format_exc()}")
                response = {
                    'message': f"Sorry, there was an error saving your information: {str(e)}. Please try again.",
                    'type': 'text'
                }
        else:
            response = {
                'message': "Please enter your contact number.",
                'type': 'text'
            }
    
    # Update functionality states
    elif chat_state == CHAT_STATES['UPDATE_CITY']:
        if user_input:
            user_id = session.get('user_id')
            if user_id:
                try:
                    user = db.session.get(UserData, user_id)
                    if user:
                        old_city = user.city
                        user.city = user_input.strip()
                        db.session.commit()
                        
                        response = {
                            'message': f"✅ Great! Your city has been updated from '{old_city}' to '{user.city}'. Would you like to see your updated resources or make more changes?",
                            'type': 'buttons',
                            'buttons': [
                                {'text': '📋 Show Updated Resources', 'value': 'show_resources'},
                                {'text': '✏️ Make More Changes', 'value': 'update_info'},
                                {'text': '🏠 Back to Main Menu', 'value': 'main_menu'}
                            ]
                        }
                        session['chat_state'] = CHAT_STATES['RETURNING_USER']
                    else:
                        response = {
                            'message': "Sorry, I couldn't find your user account. Please try logging in again.",
                            'type': 'text'
                        }
                        session['chat_state'] = CHAT_STATES['START']
                except Exception as e:
                    response = {
                        'message': f"Sorry, there was an error updating your city: {str(e)}. Please try again.",
                        'type': 'text'
                    }
            else:
                response = {
                    'message': "Please log in first to update your information.",
                    'type': 'text'
                }
                session['chat_state'] = CHAT_STATES['START']
        else:
            response = {
                'message': "Please enter a valid city name.",
                'type': 'text'
            }
    
    elif chat_state == CHAT_STATES['UPDATE_STATUS']:
        if user_input in ['planning', 'arrived']:
            user_id = session.get('user_id')
            if user_id:
                try:
                    user = db.session.get(UserData, user_id)
                    if user:
                        old_status = user.arrival_status
                        user.arrival_status = user_input
                        db.session.commit()
                        
                        status_text = "Planning to Arrive" if user_input == 'planning' else "Already Arrived"
                        old_status_text = "Planning to Arrive" if old_status == 'planning' else "Already Arrived"
                        
                        response = {
                            'message': f"✅ Perfect! Your status has been updated from '{old_status_text}' to '{status_text}'. Would you like to see your updated resources?",
                            'type': 'buttons',
                            'buttons': [
                                {'text': '📋 Show Updated Resources', 'value': 'show_resources'},
                                {'text': '✏️ Make More Changes', 'value': 'update_info'},
                                {'text': '🏠 Back to Main Menu', 'value': 'main_menu'}
                            ]
                        }
                        session['chat_state'] = CHAT_STATES['RETURNING_USER']
                    else:
                        response = {
                            'message': "Sorry, I couldn't find your user account. Please try logging in again.",
                            'type': 'text'
                        }
                        session['chat_state'] = CHAT_STATES['START']
                except Exception as e:
                    response = {
                        'message': f"Sorry, there was an error updating your status: {str(e)}. Please try again.",
                        'type': 'text'
                    }
            else:
                response = {
                    'message': "Please log in first to update your information.",
                    'type': 'text'
                }
                session['chat_state'] = CHAT_STATES['START']
        else:
            response = {
                'message': "Please select a valid arrival status using the buttons above.",
                'type': 'text'
            }
    
    elif chat_state == CHAT_STATES['UPDATE_CONTACT']:
        if user_input:
            user_id = session.get('user_id')
            if user_id:
                try:
                    user = db.session.get(UserData, user_id)
                    if user:
                        old_contact = user.contact_number
                        user.contact_number = user_input.strip()
                        db.session.commit()
                        
                        response = {
                            'message': f"✅ Excellent! Your contact number has been updated from '{old_contact}' to '{user.contact_number}'. What would you like to do next?",
                            'type': 'buttons',
                            'buttons': [
                                {'text': '📋 Show My Resources', 'value': 'show_resources'},
                                {'text': '✏️ Make More Changes', 'value': 'update_info'},
                                {'text': '🏠 Back to Main Menu', 'value': 'main_menu'}
                            ]
                        }
                        session['chat_state'] = CHAT_STATES['RETURNING_USER']
                    else:
                        response = {
                            'message': "Sorry, I couldn't find your user account. Please try logging in again.",
                            'type': 'text'
                        }
                        session['chat_state'] = CHAT_STATES['START']
                except Exception as e:
                    response = {
                        'message': f"Sorry, there was an error updating your contact: {str(e)}. Please try again.",
                        'type': 'text'
                    }
            else:
                response = {
                    'message': "Please log in first to update your information.",
                    'type': 'text'
                }
                session['chat_state'] = CHAT_STATES['START']
        else:
            response = {
                'message': "Please enter a valid contact number.",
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
    
    # Check if user just completed registration or is returning
    is_new_user = session.get('chat_state') == CHAT_STATES['COMPLETE']
    
    return render_template('resources.html', 
                         user=user, 
                         resources=resources_data, 
                         resource_type=resource_type,
                         is_new_user=is_new_user)

# Admin routes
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

@app.route('/admin/view_users')
def view_users():
    users = UserData.query.all()
    return render_template('view_users.html', users=users)

@app.route('/admin/delete_user/<email>')
def delete_user_by_email(email):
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
    try:
        db.drop_all()
        db.create_all()
        init_sample_data()
        return jsonify({'status': 'success', 'message': 'Database reset successfully'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/clear_session')
def clear_session():
    session.clear()
    return jsonify({'status': 'success', 'message': 'Session cleared'})

# Debug and testing routes
@app.route('/debug')
def debug_info():
    import os
    from sqlalchemy import inspect
    try:
        # Get absolute path of database
        db_path_abs = os.path.abspath('germany_student_guide.db')
        db_exists = os.path.exists(db_path_abs)
        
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
            'database_path': db_path_abs,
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

@app.route('/test_db_insert')
def test_db_insert():
    try:
        test_user = UserData(
            first_name="Test",
            last_name="User",
            city="TestCity",
            arrival_status="planning",
            email=f"test_{datetime.now().strftime('%H%M%S')}@example.com",
            contact_number="1234567890"
        )
        
        db.session.add(test_user)
        db.session.commit()
        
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

def init_sample_data():
    """Initialize sample data for testing"""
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
        db.create_all()
        init_sample_data()
        print("Database initialized successfully!")
    app.run(debug=True)