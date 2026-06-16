"""
EduMind AI: Adaptive Tutoring System
A complete rule-based tutoring system addressing Bloom's 2-Sigma Problem

This is the main application file that starts the web server.
Just run: python app.py
"""

from flask import Flask
import os
import sys

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///edumind.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
try:
    # Import models first to get the db instance
    from models import db
    
    # Initialize the database with the app
    db.init_app(app)
    
    # Import all models and routes after db initialization
    from models import *
    from adaptive_engine import AdaptiveEngine
    from routes import *
    
    # Initialize the adaptive learning engine
    adaptive_engine = AdaptiveEngine()
    
except ImportError as e:
    print(f"Database initialization failed: {e}")
    print("Running in demo mode without database...")
    db = None
    adaptive_engine = None

if __name__ == '__main__':
    if db is None:
        print("Database initialization failed earlier. Please review the error messages and ensure all dependencies are installed.")
        sys.exit(1)
    
    # Create all database tables
    with app.app_context():
        db.create_all()
        # Initialize sample data if database is empty
        if User.query.count() == 0:
            from sample_data import initialize_sample_data
            initialize_sample_data(db)
        else:
            # Check if CISCE questions need updating
            from models import Concept, Question
            ap_concept = Concept.query.filter_by(name='Arithmetic Progression').first()
            if ap_concept:
                ap_question_count = Question.query.filter_by(concept_id=ap_concept.id).count()
                # If less than 50 questions, update them
                if ap_question_count < 50:
                    print("\n🔄 Updating CISCE curriculum questions...")
                    try:
                        from update_questions import update_cisce_questions
                        update_cisce_questions()
                    except Exception as e:
                        print(f"⚠️  Could not auto-update questions: {e}")
                        print("   Run 'python update_questions.py' manually to update questions.")
    
    print("=== EduMind AI Tutoring System Starting ===")
    print("Open your browser and go to: http://localhost:5000")
    print("Demo Accounts (all use password='password'):")
    print("   Student: username=student1  (Aarav Sharma)")
    print("   Teacher: username=teacher1 (Prof. Meera Rao)")
    print("   Parent:  username=parent1  (Neha Sharma)")
    print("   Admin:   username=admin    (System Administrator)")
    print("\nFeatures available:")
    print("   - Adaptive Learning Engine with Bayesian Knowledge Tracing")
    print("   - Real-time Progress Dashboards")
    print("   - Intelligent Hint System")
    print("   - Explainable AI Decisions")
    print("   - Multi-role User Management")
    
    # Run the Flask development server
    app.run(debug=True, host='0.0.0.0', port=5000)