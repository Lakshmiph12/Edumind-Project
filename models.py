"""
Database Models for EduMind AI Tutoring System

This file defines all the database tables and relationships.
Uses SQLAlchemy ORM for easy database management.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import json

# This will be initialized by the app
db = SQLAlchemy()

class User(db.Model):
    """
    User model for all types of users (Student, Teacher, Parent, Admin)
    """
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # student, teacher, parent, admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    student_progress = db.relationship('StudentProgress', backref='student', lazy=True)
    learning_sessions = db.relationship('LearningSession', backref='student', lazy=True)
    
    def set_password(self, password):
        """Hash and set the password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches the hash"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

class Subject(db.Model):
    """
    Subjects like Math, Science, English, etc.
    """
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    color = db.Column(db.String(7), default='#007bff')  # Hex color for UI
    
    # Relationships
    concepts = db.relationship('Concept', backref='subject', lazy=True)
    
    def __repr__(self):
        return f'<Subject {self.name}>'

class Concept(db.Model):
    """
    Learning concepts within subjects (e.g., "Addition" in Math)
    """
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    difficulty_level = db.Column(db.Integer, default=1)  # 1-5 scale
    prerequisite_concepts = db.Column(db.Text)  # JSON string of prerequisite concept IDs
    learning_objectives = db.Column(db.Text)
    
    # Relationships
    questions = db.relationship('Question', backref='concept', lazy=True)
    student_progress = db.relationship('StudentProgress', backref='concept', lazy=True)
    
    def get_prerequisites(self):
        """Get list of prerequisite concept IDs"""
        if self.prerequisite_concepts:
            return json.loads(self.prerequisite_concepts)
        return []
    
    def set_prerequisites(self, concept_ids):
        """Set prerequisite concept IDs"""
        self.prerequisite_concepts = json.dumps(concept_ids)
    
    def __repr__(self):
        return f'<Concept {self.name}>'

class Question(db.Model):
    """
    Questions for assessment and practice
    """
    id = db.Column(db.Integer, primary_key=True)
    concept_id = db.Column(db.Integer, db.ForeignKey('concept.id'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(50), default='multiple_choice')  # multiple_choice, multiple_select, fill_blank, true_false
    options = db.Column(db.Text)  # JSON string for multiple choice options
    correct_answer = db.Column(db.String(500), nullable=False)  # For MSQ, stores JSON array of correct answers
    difficulty = db.Column(db.Float, default=0.5)  # Item Response Theory difficulty parameter
    discrimination = db.Column(db.Float, default=1.0)  # IRT discrimination parameter
    hints = db.Column(db.Text)  # JSON string of progressive hints
    explanation = db.Column(db.Text)  # Explanation of the correct answer
    
    # Relationships
    responses = db.relationship('StudentResponse', backref='question', lazy=True)
    
    def get_options(self):
        """Get multiple choice options as list"""
        if self.options:
            return json.loads(self.options)
        return []
    
    def set_options(self, options_list):
        """Set multiple choice options"""
        self.options = json.dumps(options_list)
    
    def get_hints(self):
        """Get progressive hints as list"""
        if self.hints:
            return json.loads(self.hints)
        return []
    
    def set_hints(self, hints_list):
        """Set progressive hints"""
        self.hints = json.dumps(hints_list)
    
    def get_correct_answers(self):
        """Get correct answer(s) as list - handles both single and multiple select"""
        if self.question_type == 'multiple_select':
            try:
                return json.loads(self.correct_answer)
            except json.JSONDecodeError:
                return [self.correct_answer]
        return [self.correct_answer]
    
    def set_correct_answers(self, answers):
        """Set correct answer(s) - accepts list for MSQ or string for MCQ"""
        if isinstance(answers, list):
            self.correct_answer = json.dumps(answers)
        else:
            self.correct_answer = str(answers)
    
    def check_answer(self, student_answer):
        """Check if student answer is correct - handles both MCQ and MSQ"""
        if self.question_type == 'multiple_select':
            correct_answers = self.get_correct_answers()
            # For MSQ, student_answer should be a list
            if isinstance(student_answer, str):
                try:
                    student_answer = json.loads(student_answer)
                except json.JSONDecodeError:
                    student_answer = [student_answer]
            # Check if sets match (order doesn't matter)
            return set(str(a).strip().lower() for a in student_answer) == set(str(a).strip().lower() for a in correct_answers)
        else:
            # For MCQ, simple string comparison
            return str(student_answer).strip().lower() == str(self.correct_answer).strip().lower()
    
    def __repr__(self):
        return f'<Question {self.id}: {self.question_text[:50]}...>'

class StudentProgress(db.Model):
    """
    Tracks student mastery of concepts using Bayesian Knowledge Tracing
    """
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    concept_id = db.Column(db.Integer, db.ForeignKey('concept.id'), nullable=False)
    mastery_probability = db.Column(db.Float, default=0.1)  # P(L) - probability of knowing
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    attempts_count = db.Column(db.Integer, default=0)
    correct_count = db.Column(db.Integer, default=0)
    streak_count = db.Column(db.Integer, default=0)  # Current correct streak
    mastery_achieved = db.Column(db.Boolean, default=False)
    mastery_date = db.Column(db.DateTime)
    
    # BKT Parameters
    p_init = db.Column(db.Float, default=0.1)  # Initial knowledge probability
    p_transit = db.Column(db.Float, default=0.3)  # Learning rate
    p_slip = db.Column(db.Float, default=0.1)  # Slip probability (know but answer wrong)
    p_guess = db.Column(db.Float, default=0.25)  # Guess probability (don't know but answer right)
    
    def update_mastery(self, is_correct):
        """Update mastery probability using BKT"""
        # Bayesian Knowledge Tracing update
        if is_correct:
            # P(L_new | correct) = P(L_old) * (1 - p_slip) / [P(L_old) * (1 - p_slip) + (1 - P(L_old)) * p_guess]
            numerator = self.mastery_probability * (1 - self.p_slip)
            denominator = numerator + (1 - self.mastery_probability) * self.p_guess
            self.mastery_probability = numerator / denominator if denominator > 0 else self.mastery_probability
            self.correct_count += 1
            self.streak_count += 1
        else:
            # P(L_new | incorrect) = P(L_old) * p_slip / [P(L_old) * p_slip + (1 - P(L_old)) * (1 - p_guess)]
            numerator = self.mastery_probability * self.p_slip
            denominator = numerator + (1 - self.mastery_probability) * (1 - self.p_guess)
            self.mastery_probability = numerator / denominator if denominator > 0 else self.mastery_probability
            self.streak_count = 0
        
        # Apply learning (transition to learned state)
        self.mastery_probability = self.mastery_probability + (1 - self.mastery_probability) * self.p_transit
        
        # Update counts and check mastery
        self.attempts_count += 1
        self.last_updated = datetime.utcnow()
        
        # Check if mastery achieved (threshold: 0.95 probability and 3 consecutive correct)
        if self.mastery_probability >= 0.95 and self.streak_count >= 3 and not self.mastery_achieved:
            self.mastery_achieved = True
            self.mastery_date = datetime.utcnow()
    
    def __repr__(self):
        return f'<Progress User:{self.student_id} Concept:{self.concept_id} Mastery:{self.mastery_probability:.2f}>'

class StudentResponse(db.Model):
    """
    Individual student responses to questions
    """
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('question.id'), nullable=False)
    session_id = db.Column(db.Integer, db.ForeignKey('learning_session.id'))
    response = db.Column(db.String(500), nullable=False)
    is_correct = db.Column(db.Boolean, nullable=False)
    time_taken = db.Column(db.Integer)  # seconds
    hints_used = db.Column(db.Integer, default=0)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    confidence_level = db.Column(db.Integer)  # 1-5 scale
    
    # Relationships
    student = db.relationship('User', backref='responses')
    
    def __repr__(self):
        return f'<Response User:{self.student_id} Q:{self.question_id} Correct:{self.is_correct}>'

