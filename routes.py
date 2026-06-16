"""
Routes for EduMind AI Tutoring System

This file defines all the web pages and API endpoints.
Each route handles different user interactions and pages.
"""

from flask import render_template, request, redirect, url_for, session, flash, jsonify
from app import app
from models import db
from models import *
from adaptive_engine import AdaptiveEngine
from datetime import datetime, timedelta
import json

# Initialize adaptive engine
adaptive_engine = AdaptiveEngine()

@app.route('/')
def index():
    """Home page - shows different content based on user role"""
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user.role == 'student':
            return redirect(url_for('student_dashboard'))
        elif user.role == 'teacher':
            return redirect(url_for('teacher_dashboard'))
        elif user.role == 'parent':
            return redirect(url_for('parent_dashboard'))
        elif user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
    
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            
            # Update last login
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            flash(f'Welcome back, {user.first_name}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out successfully', 'info')
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        role = request.form['role']
        
        # Check if username already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return render_template('register.html')
        
        # Check if email already exists
        if User.query.filter_by(email=email).first():
            flash('Email already exists', 'error')
            return render_template('register.html')
        
        # Create new user
        user = User(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            role=role
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

# Student Routes
@app.route('/student/dashboard')
def student_dashboard():
    """Student dashboard with progress overview"""
    if 'user_id' not in session or session.get('role') != 'student':
        return redirect(url_for('login'))
    
    student_id = session['user_id']
    dashboard_data = adaptive_engine.get_dashboard_data(student_id)
    
    return render_template('student/dashboard.html', data=dashboard_data)

@app.route('/student/subjects')
def student_subjects():
    """List of available subjects for student"""
    if 'user_id' not in session or session.get('role') != 'student':
        return redirect(url_for('login'))
    
    # Remove duplicate subject names by keeping the earliest record for each name.
    subjects = []
    seen_names = set()
    for subject in Subject.query.order_by(Subject.name.asc(), Subject.id.asc()).all():
        normalized_name = subject.name.strip().lower()
        if normalized_name not in seen_names:
            subjects.append(subject)
            seen_names.add(normalized_name)
    
    return render_template('student/subjects.html', subjects=subjects)

@app.route('/student/subject/<int:subject_id>')
def student_subject_detail(subject_id):
    """Detailed view of a subject with learning path"""
    if 'user_id' not in session or session.get('role') != 'student':
        return redirect(url_for('login'))
    
    student_id = session['user_id']
    subject = Subject.query.get_or_404(subject_id)
    learning_path = adaptive_engine.get_learning_path(student_id, subject_id)
    
    # Get student progress for each concept
    progress_dict = {}
    for progress in StudentProgress.query.filter_by(student_id=student_id):
        progress_dict[progress.concept_id] = progress
    
    return render_template('student/subject_detail.html', 
                         subject=subject, 
                         learning_path=learning_path,
                         progress_dict=progress_dict)

@app.route('/student/practice/<int:concept_id>')
def student_practice(concept_id):
    """Practice questions for a specific concept"""
    if 'user_id' not in session or session.get('role') != 'student':
        return redirect(url_for('login'))
    
    student_id = session['user_id']
    concept = Concept.query.get_or_404(concept_id)
    
    # Start a new learning session
    session_obj = LearningSession(
        student_id=student_id,
        subject_id=concept.subject_id,
        session_type='practice'
    )
    db.session.add(session_obj)
    db.session.commit()
    
    # Store session ID for tracking
    session['current_session_id'] = session_obj.id
    
    return render_template('student/practice.html', concept=concept)

@app.route('/api/get_question')
def api_get_question():
    """API endpoint to get next question for practice.
       Accepts optional ?concept_id= query param. If not provided we pick a sensible default.
    """
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401

    student_id = session['user_id']
    # Accept concept_id from query string (flexible)
    concept_id = request.args.get('concept_id', type=int)

    # If no concept_id given, try to select:
    if not concept_id:
        # prefer concept from student's recent activity, else choose first unresolved concept
        recent = StudentProgress.query.filter_by(student_id=student_id).order_by(StudentProgress.last_updated.desc()).first()
        if recent:
            concept = Concept.query.get(recent.concept_id)
        else:
            concept = Concept.query.first()
    else:
        concept = Concept.query.get(concept_id)

    if not concept:
        return jsonify({'error': 'No concepts available'}), 404

    question = adaptive_engine.select_next_question(student_id, concept.id)
    if not question:
        return jsonify({'error': 'No questions available for this concept'}), 404

    return jsonify({
        'id': question.id,
        'question_text': question.question_text,
        'question_type': question.question_type,
        'options': question.get_options() if question.question_type in ['multiple_choice', 'multiple_select'] else None,
        'hints_available': len(question.get_hints()),
        'difficulty': question.difficulty,
        'explanation': question.explanation or ''
    })

@app.route('/api/get_hint/<int:question_id>')
def api_get_hint(question_id):
    """API endpoint to get hint for a question"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    student_id = session['user_id']
    hint_level = request.args.get('level', 1, type=int)
    
    hint_data = adaptive_engine.generate_hint(student_id, question_id, hint_level)
    
    return jsonify(hint_data)

@app.route('/api/submit_answer', methods=['POST'])
def api_submit_answer():
    """Handle answer submission from practice UI, update model and return result + refreshed dashboard data"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401

    data = request.get_json() or request.form
    student_id = session['user_id']
    question_id = int(data.get('question_id'))
    answer = data.get('answer')
    time_taken = int(data.get('time_taken', 0))
    hints_used = int(data.get('hints_used', 0))

    question = Question.query.get(question_id)
    if not question:
        return jsonify({'error': 'Question not found'}), 404

    # Use the model's check_answer method which handles both MCQ and MSQ
    is_correct = question.check_answer(answer)

    # Record response
    import json
    stored_response = json.dumps(answer) if isinstance(answer, (list, dict)) else str(answer)

    response = StudentResponse(
        student_id=student_id,
        question_id=question_id,
        session_id=session.get('current_session_id'),
        response=stored_response,
        is_correct=is_correct,
        time_taken=time_taken,
        hints_used=hints_used
    )
    db.session.add(response)

    # Update learning session aggregate if present
    if 'current_session_id' in session:
        session_obj = LearningSession.query.get(session['current_session_id'])
        if session_obj:
            session_obj.questions_attempted += 1
            if is_correct:
                session_obj.questions_correct += 1
            session_obj.hints_used += hints_used

    # Update student model using adaptive engine (engine will update StudentProgress)
    adaptive_engine.update_student_model(student_id, question_id, is_correct, time_taken, hints_used)

    db.session.commit()

    # Get fresh dashboard snapshot (so front-end can refresh UI)
    dashboard_snapshot = adaptive_engine.get_dashboard_data(student_id, serialize=True)

    # Format correct answer(s) for response
    correct_answer_display = None
    if not is_correct:
        if question.question_type == 'multiple_select':
            correct_answer_display = question.get_correct_answers()
        else:
            correct_answer_display = question.correct_answer
    
    return jsonify({
        'correct': is_correct,
        'explanation': question.explanation,
        'correct_answer': correct_answer_display,
        'dashboard': dashboard_snapshot
    })


@app.route('/api/student/habit_data')
def api_student_habit_data():
    """API: Daily streak and habit analytics for the logged-in student."""
    if 'user_id' not in session or session.get('role') != 'student':
        return jsonify({'error': 'Not authorized'}), 403

    student_id = session['user_id']
    today = datetime.utcnow().date()
    lookback_days = 30
    start_date = today - timedelta(days=lookback_days)

    # Load recent responses
    recent_responses = StudentResponse.query.filter_by(student_id=student_id).filter(
        StudentResponse.timestamp >= start_date
    ).order_by(StudentResponse.timestamp.desc()).all()

    # Aggregate by day
    day_stats = {}
    for r in recent_responses:
        d = r.timestamp.date()
        if d not in day_stats:
            day_stats[d] = {'attempts': 0, 'correct': 0}
        day_stats[d]['attempts'] += 1
        if r.is_correct:
            day_stats[d]['correct'] += 1

    # Compute current streak (consecutive days with at least 1 attempt, ending today)
    streak = 0
    for i in range(lookback_days + 1):
        d = today - timedelta(days=i)
        stats = day_stats.get(d)
        if stats and stats['attempts'] > 0:
            streak += 1
        else:
            if i == 0:
                # It's okay if today has 0 attempts; streak ends yesterday
                continue
            break

    # Today's stats
    today_stats = day_stats.get(today, {'attempts': 0, 'correct': 0})
    today_accuracy = (
        (today_stats['correct'] / max(today_stats['attempts'], 1)) * 100
        if today_stats['attempts'] > 0 else 0
    )

    # Last 7 days heatmap
    weekly = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        stats = day_stats.get(d, {'attempts': 0, 'correct': 0})
        accuracy = (
            (stats['correct'] / max(stats['attempts'], 1)) * 100
            if stats['attempts'] > 0 else 0
        )
        weekly.append({
            'date': d.isoformat(),
            'attempts': stats['attempts'],
            'correct': stats['correct'],
            'accuracy': accuracy
        })

    # Suggest a simple daily goal based on recent behavior
    avg_attempts = 0
    if day_stats:
        total_attempts = sum(v['attempts'] for v in day_stats.values())
        avg_attempts = total_attempts / len(day_stats)
    suggested_goal = max(10, int(round(avg_attempts)) or 10)

    return jsonify({
        'streak_days': streak,
        'today_attempts': today_stats['attempts'],
        'today_accuracy': today_accuracy,
        'weekly': weekly,
        'suggested_daily_goal': suggested_goal
    })


@app.route('/api/student/recommendations')
def api_student_recommendations():
    """API: AI-style recommendations for what the student should do next."""
    if 'user_id' not in session or session.get('role') != 'student':
        return jsonify({'error': 'Not authorized'}), 403

    student_id = session['user_id']

    # Use existing adaptive intelligence to build recommendations
    progress_records = StudentProgress.query.filter_by(student_id=student_id).all()
    if not progress_records:
        return jsonify({
            'recommendations': [
                {
                    'title': 'Start your first practice session',
                    'reason': 'You have not practiced any concepts yet. Begin with any subject to let EduMind learn about you.',
                    'action_url': url_for('student_subjects'),
                    'priority': 'high'
                }
            ]
        })

    # Weak concepts: lowest mastery that are not yet mastered
    weak = [p for p in progress_records if not p.mastery_achieved]
    weak.sort(key=lambda p: p.mastery_probability)
    weak = weak[:3]

    # Concepts due for review using spaced repetition
    review_due = []
    for p in progress_records:
        try:
            if adaptive_engine.should_review_concept(student_id, p.concept_id):
                review_due.append(p)
        except Exception:
            continue
    review_due.sort(key=lambda p: p.mastery_probability, reverse=True)
    review_due = review_due[:3]

    # "Stretch" concepts: high mastery and higher difficulty
    stretch = [
        p for p in progress_records
        if p.mastery_probability >= 0.8 and (p.concept.difficulty_level or 1) >= 3
    ]
    stretch.sort(key=lambda p: (p.mastery_probability, p.concept.difficulty_level), reverse=True)
    stretch = stretch[:2]

    recs = []
    for p in weak:
        recs.append({
            'title': f'Strengthen {p.concept.name}',
            'reason': f"Your mastery is currently at {p.mastery_probability:.0%}. A short focused practice block will quickly boost this concept.",
            'action_url': url_for('student_practice', concept_id=p.concept_id),
            'badge': 'Focus',
            'priority': 'high'
        })
    for p in review_due:
        recs.append({
            'title': f'Review {p.concept.name}',
            'reason': "Spaced repetition suggests it is a great time to revisit this concept to lock it into long-term memory.",
            'action_url': url_for('student_practice', concept_id=p.concept_id),
            'badge': 'Review',
            'priority': 'medium'
        })
    for p in stretch:
        recs.append({
            'title': f'Challenge yourself with {p.concept.name}',
            'reason': "You already understand this well. Try a quick challenge session to push towards expert-level mastery.",
            'action_url': url_for('student_practice', concept_id=p.concept_id),
            'badge': 'Challenge',
            'priority': 'low'
        })

    # Fallback if no specific recs
    if not recs:
        recs.append({
            'title': 'Continue your learning path',
            'reason': 'All concepts look well balanced right now. Continue from your subject overview to keep progressing.',
            'action_url': url_for('student_subjects'),
            'badge': 'Explore',
            'priority': 'medium'
        })

    return jsonify({'recommendations': recs})

# Teacher Routes
@app.route('/teacher/dashboard')
def teacher_dashboard():
    """Teacher dashboard with class overview"""
    if 'user_id' not in session or session.get('role') != 'teacher':
        return redirect(url_for('login'))
    
    # Get all students (in a real system, this would be filtered by class)
    students = User.query.filter_by(role='student').all()
    
    # Get recent activity
    recent_sessions = LearningSession.query.order_by(
        LearningSession.start_time.desc()
    ).limit(20).all()
    
    # Calculate class statistics
    total_students = len(students)
    active_students = len([s for s in students if s.last_login and 
                          (datetime.utcnow() - s.last_login).days <= 7])
    
    return render_template('teacher/dashboard.html', 
                         students=students,
                         recent_sessions=recent_sessions,
                         total_students=total_students,
                         active_students=active_students)

@app.route('/teacher/student/<int:student_id>')
def teacher_student_detail(student_id):
    """Detailed view of a specific student's progress"""
    if 'user_id' not in session or session.get('role') != 'teacher':
        return redirect(url_for('login'))
    
    student = User.query.get_or_404(student_id)
    dashboard_data = adaptive_engine.get_dashboard_data(student_id)
    
    return render_template('teacher/student_detail.html', 
                         student=student,
                         data=dashboard_data)

@app.route('/api/achievements')
def api_get_achievements():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    student_id = session['user_id']

    # Return achievements plus a small activity history (responses)
    achs = []
    for sa in StudentAchievement.query.filter_by(student_id=student_id).join(Achievement).all():
        a = Achievement.query.get(sa.achievement_id)
        achs.append({
            'id': a.id,
            'title': a.name,  # Use 'name' field from model
            'description': a.description,
            'earned_date': sa.earned_date.isoformat() if sa.earned_date else None
        })

    # simple recent activity (last 20 responses)
    recent = StudentResponse.query.filter_by(student_id=student_id).order_by(StudentResponse.timestamp.desc()).limit(20).all()
    recent_list = [{
        'question_id': r.question_id,
        'is_correct': r.is_correct,
        'timestamp': r.timestamp.isoformat(),
        'response': r.response,
        'hints_used': r.hints_used
    } for r in recent]

    return jsonify({'achievements': achs, 'recent_activity': recent_list})
    
@app.route('/teacher/create_topic', methods=['GET', 'POST'])
def teacher_create_topic():
    """Teacher interface for creating new topics/concepts"""
    if 'user_id' not in session or session.get('role') != 'teacher':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        subject_id = int(request.form.get('subject_id'))
        difficulty_level = int(request.form.get('difficulty_level', 3))
        learning_objectives = request.form.get('learning_objectives', '')
        
        # Create new concept
        concept = Concept(
            name=name,
            description=description,
            subject_id=subject_id,
            difficulty_level=difficulty_level,
            learning_objectives=learning_objectives
        )
        db.session.add(concept)
        db.session.commit()
        
        flash(f'Topic "{name}" created successfully!', 'success')
        return redirect(url_for('teacher_create_question', concept_id=concept.id))
    
    # GET request - show form
    subjects = Subject.query.all()
    return render_template('teacher/create_topic.html', subjects=subjects)

@app.route('/teacher/create_question', methods=['GET', 'POST'])
def teacher_create_question():
    """Teacher interface for creating custom questions"""
    if 'user_id' not in session or session.get('role') != 'teacher':
        return redirect(url_for('login'))
    
    concept_id = request.args.get('concept_id', type=int) or request.form.get('concept_id', type=int)
    
    if request.method == 'POST':
        question_text = request.form.get('question_text')
        question_type = request.form.get('question_type', 'multiple_choice')
        concept_id = int(request.form.get('concept_id'))
        difficulty = float(request.form.get('difficulty', 0.5))
        explanation = request.form.get('explanation', '')
        
        question = Question(
            concept_id=concept_id,
            question_text=question_text,
            question_type=question_type,
            difficulty=difficulty,
            explanation=explanation
        )
        
        # Handle options and correct answer(s)
        if question_type in ['multiple_choice', 'multiple_select']:
            options = []
            for i in range(1, 5):
                opt = request.form.get(f'option_{i}', '').strip()
                if opt:
                    options.append(opt)
            question.set_options(options)
            
            # Handle correct answer(s)
            if question_type == 'multiple_select':
                correct_answers = request.form.getlist('correct_answers')
                question.set_correct_answers(correct_answers)
            else:
                correct_answer = request.form.get('correct_answer', '')
                question.set_correct_answers(correct_answer)
        else:
            correct_answer = request.form.get('correct_answer', '')
            question.set_correct_answers(correct_answer)
        
        # Handle hints
        hints = []
        for i in range(1, 4):
            hint = request.form.get(f'hint_{i}', '').strip()
            if hint:
                hints.append(hint)
        if hints:
            question.set_hints(hints)
        
        db.session.add(question)
        db.session.commit()
        
        flash('Question created successfully!', 'success')
        return redirect(url_for('teacher_create_question', concept_id=concept_id))
    
    # GET request - show form
    concepts = Concept.query.all()
    selected_concept = Concept.query.get(concept_id) if concept_id else None
    return render_template('teacher/create_question.html', 
                         concepts=concepts, 
                         selected_concept=selected_concept)

@app.route('/teacher/my_topics')
def teacher_my_topics():
    """List of topics created by teacher"""
    if 'user_id' not in session or session.get('role') != 'teacher':
        return redirect(url_for('login'))
    
    # In a real system, track which teacher created which topics
    # For now, show all concepts
    concepts = Concept.query.all()
    return render_template('teacher/my_topics.html', concepts=concepts)

@app.route('/teacher/video_class', methods=['GET', 'POST'])
def teacher_video_class():
    """Teacher interface for starting video classes"""
    if 'user_id' not in session or session.get('role') != 'teacher':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        class_name = request.form.get('class_name', 'Live Class')
        # Generate a unique room name
        import uuid
        room_name = request.form.get('room_name') or f"class-{uuid.uuid4().hex[:8]}"
        
        # Store meeting settings in session
        session['meeting_settings'] = {
            'class_name': class_name,
            'require_password': request.form.get('require_password') == 'on',
            'room_password': request.form.get('room_password', ''),
            'enable_waiting_room': request.form.get('enable_waiting_room') == 'on',
            'enable_recording': request.form.get('enable_recording') == 'on',
            'mute_on_join': request.form.get('mute_on_join') == 'on'
        }
        
        return redirect(url_for('video_room', room_name=room_name, role='teacher'))
    
    return render_template('teacher/video_class.html')

@app.route('/video_room/<room_name>')
def video_room(room_name):
    """Video chat room using Jitsi Meet"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    role = request.args.get('role', 'student')
    
    # Get meeting settings if available
    meeting_settings = session.get('meeting_settings', {})
    
    # Check password if required
    if meeting_settings.get('require_password') and role == 'student':
        provided_password = request.args.get('password', '')
        if provided_password != meeting_settings.get('room_password'):
            flash('Password required to join this meeting', 'error')
            return redirect(url_for('teacher_dashboard' if role == 'teacher' else 'student_dashboard'))
    
    return render_template('video_room.html', 
                         room_name=room_name, 
                         user=user,
                         role=role,
                         meeting_settings=meeting_settings)

@app.route('/teacher/analytics')
def teacher_analytics():
    """Class analytics and insights"""
    if 'user_id' not in session or session.get('role') != 'teacher':
        return redirect(url_for('login'))
    
    # Get class-wide statistics
    students = User.query.filter_by(role='student').all()
    all_progress = StudentProgress.query.all()
    
    # Calculate subject-wise mastery
    subject_stats = {}
    for progress in all_progress:
        subject_name = progress.concept.subject.name
        if subject_name not in subject_stats:
            subject_stats[subject_name] = {'total': 0, 'mastered': 0}
        subject_stats[subject_name]['total'] += 1
        if progress.mastery_achieved:
            subject_stats[subject_name]['mastered'] += 1
    
    # Calculate mastery percentages
    for subject in subject_stats:
        total = subject_stats[subject]['total']
        mastered = subject_stats[subject]['mastered']
        subject_stats[subject]['percentage'] = (mastered / max(total, 1)) * 100
    
    return render_template('teacher/analytics.html', 
                         students=students,
                         subject_stats=subject_stats)

@app.route('/api/teacher/analytics_data')
def api_teacher_analytics_data():
    """API endpoint for real-time teacher analytics data"""
    if 'user_id' not in session or session.get('role') != 'teacher':
        return jsonify({'error': 'Permission denied'}), 403
    
    # Get class-wide statistics
    students = User.query.filter_by(role='student').all()
    all_progress = StudentProgress.query.all()
    
    # Calculate subject-wise mastery
    subject_stats = {}
    for progress in all_progress:
        subject_name = progress.concept.subject.name
        if subject_name not in subject_stats:
            subject_stats[subject_name] = {'total': 0, 'mastered': 0}
        subject_stats[subject_name]['total'] += 1
        if progress.mastery_achieved:
            subject_stats[subject_name]['mastered'] += 1
    
    # Calculate mastery percentages
    for subject in subject_stats:
        total = subject_stats[subject]['total']
        mastered = subject_stats[subject]['mastered']
        subject_stats[subject]['percentage'] = (mastered / max(total, 1)) * 100
    
    # Calculate active students
    active_count = len([s for s in students if s.last_login and 
                       (datetime.utcnow() - s.last_login).days <= 7])
    
    return jsonify({
        'total_students': len(students),
        'active_students': active_count,
        'subject_count': len(subject_stats),
        'avg_mastery': sum(stats['percentage'] for stats in subject_stats.values()) / max(len(subject_stats), 1),
        'subject_stats': subject_stats
    })


@app.route('/api/teacher/at_risk_students')
def api_teacher_at_risk_students():
    """API: Identify students who may need attention based on mastery and activity."""
    if 'user_id' not in session or session.get('role') != 'teacher':
        return jsonify({'error': 'Permission denied'}), 403

    students = User.query.filter_by(role='student').all()
    at_risk = []

    for student in students:
        progress_records = StudentProgress.query.filter_by(student_id=student.id).all()
        if progress_records:
            avg_mastery = sum(p.mastery_probability for p in progress_records) / len(progress_records)
        else:
            avg_mastery = 0.0

        last_response = StudentResponse.query.filter_by(student_id=student.id).order_by(
            StudentResponse.timestamp.desc()
        ).first()

        if last_response:
            days_inactive = (datetime.utcnow() - last_response.timestamp).days
        else:
            days_inactive = None

        reasons = []
        if avg_mastery < 0.6 and progress_records:
            reasons.append(f'Low average mastery ({avg_mastery:.0%})')
        if days_inactive is None or days_inactive >= 3:
            reasons.append('Inactive for several days')

        if reasons:
            at_risk.append({
                'id': student.id,
                'name': f'{student.first_name} {student.last_name}',
                'avg_mastery': avg_mastery * 100,
                'days_inactive': days_inactive,
                'reasons': reasons
            })

    # Sort by severity: lowest mastery & longest inactivity first
    at_risk.sort(key=lambda s: (
        s['avg_mastery'],
        -1 if s['days_inactive'] is None else s['days_inactive']
    ))

    return jsonify({'at_risk': at_risk})

# Parent Routes
@app.route('/parent/dashboard')
def parent_dashboard():
    """Parent dashboard showing child's progress"""
    if 'user_id' not in session or session.get('role') != 'parent':
        return redirect(url_for('login'))
    
    # In a real system, parents would be linked to specific children
    # For demo, show all students
    children = User.query.filter_by(role='student').all()
    
    return render_template('parent/dashboard.html', children=children)

@app.route('/parent/child/<int:child_id>')
def parent_child_detail(child_id):
    """Detailed view of child's progress"""
    if 'user_id' not in session or session.get('role') != 'parent':
        return redirect(url_for('login'))
    
    child = User.query.get_or_404(child_id)
    dashboard_data = adaptive_engine.get_dashboard_data(child_id)
    
    return render_template('parent/child_detail.html', 
                         child=child,
                         data=dashboard_data)

# Admin Routes
@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard with system overview"""
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    # System statistics
    total_users = User.query.count()
    total_students = User.query.filter_by(role='student').count()
    total_teachers = User.query.filter_by(role='teacher').count()
    total_questions = Question.query.count()
    total_concepts = Concept.query.count()
    
    # Recent activity
    recent_users = User.query.order_by(User.created_at.desc()).limit(10).all()
    recent_sessions = LearningSession.query.order_by(
        LearningSession.start_time.desc()
    ).limit(10).all()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         total_students=total_students,
                         total_teachers=total_teachers,
                         total_questions=total_questions,
                         total_concepts=total_concepts,
                         recent_users=recent_users,
                         recent_sessions=recent_sessions)

@app.route('/admin/users')
def admin_users():
    """Admin user management"""
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@app.route('/admin/content')
def admin_content():
    """Admin content management"""
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    subjects = Subject.query.all()
    concepts = Concept.query.all()
    questions = Question.query.all()
    
    return render_template('admin/content.html',
                         subjects=subjects,
                         concepts=concepts,
                         questions=questions)

@app.route('/api/admin/dashboard_data')
def api_admin_dashboard_data():
    """API endpoint for admin dashboard data"""
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'error': 'Permission denied'}), 403
    
    # Get system statistics
    total_users = User.query.count()
    total_students = User.query.filter_by(role='student').count()
    total_teachers = User.query.filter_by(role='teacher').count()
    total_questions = Question.query.count()
    total_concepts = Concept.query.count()
    
    # Calculate user activity stats
    today = datetime.utcnow().date()
    week_ago = datetime.utcnow() - timedelta(days=7)
    
    user_stats = {
        'students': {
            'total': total_students,
            'today': User.query.filter_by(role='student').filter(
                User.last_login >= today
            ).count(),
            'week': User.query.filter_by(role='student').filter(
                User.last_login >= week_ago
            ).count()
        },
        'teachers': {
            'total': total_teachers,
            'today': User.query.filter_by(role='teacher').filter(
                User.last_login >= today
            ).count(),
            'week': User.query.filter_by(role='teacher').filter(
                User.last_login >= week_ago
            ).count()
        }
    }
    
    return jsonify({
        'total_users': total_users,
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_questions': total_questions,
        'total_concepts': total_concepts,
        'user_stats': user_stats
    })

@app.route('/api/admin/export_data', methods=['POST'])
def api_admin_export_data():
    """API endpoint to export system data"""
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'error': 'Permission denied'}), 403
    
    try:
        # Export basic system data
        export_data = {
            'users': User.query.count(),
            'questions': Question.query.count(),
            'concepts': Concept.query.count(),
            'subjects': Subject.query.count(),
            'export_date': datetime.utcnow().isoformat(),
            'system_version': '1.0.0'
        }
        
        from flask import make_response
        import json
        
        response = make_response(json.dumps(export_data, indent=2))
        response.headers['Content-Type'] = 'application/json'
        response.headers['Content-Disposition'] = 'attachment; filename=edumind_export.json'
        
        return response
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/backup_database', methods=['POST'])
def api_admin_backup_database():
    """API endpoint to backup database"""
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'error': 'Permission denied'}), 403
    
    try:
        # In a real system, this would create an actual database backup
        # For demo purposes, we'll just simulate it
        backup_info = {
            'backup_id': f"backup_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            'timestamp': datetime.utcnow().isoformat(),
            'size': '2.4 MB',
            'records': {
                'users': User.query.count(),
                'questions': Question.query.count(),
                'concepts': Concept.query.count(),
                'progress': StudentProgress.query.count()
            }
        }
        
        return jsonify({
            'success': True,
            'message': 'Database backup completed successfully',
            'backup_info': backup_info
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Explainable AI Routes
@app.route('/explainability')
def explainability():
    """Explainable AI dashboard"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    
    # Get recent AI decisions for this user
    explanations = ExplanationLog.query.filter_by(
        student_id=user_id
    ).order_by(ExplanationLog.timestamp.desc()).limit(20).all()
    
    return render_template('explainability.html', explanations=explanations)

# API Routes for AJAX requests
@app.route('/api/dashboard_data/<int:user_id>')
def api_dashboard_data(user_id):
    """API endpoint for dashboard data"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    # Check permission (users can only see their own data, teachers/parents/admins can see others)
    if session['user_id'] != user_id and session.get('role') not in ['teacher', 'parent', 'admin']:
        return jsonify({'error': 'Permission denied'}), 403
    
    data = adaptive_engine.get_dashboard_data(user_id, serialize=True)
    return jsonify(data)

# Chat Routes
@app.route('/api/chat/send', methods=['POST'])
def api_chat_send():
    """Send a chat message and get AI response"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.get_json()
    user_id = session['user_id']
    message = data.get('message', '').strip()
    session_id = data.get('session_id', f"chat_{user_id}")
    
    if not message:
        return jsonify({'error': 'Message cannot be empty'}), 400
    
    # Check if student is in assessment/test session
    user = User.query.get(user_id)
    if user.role == 'student':
        # Check for active assessment session
        active_session = LearningSession.query.filter_by(
            student_id=user_id,
            session_type='assessment'
        ).filter(LearningSession.end_time.is_(None)).first()
        
        if active_session:
            return jsonify({
                'error': 'Chat is disabled during test sessions',
                'disabled': True
            }), 403
    
    # Get conversation history (last 10 messages)
    recent_messages = ChatMessage.query.filter_by(
        user_id=user_id,
        session_id=session_id
    ).order_by(ChatMessage.timestamp.desc()).limit(10).all()
    
    # Build conversation history for model
    conversation_history = []
    for msg in reversed(recent_messages):
        conversation_history.append({"role": "user", "content": msg.message})
        conversation_history.append({"role": "assistant", "content": msg.response})
    
    # Get user context
    user_context = {
        'role': user.role,
        'name': f"{user.first_name} {user.last_name}",
        'email': user.email
    }
    
    # Get current subject if available
    if 'current_session_id' in session:
        current_session = LearningSession.query.get(session.get('current_session_id'))
        if current_session and current_session.subject_id:
            subject = Subject.query.get(current_session.subject_id)
            if subject:
                user_context['current_subject'] = subject.name
    
    # Generate AI response
    try:
        from llama_chat import llama_chat
        # Try to load model if not loaded (non-blocking)
        if not llama_chat.model_loaded:
            try:
                llama_chat.load_model()
            except Exception as load_error:
                print(f"LLaMA3 model not available, using fallback: {load_error}")
        
        response = llama_chat.generate_response(
            message,
            conversation_history=conversation_history,
            user_context=user_context
        )
    except Exception as e:
        # Fallback response
        import traceback
        print(f"Error in chat response generation: {e}")
        print(traceback.format_exc())
        response = "I apologize, but I'm having trouble processing your request right now. Please try again or rephrase your question."
    
    # Save chat message
    chat_message = ChatMessage(
        user_id=user_id,
        message=message,
        response=response,
        session_id=session_id
    )
    db.session.add(chat_message)
    db.session.commit()
    
    return jsonify({
        'response': response,
        'timestamp': chat_message.timestamp.isoformat(),
        'session_id': session_id
    })

@app.route('/api/chat/history')
def api_chat_history():
    """Get chat history for current user"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user_id = session['user_id']
    session_id = request.args.get('session_id', f"chat_{user_id}")
    limit = request.args.get('limit', 50, type=int)
    
    messages = ChatMessage.query.filter_by(
        user_id=user_id,
        session_id=session_id
    ).order_by(ChatMessage.timestamp.asc()).limit(limit).all()
    
    history = [{
        'id': msg.id,
        'message': msg.message,
        'response': msg.response,
        'timestamp': msg.timestamp.isoformat()
    } for msg in messages]
    
    return jsonify({'history': history})

@app.route('/api/chat/check_status')
def api_chat_check_status():
    """Check if chat is available (disabled during tests for students)"""
    if 'user_id' not in session:
        return jsonify({'available': False, 'reason': 'Not logged in'}), 401
    
    user_id = session['user_id']
    user = User.query.get(user_id)
    
    # Check if student is in assessment session
    if user.role == 'student':
        active_session = LearningSession.query.filter_by(
            student_id=user_id,
            session_type='assessment'
        ).filter(LearningSession.end_time.is_(None)).first()
        
        if active_session:
            return jsonify({
                'available': False,
                'reason': 'Chat is disabled during test sessions'
            })
    
    return jsonify({'available': True})

@app.route('/api/chat/clear', methods=['POST'])
def api_chat_clear():
    """Clear chat history for current user"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user_id = session['user_id']
    
    # Get session_id from JSON body if provided, otherwise use default
    try:
        data = request.get_json() if request.is_json else {}
        session_id = data.get('session_id', f"chat_{user_id}") if data else f"chat_{user_id}"
    except:
        session_id = f"chat_{user_id}"
    
    try:
        # Delete all chat messages for this user and session
        deleted_count = ChatMessage.query.filter_by(
            user_id=user_id,
            session_id=session_id
        ).delete()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Cleared {deleted_count} messages',
            'deleted_count': deleted_count
        })
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error clearing chat history: {e}")
        return jsonify({'error': 'Failed to clear chat history'}), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """500 error handler"""
    db.session.rollback()
    return render_template('errors/500.html'), 500

# Context processors (make data available to all templates)
@app.context_processor
def inject_user():
    """Make current user available to all templates"""
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        return dict(current_user=user)
    return dict(current_user=None)

@app.context_processor
def inject_navigation():
    """Make navigation data available to all templates"""
    navigation = {
        'student': [
            {'name': 'Dashboard', 'url': 'student_dashboard'},
            {'name': 'Subjects', 'url': 'student_subjects'},
            {'name': 'Explainability', 'url': 'explainability'}
        ],
        'teacher': [
            {'name': 'Dashboard', 'url': 'teacher_dashboard'},
            {'name': 'Analytics', 'url': 'teacher_analytics'},
            {'name': 'Create Topic', 'url': 'teacher_create_topic'},
            {'name': 'Create Question', 'url': 'teacher_create_question'},
            {'name': 'Video Class', 'url': 'teacher_video_class'}
        ],
        'parent': [
            {'name': 'Dashboard', 'url': 'parent_dashboard'}
        ],
        'admin': [
            {'name': 'Dashboard', 'url': 'admin_dashboard'},
            {'name': 'Users', 'url': 'admin_users'},
            {'name': 'Content', 'url': 'admin_content'}
        ]
    }
    return dict(navigation=navigation)
