"""
Script to update questions for Arithmetic Progression, Geometric Progression, and Trigonometry
This script will replace existing questions with the comprehensive 50+ question sets
"""

from app import app
from models import db, Concept, Question
from cisce_question_bank import get_arithmetic_progression_questions, get_geometric_progression_questions, get_trigonometry_questions
import random

def update_cisce_questions():
    """Update questions for CISCE curriculum topics"""
    
    with app.app_context():
        # Find the concepts
        ap_concept = Concept.query.filter_by(name='Arithmetic Progression').first()
        gp_concept = Concept.query.filter_by(name='Geometric Progression').first()
        trig_concept = Concept.query.filter_by(name='Trigonometry Basics').first()
        
        concepts_to_update = [
            (ap_concept, get_arithmetic_progression_questions(), 'Arithmetic Progression'),
            (gp_concept, get_geometric_progression_questions(), 'Geometric Progression'),
            (trig_concept, get_trigonometry_questions(), 'Trigonometry Basics')
        ]
        
        for concept, questions_list, concept_name in concepts_to_update:
            if not concept:
                print(f"⚠️  Concept '{concept_name}' not found in database. Skipping...")
                continue
            
            print(f"\n📚 Updating questions for: {concept_name}")
            
            # Delete existing questions for this concept
            existing_questions = Question.query.filter_by(concept_id=concept.id).all()
            count_deleted = len(existing_questions)
            for q in existing_questions:
                db.session.delete(q)
            print(f"   Deleted {count_deleted} existing questions")
            
            # Add new questions
            count_added = 0
            for q_data in questions_list:
                try:
                    question = Question(
                        concept_id=concept.id,
                        question_text=q_data['text'],
                        question_type=q_data['type'],
                        explanation=q_data.get('explanation', ''),
                        difficulty=random.uniform(0.3, 0.8),
                        discrimination=random.uniform(0.8, 2.0)
                    )
                    
                    # Handle correct answer(s) - supports both MCQ and MSQ
                    if q_data['type'] == 'multiple_select':
                        question.set_correct_answers(q_data['correct'])
                    else:
                        question.set_correct_answers(q_data['correct'])
                    
                    if 'options' in q_data:
                        question.set_options(q_data['options'])
                    
                    if 'hints' in q_data:
                        question.set_hints(q_data['hints'])
                    
                    db.session.add(question)
                    count_added += 1
                except Exception as e:
                    print(f"   ⚠️  Error adding question: {e}")
                    continue
            
            print(f"   ✅ Added {count_added} new questions")
        
        # Commit all changes
        db.session.commit()
        print("\n✅ All questions updated successfully!")
        
        # Print summary
        print("\n📊 Summary:")
        for concept, _, concept_name in concepts_to_update:
            if concept:
                count = Question.query.filter_by(concept_id=concept.id).count()
                print(f"   {concept_name}: {count} questions")

if __name__ == '__main__':
    print("🔄 Updating CISCE curriculum questions...")
    print("=" * 50)
    update_cisce_questions()
    print("=" * 50)
    print("✨ Done! You can now restart the application.")