class LearningSession(db.Model):
    """
    Learning sessions to track student activity
    """
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'))
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime)
    questions_attempted = db.Column(db.Integer, default=0)
    questions_correct = db.Column(db.Integer, default=0)
    hints_used = db.Column(db.Integer, default=0)
    concepts_practiced = db.Column(db.Text)  # JSON string of concept IDs
    session_type = db.Column(db.String(50), default='practice')  # practice, assessment, review
    
    # Relationships
    responses = db.relationship('StudentResponse', backref='session', lazy=True)
    subject = db.relationship('Subject', backref='learning_sessions', lazy=True)
    
    def get_concepts_practiced(self):
        """Get list of concept IDs practiced in this session"""
        if self.concepts_practiced:
            return json.loads(self.concepts_practiced)
        return []
    
    def set_concepts_practiced(self, concept_ids):
        """Set concept IDs practiced in this session"""
        self.concepts_practiced = json.dumps(concept_ids)
    
    def calculate_accuracy(self):
        """Calculate accuracy percentage for this session"""
        if self.questions_attempted > 0:
            return (self.questions_correct / self.questions_attempted) * 100
        return 0
    
    def get_duration_minutes(self):
        """Get session duration in minutes"""
        if self.end_time and self.start_time:
            delta = self.end_time - self.start_time
            return int(delta.total_seconds() / 60)
        return 0
    
    def __repr__(self):
        return f'<Session User:{self.student_id} {self.session_type} {self.start_time}>'

class Achievement(db.Model):
    """
    Student achievements and badges
    """
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    badge_icon = db.Column(db.String(50))  # Font Awesome icon class
    badge_color = db.Column(db.String(7), default='#ffd700')  # Hex color
    criteria = db.Column(db.Text)  # JSON string describing achievement criteria
    points = db.Column(db.Integer, default=10)
    
    def __repr__(self):
        return f'<Achievement {self.name}>'

class StudentAchievement(db.Model):
    """
    Junction table for student achievements
    """
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    achievement_id = db.Column(db.Integer, db.ForeignKey('achievement.id'), nullable=False)
    earned_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student = db.relationship('User', backref='achievements')
    achievement = db.relationship('Achievement', backref='earned_by')
    
    def __repr__(self):
        return f'<StudentAchievement User:{self.student_id} Achievement:{self.achievement_id}>'

class ExplanationLog(db.Model):
    """
    Logs for explainable AI decisions
    """
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    decision_type = db.Column(db.String(50), nullable=False)  # hint_selection, question_selection, etc.
    decision_context = db.Column(db.Text)  # JSON context data
    decision_reasoning = db.Column(db.Text)  # Human-readable explanation
    confidence_score = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student = db.relationship('User', backref='explanation_logs')
    
    def __repr__(self):
        return f'<ExplanationLog {self.decision_type} for User:{self.student_id}>'

class ChatMessage(db.Model):
    """
    Chat messages between users and AI assistant
    """
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    session_id = db.Column(db.String(100))  # To group messages in a conversation
    
    # Relationships
    user = db.relationship('User', backref='chat_messages')
    
    def __repr__(self):
        return f'<ChatMessage User:{self.user_id} {self.timestamp}>'
