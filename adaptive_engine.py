"""
Adaptive Learning Engine for EduMind AI Tutoring System

This module implements the core adaptive learning algorithms:
- Bayesian Knowledge Tracing (BKT) for mastery estimation
- Item Response Theory (IRT) for question selection
- Spaced repetition for review scheduling
- Intelligent hint generation
"""

import math
import random
from datetime import datetime, timedelta
from models import *
import json

class AdaptiveEngine:
    """
    Main adaptive learning engine that orchestrates all AI decisions
    """
    
    def __init__(self):
        self.mastery_threshold = 0.95  # Mastery probability threshold
        self.review_threshold = 0.7    # When to schedule review
        self.difficulty_adjustment_rate = 0.1
        
    def select_next_question(self, student_id, concept_id, difficulty_target=None):
        """
        Select the most appropriate next question using IRT and student ability
        
        Args:
            student_id: ID of the student
            concept_id: ID of the concept being practiced
            difficulty_target: Target difficulty (0-1), if None, adapts to student
            
        Returns:
            Question object or None if no suitable question found
        """
        from models import db
        
        # Get student's current mastery level for this concept
        progress = StudentProgress.query.filter_by(
            student_id=student_id, 
            concept_id=concept_id
        ).first()
        
        if not progress:
            # Create new progress record
            progress = StudentProgress(
                student_id=student_id,
                concept_id=concept_id,
                mastery_probability=0.1
            )
            db.session.add(progress)
            db.session.commit()
        
        # Get available questions for this concept
        questions = Question.query.filter_by(concept_id=concept_id).all()
        
        if not questions:
            return None
        
        # Calculate target difficulty based on student ability
        if difficulty_target is None:
            # Use student's mastery probability as ability estimate
            student_ability = self._mastery_to_ability(progress.mastery_probability)
            difficulty_target = student_ability
        
        # Score each question using IRT
        best_question = None
        best_score = float('-inf')
        all_questions_scored = []
        
        for question in questions:
            # Check if student has answered this question recently
            recent_response = StudentResponse.query.filter_by(
                student_id=student_id,
                question_id=question.id
            ).filter(
                StudentResponse.timestamp > datetime.utcnow() - timedelta(hours=24)
            ).first()
            
            if recent_response:
                # Still score it but with lower priority
                priority_penalty = 0.5
            else:
                priority_penalty = 1.0
            
            # Calculate information gain using IRT
            info_gain = self._calculate_information_gain(
                difficulty_target, question.difficulty, question.discrimination
            )
            
            # Add randomness to prevent always selecting the same question
            score = info_gain * priority_penalty + random.uniform(0, 0.1)
            all_questions_scored.append((question, score))
            
            if score > best_score:
                best_score = score
                best_question = question
        
        # If no question was selected (all were recent), return the best one anyway
        if best_question is None and all_questions_scored:
            # Sort by score and return the best
            all_questions_scored.sort(key=lambda x: x[1], reverse=True)
            best_question = all_questions_scored[0][0]
        
        return best_question
    
    def _mastery_to_ability(self, mastery_prob):
        """Convert mastery probability to IRT ability parameter"""
        # Logit transformation
        if mastery_prob >= 0.999:
            mastery_prob = 0.999
        elif mastery_prob <= 0.001:
            mastery_prob = 0.001
        
        return math.log(mastery_prob / (1 - mastery_prob))
    
    def _calculate_information_gain(self, ability, difficulty, discrimination):
        """
        Calculate expected information gain using IRT
        
        Args:
            ability: Student ability parameter
            difficulty: Question difficulty parameter
            discrimination: Question discrimination parameter
            
        Returns:
            Information gain value
        """
        # Calculate probability of correct response using IRT 2PL model
        prob_correct = 1 / (1 + math.exp(-discrimination * (ability - difficulty)))
        
        # Information function (Fisher information)
        info = discrimination**2 * prob_correct * (1 - prob_correct)
        
        return info
    
    def generate_hint(self, student_id, question_id, hint_level=1):
        """
        Generate progressive hints for a question
        
        Args:
            student_id: ID of the student
            question_id: ID of the question
            hint_level: Level of hint (1=gentle, 2=moderate, 3=direct)
            
        Returns:
            Dictionary with hint text and explanation
        """
        from models import db
        
        question = Question.query.get(question_id)
        if not question:
            return {"hint": "Question not found", "explanation": ""}
        
        # Get predefined hints
        hints = question.get_hints()
        
        if not hints:
            # Generate generic hints based on question type
            hints = self._generate_generic_hints(question)
        
        # Select appropriate hint level
        hint_index = min(hint_level - 1, len(hints) - 1)
        hint_text = hints[hint_index] if hints else "Try to think about what the question is asking."
        
        # Log the hint decision for explainability
        explanation = self._explain_hint_selection(student_id, question_id, hint_level)
        
        return {
            "hint": hint_text,
            "explanation": explanation,
            "level": hint_level
        }
    
    def _generate_generic_hints(self, question):
        """Generate generic hints based on question type and content"""
        hints = []
        
        if question.question_type == 'multiple_choice':
            hints = [
                "Read the question carefully and eliminate obviously wrong answers.",
                "Look for keywords in the question that might help you choose the right answer.",
                f"The correct answer is one of these options. Think about what makes sense in context."
            ]
        elif question.question_type == 'fill_blank':
            hints = [
                "Think about what type of word or concept would fit in the blank.",
                "Consider the context of the sentence or problem.",
                "What have you learned recently that might apply here?"
            ]
        else:
            hints = [
                "Break down the problem into smaller parts.",
                "What information are you given? What are you asked to find?",
                "Try working backwards from what you want to find."
            ]
        
        return hints
    
    def _explain_hint_selection(self, student_id, question_id, hint_level):
        """Generate explanation for why this hint was selected"""
        from models import db
        
        progress = StudentProgress.query.filter_by(
            student_id=student_id
        ).join(
            Question, StudentProgress.concept_id == Question.concept_id
        ).filter(
            Question.id == question_id
        ).first()
        
        if progress:
            mastery = progress.mastery_probability
            if mastery < 0.3:
                reason = f"Since you're still learning this concept (confidence: {mastery:.0%}), I'm providing a detailed hint to guide you."
            elif mastery < 0.7:
                reason = f"With moderate understanding (confidence: {mastery:.0%}), this hint should help without giving too much away."
            else:
                reason = f"Given your good understanding (confidence: {mastery:.0%}), this gentle hint should be enough."
        else:
            reason = "This is your first attempt at this concept, so I'm providing appropriate guidance."
        
        # Log for explainability
        log_entry = ExplanationLog(
            student_id=student_id,
            decision_type='hint_selection',
            decision_context=json.dumps({
                'question_id': question_id,
                'hint_level': hint_level,
                'mastery_probability': progress.mastery_probability if progress else 0.1
            }),
            decision_reasoning=reason,
            confidence_score=0.8
        )
        db.session.add(log_entry)
        db.session.commit()
        
        return reason
    
    def update_student_model(self, student_id, question_id, is_correct, time_taken, hints_used):
        """
        Update student model after a response using BKT
        
        Args:
            student_id: ID of the student
            question_id: ID of the question
            is_correct: Whether the response was correct
            time_taken: Time taken in seconds
            hints_used: Number of hints used
        """
        from models import db
        
        question = Question.query.get(question_id)
        if not question:
            return
        
        # Get or create student progress for this concept
        progress = StudentProgress.query.filter_by(
            student_id=student_id,
            concept_id=question.concept_id
        ).first()
        
        if not progress:
            progress = StudentProgress(
                student_id=student_id,
                concept_id=question.concept_id
            )
            db.session.add(progress)
        
        # Adjust correctness based on hints used (penalize heavy hint usage)
        adjusted_correctness = is_correct
        if is_correct and hints_used > 0:
            # Reduce "correctness" if many hints were used
            hint_penalty = min(0.3 * hints_used, 0.8)  # Max 80% penalty
            if hint_penalty >= 0.5:
                adjusted_correctness = False
            else:
                adjusted_correctness = True
        
        # Update BKT model
        progress.update_mastery(adjusted_correctness)
        
        # Check for achievements
        self._check_achievements(student_id, progress)
        
        # Log the decision for explainability (before commit)
        self._log_mastery_update(student_id, question_id, is_correct, progress.mastery_probability)
        
        db.session.commit()
    
    def _check_achievements(self, student_id, progress):
        """Check if student has earned any new achievements"""
        from models import db
        
        # First correct answer achievement
        if progress.correct_count == 1:
            self._award_achievement(student_id, "first_correct", "First Success!")
        
        # Mastery achievement
        if progress.mastery_achieved:
            self._award_achievement(student_id, "concept_mastery", f"Mastered {progress.concept.name}!")
        
        # Streak achievements
        if progress.streak_count == 5:
            self._award_achievement(student_id, "streak_5", "5 in a Row!")
        elif progress.streak_count == 10:
            self._award_achievement(student_id, "streak_10", "Perfect 10!")
    
    def _award_achievement(self, student_id, achievement_type, name):
        """Award an achievement to a student"""
        from models import db
        
        # Check if achievement already exists
        existing = Achievement.query.filter_by(name=name).first()
        if not existing:
            achievement = Achievement(
                name=name,
                description=f"Achievement for {achievement_type}",
                badge_icon="fas fa-trophy",
                badge_color="#ffd700"
            )
            db.session.add(achievement)
            db.session.flush()  # Get the ID
        else:
            achievement = existing
        
        # Check if student already has this achievement
        student_achievement = StudentAchievement.query.filter_by(
            student_id=student_id,
            achievement_id=achievement.id
        ).first()
        
        if not student_achievement:
            student_achievement = StudentAchievement(
                student_id=student_id,
                achievement_id=achievement.id
            )
            db.session.add(student_achievement)
    
    def _log_mastery_update(self, student_id, question_id, is_correct, new_mastery):
        """Log mastery update decision for explainability"""
        from models import db
        
        explanation = f"Updated mastery to {new_mastery:.1%} based on {'correct' if is_correct else 'incorrect'} response using Bayesian Knowledge Tracing."
        
        log_entry = ExplanationLog(
            student_id=student_id,
            decision_type='mastery_update',
            decision_context=json.dumps({
                'question_id': question_id,
                'is_correct': is_correct,
                'new_mastery': new_mastery
            }),
            decision_reasoning=explanation,
            confidence_score=0.9
        )
        db.session.add(log_entry)
    
    def get_learning_path(self, student_id, subject_id):
        """
        Generate personalized learning path based on prerequisites and mastery
        
        Args:
            student_id: ID of the student
            subject_id: ID of the subject
            
        Returns:
            List of concepts in recommended order
        """
        from models import db
        
        # Get all concepts in the subject
        concepts = Concept.query.filter_by(subject_id=subject_id).all()
        
        # Get student's progress on all concepts
        progress_dict = {}
        for progress in StudentProgress.query.filter_by(student_id=student_id):
            progress_dict[progress.concept_id] = progress
        
        # Sort concepts by prerequisites and mastery
        learning_path = []
        available_concepts = set(concept.id for concept in concepts)
        mastered_concepts = set()
        
        # Add concepts that are already mastered
        for concept in concepts:
            if concept.id in progress_dict and progress_dict[concept.id].mastery_achieved:
                mastered_concepts.add(concept.id)
        
        # Build learning path
        while available_concepts:
            # Find concepts with satisfied prerequisites
            ready_concepts = []
            
            for concept in concepts:
                if concept.id not in available_concepts:
                    continue
                
                prerequisites = concept.get_prerequisites()
                if not prerequisites or all(prereq in mastered_concepts for prereq in prerequisites):
                    ready_concepts.append(concept)
            
            if not ready_concepts:
                # No more concepts with satisfied prerequisites - add remaining concepts
                # This handles cases where prerequisites might be circular or missing
                remaining = [c for c in concepts if c.id in available_concepts]
                if remaining:
                    # Sort by difficulty level and add them
                    remaining.sort(key=lambda c: c.difficulty_level)
                    for concept in remaining:
                        learning_path.append(concept)
                        available_concepts.remove(concept.id)
                        if concept.id in progress_dict and progress_dict[concept.id].mastery_achieved:
                            mastered_concepts.add(concept.id)
                break
            
            # Sort by current mastery level (lowest first), then by difficulty
            ready_concepts.sort(key=lambda c: (
                progress_dict.get(c.id, type('obj', (object,), {'mastery_probability': 0})).mastery_probability,
                c.difficulty_level
            ))
            
            # Add the concept with lowest mastery
            next_concept = ready_concepts[0]
            learning_path.append(next_concept)
            available_concepts.remove(next_concept.id)
            
            # If this concept is mastered, add it to mastered set
            if next_concept.id in progress_dict and progress_dict[next_concept.id].mastery_achieved:
                mastered_concepts.add(next_concept.id)
        
        # If learning path is still empty, return all concepts sorted by difficulty
        if not learning_path and concepts:
            learning_path = sorted(concepts, key=lambda c: c.difficulty_level)
        
        return learning_path
    
    def should_review_concept(self, student_id, concept_id):
        """
        Determine if a concept needs review using spaced repetition
        
        Args:
            student_id: ID of the student
            concept_id: ID of the concept
            
        Returns:
            Boolean indicating if review is needed
        """
        from models import db
        
        progress = StudentProgress.query.filter_by(
            student_id=student_id,
            concept_id=concept_id
        ).first()
        
        if not progress or not progress.mastery_achieved:
            return False  # Not mastered yet
        
        # Calculate time since mastery
        if not progress.mastery_date:
            return False
        
        days_since_mastery = (datetime.utcnow() - progress.mastery_date).days
        
        # Spaced repetition intervals: 1, 3, 7, 14, 30 days
        review_intervals = [1, 3, 7, 14, 30]
        
        # Find appropriate interval based on review count
        last_session = LearningSession.query.filter_by(
            student_id=student_id
        ).filter(
            LearningSession.concepts_practiced.contains(str(concept_id))
        ).order_by(LearningSession.start_time.desc()).first()
        
        if last_session:
            days_since_review = (datetime.utcnow() - last_session.start_time).days
            # Use exponential backoff for review intervals
            interval_index = min(len(review_intervals) - 1, progress.correct_count // 5)
            return days_since_review >= review_intervals[interval_index]
        
        return days_since_mastery >= review_intervals[0]
    
    def get_dashboard_data(self, student_id, serialize=False):
        """
        Generate comprehensive dashboard data for a student
        
        Args:
            student_id: ID of the student
            
        Returns:
            Dictionary with dashboard analytics
        """
        from models import db
        
        # Get student progress across all concepts
        progress_records = StudentProgress.query.filter_by(student_id=student_id).all()
        
        # Calculate overall statistics
        total_concepts = len(progress_records)
        mastered_concepts = sum(1 for p in progress_records if p.mastery_achieved)
        avg_mastery = sum(p.mastery_probability for p in progress_records) / max(total_concepts, 1)
        
        # Get recent sessions
        recent_sessions = LearningSession.query.filter_by(
            student_id=student_id
        ).order_by(LearningSession.start_time.desc()).limit(10).all()
        
        # Calculate weekly progress
        week_ago = datetime.utcnow() - timedelta(days=7)
        weekly_sessions = LearningSession.query.filter_by(
            student_id=student_id
        ).filter(LearningSession.start_time >= week_ago).all()
        
        weekly_questions = sum(s.questions_attempted for s in weekly_sessions)
        weekly_correct = sum(s.questions_correct for s in weekly_sessions)
        weekly_time = sum(s.get_duration_minutes() for s in weekly_sessions)
        
        # Get achievements
        achievement_entries = StudentAchievement.query.filter_by(student_id=student_id).all()
        
        # Get concepts needing review
        review_concepts = []
        for progress in progress_records:
            if self.should_review_concept(student_id, progress.concept_id):
                review_concepts.append(progress.concept)
        
        # Prepare chart data
        mastery_by_subject = {}
        for progress in progress_records:
            subject_name = progress.concept.subject.name
            if subject_name not in mastery_by_subject:
                mastery_by_subject[subject_name] = []
            mastery_by_subject[subject_name].append(progress.mastery_probability)
        
        # Average mastery by subject
        subject_averages = {
            subject: sum(masteries) / len(masteries)
            for subject, masteries in mastery_by_subject.items()
        }
        
        # Serialize data for JSON responses
        base_data = {
            'overall_stats': {
                'total_concepts': total_concepts,
                'mastered_concepts': mastered_concepts,
                'mastery_percentage': (mastered_concepts / max(total_concepts, 1)) * 100,
                'average_mastery': avg_mastery * 100
            },
            'weekly_stats': {
                'questions_attempted': weekly_questions,
                'questions_correct': weekly_correct,
                'accuracy_percentage': (weekly_correct / max(weekly_questions, 1)) * 100,
                'time_spent_minutes': weekly_time
            },
            'subject_mastery': subject_averages,
            'recent_sessions': recent_sessions,
            'achievements': achievement_entries,
            'review_concepts': review_concepts,
            'progress_records': progress_records
        }
        
        if not serialize:
            return base_data
        
        recent_sessions_data = [{
            'id': session.id,
            'subject_id': session.subject_id,
            'subject_name': session.subject.name if session.subject else None,
            'start_time': session.start_time.isoformat() if session.start_time else None,
            'end_time': session.end_time.isoformat() if session.end_time else None,
            'questions_attempted': session.questions_attempted,
            'questions_correct': session.questions_correct,
            'hints_used': session.hints_used,
            'session_type': session.session_type,
            'duration_minutes': session.get_duration_minutes(),
            'accuracy': session.calculate_accuracy()
        } for session in recent_sessions]
        
        achievements_data = [{
            'id': entry.achievement.id if entry.achievement else entry.id,
            'title': entry.achievement.name if entry.achievement else None,
            'description': entry.achievement.description if entry.achievement else '',
            'earned_date': entry.earned_date.isoformat() if entry.earned_date else None,
            'badge_icon': entry.achievement.badge_icon if entry.achievement else None,
            'badge_color': entry.achievement.badge_color if entry.achievement else None,
            'points': entry.achievement.points if entry.achievement else 0
        } for entry in achievement_entries]
        
        review_concepts_data = [{
            'id': concept.id,
            'name': concept.name,
            'subject_id': concept.subject_id,
            'subject_name': concept.subject.name if concept.subject else None,
            'difficulty_level': concept.difficulty_level
        } for concept in review_concepts]
        
        progress_records_data = [{
            'concept_id': progress.concept_id,
            'concept_name': progress.concept.name,
            'subject_name': progress.concept.subject.name,
            'mastery_probability': progress.mastery_probability,
            'mastery_achieved': progress.mastery_achieved,
            'last_updated': progress.last_updated.isoformat() if progress.last_updated else None,
            'streak_count': progress.streak_count,
            'attempts_count': progress.attempts_count
        } for progress in progress_records]
        
        return {
            'overall_stats': base_data['overall_stats'],
            'weekly_stats': base_data['weekly_stats'],
            'subject_mastery': subject_averages,
            'recent_sessions': recent_sessions_data,
            'achievements': achievements_data,
            'review_concepts': review_concepts_data,
            'progress_records': progress_records_data
        }
