"""
Sample Data Generator for EduMind AI Tutoring System

This file creates realistic demo data for immediate testing:
- Demo user accounts for all roles
- Sample subjects, concepts, and questions
- Simulated student progress and learning sessions
"""

from models import *
from datetime import datetime, timedelta
import random
import json
from cisce_question_bank import get_arithmetic_progression_questions, get_geometric_progression_questions, get_trigonometry_questions

def initialize_sample_data(db):
    """Initialize the database with comprehensive sample data"""
    
    print("Initializing sample data...")
    
    # Create demo users
    create_demo_users(db)
    
    # Create subjects and concepts
    create_subjects_and_concepts(db)
    
    # Create questions with hints
    create_sample_questions(db)
    
    # Create achievements
    create_achievements(db)
    
    # Simulate student progress
    simulate_student_progress(db)
    
    # Create learning sessions
    create_learning_sessions(db)
    
    print("Sample data initialized successfully!")

def create_demo_users(db):
    """Create demo user accounts for all roles"""
    
    users = [
        # Students
        {
            'username': 'student1',
            'email': 'student1@demo.com',
            'password': 'password',
            'first_name': 'Aarav',
            'last_name': 'Sharma',
            'role': 'student'
        },
        {
            'username': 'student2',
            'email': 'student2@demo.com',
            'password': 'password',
            'first_name': 'Diya',
            'last_name': 'Patel',
            'role': 'student'
        },
        {
            'username': 'student3',
            'email': 'student3@demo.com',
            'password': 'password',
            'first_name': 'Kabir',
            'last_name': 'Iyer',
            'role': 'student'
        },
        # Teachers
        {
            'username': 'teacher1',
            'email': 'teacher1@demo.com',
            'password': 'password',
            'first_name': 'Prof. Meera',
            'last_name': 'Rao',
            'role': 'teacher'
        },
        {
            'username': 'teacher2',
            'email': 'teacher2@demo.com',
            'password': 'password',
            'first_name': 'Mr. Arjun',
            'last_name': 'Verma',
            'role': 'teacher'
        },
        # Parents
        {
            'username': 'parent1',
            'email': 'parent1@demo.com',
            'password': 'password',
            'first_name': 'Neha',
            'last_name': 'Sharma',
            'role': 'parent'
        },
        {
            'username': 'parent2',
            'email': 'parent2@demo.com',
            'password': 'password',
            'first_name': 'Rahul',
            'last_name': 'Patel',
            'role': 'parent'
        },
        # Admin
        {
            'username': 'admin',
            'email': 'admin@demo.com',
            'password': 'password',
            'first_name': 'System',
            'last_name': 'Administrator',
            'role': 'admin'
        }
    ]
    
    for user_data in users:
        user = User(
            username=user_data['username'],
            email=user_data['email'],
            first_name=user_data['first_name'],
            last_name=user_data['last_name'],
            role=user_data['role'],
            last_login=datetime.utcnow() - timedelta(days=random.randint(0, 30))
        )
        user.set_password(user_data['password'])
        db.session.add(user)
    
    db.session.commit()
    print("Created demo users")

def create_subjects_and_concepts(db):
    """Create subjects with hierarchical concepts"""
    
    subjects_data = [
        {
            'name': 'Mathematics',
            'description': 'Elementary mathematics concepts',
            'color': '#007bff',
            'concepts': [
                {
                    'name': 'Number Recognition',
                    'description': 'Recognizing and naming numbers 1-100',
                    'difficulty_level': 1,
                    'prerequisites': [],
                    'learning_objectives': 'Students will be able to recognize and name numbers from 1 to 100'
                },
                {
                    'name': 'Basic Addition',
                    'description': 'Adding single-digit numbers',
                    'difficulty_level': 2,
                    'prerequisites': ['Number Recognition'],
                    'learning_objectives': 'Students will be able to add single-digit numbers accurately'
                },
                {
                    'name': 'Basic Subtraction',
                    'description': 'Subtracting single-digit numbers',
                    'difficulty_level': 2,
                    'prerequisites': ['Number Recognition'],
                    'learning_objectives': 'Students will be able to subtract single-digit numbers accurately'
                },
                {
                    'name': 'Two-Digit Addition',
                    'description': 'Adding two-digit numbers with and without carrying',
                    'difficulty_level': 3,
                    'prerequisites': ['Basic Addition'],
                    'learning_objectives': 'Students will be able to add two-digit numbers with regrouping'
                },
                {
                    'name': 'Multiplication Tables',
                    'description': 'Memorizing multiplication facts 1-12',
                    'difficulty_level': 3,
                    'prerequisites': ['Basic Addition'],
                    'learning_objectives': 'Students will memorize multiplication facts through 12x12'
                },
                {
                    'name': 'Fractions Basics',
                    'description': 'Understanding fractions as parts of a whole',
                    'difficulty_level': 4,
                    'prerequisites': ['Two-Digit Addition', 'Multiplication Tables'],
                    'learning_objectives': 'Students will understand fractions and be able to identify equivalent fractions'
                }
            ]
        },
        {
            'name': 'Science',
            'description': 'Elementary science concepts',
            'color': '#28a745',
            'concepts': [
                {
                    'name': 'Living vs Non-Living',
                    'description': 'Distinguishing between living and non-living things',
                    'difficulty_level': 1,
                    'prerequisites': [],
                    'learning_objectives': 'Students will classify objects as living or non-living'
                },
                {
                    'name': 'Animal Habitats',
                    'description': 'Understanding where different animals live',
                    'difficulty_level': 2,
                    'prerequisites': ['Living vs Non-Living'],
                    'learning_objectives': 'Students will identify appropriate habitats for various animals'
                },
                {
                    'name': 'Plant Parts',
                    'description': 'Identifying parts of plants and their functions',
                    'difficulty_level': 2,
                    'prerequisites': ['Living vs Non-Living'],
                    'learning_objectives': 'Students will identify and describe the functions of plant parts'
                },
                {
                    'name': 'Weather Patterns',
                    'description': 'Understanding different types of weather',
                    'difficulty_level': 2,
                    'prerequisites': [],
                    'learning_objectives': 'Students will describe different weather conditions and patterns'
                },
                {
                    'name': 'Simple Machines',
                    'description': 'Understanding basic machines like levers and pulleys',
                    'difficulty_level': 3,
                    'prerequisites': ['Weather Patterns'],
                    'learning_objectives': 'Students will identify and explain how simple machines work'
                }
            ]
        },
        {
            'name': 'English Language Arts',
            'description': 'Reading, writing, and language skills',
            'color': '#dc3545',
            'concepts': [
                {
                    'name': 'Letter Recognition',
                    'description': 'Recognizing uppercase and lowercase letters',
                    'difficulty_level': 1,
                    'prerequisites': [],
                    'learning_objectives': 'Students will recognize all letters of the alphabet'
                },
                {
                    'name': 'Phonics Basics',
                    'description': 'Understanding letter-sound relationships',
                    'difficulty_level': 2,
                    'prerequisites': ['Letter Recognition'],
                    'learning_objectives': 'Students will connect letters with their corresponding sounds'
                },
                {
                    'name': 'Sight Words',
                    'description': 'Recognizing common high-frequency words',
                    'difficulty_level': 2,
                    'prerequisites': ['Letter Recognition'],
                    'learning_objectives': 'Students will recognize 100 high-frequency sight words'
                },
                {
                    'name': 'Reading Comprehension',
                    'description': 'Understanding what is read',
                    'difficulty_level': 3,
                    'prerequisites': ['Phonics Basics', 'Sight Words'],
                    'learning_objectives': 'Students will demonstrate understanding of grade-level texts'
                },
                {
                    'name': 'Sentence Structure',
                    'description': 'Understanding basic sentence construction',
                    'difficulty_level': 3,
                    'prerequisites': ['Sight Words'],
                    'learning_objectives': 'Students will write complete sentences with proper structure'
                }
            ]
        },
        {
            'name': '10th Grade Mathematics (CISCE)',
            'description': 'Advanced mathematics concepts for 10th grade CISCE curriculum',
            'color': '#6f42c1',
            'concepts': [
                {
                    'name': 'Arithmetic Progression',
                    'description': 'Understanding sequences with constant differences',
                    'difficulty_level': 4,
                    'prerequisites': ['Two-Digit Addition', 'Multiplication Tables'],
                    'learning_objectives': 'Students will understand arithmetic progressions, find nth terms, and calculate sums'
                },
                {
                    'name': 'Geometric Progression',
                    'description': 'Understanding sequences with constant ratios',
                    'difficulty_level': 5,
                    'prerequisites': ['Arithmetic Progression'],
                    'learning_objectives': 'Students will understand geometric progressions, find nth terms, and calculate sums'
                },
                {
                    'name': 'Trigonometry Basics',
                    'description': 'Introduction to trigonometric ratios and functions',
                    'difficulty_level': 5,
                    'prerequisites': ['Fractions Basics'],
                    'learning_objectives': 'Students will understand sine, cosine, tangent ratios and solve basic trigonometric problems'
                },
                {
                    'name': 'Trigonometric Identities',
                    'description': 'Fundamental trigonometric identities and their applications',
                    'difficulty_level': 6,
                    'prerequisites': ['Trigonometry Basics'],
                    'learning_objectives': 'Students will learn and apply fundamental trigonometric identities'
                },
                {
                    'name': 'Heights and Distances',
                    'description': 'Applications of trigonometry in real-world problems',
                    'difficulty_level': 6,
                    'prerequisites': ['Trigonometric Identities'],
                    'learning_objectives': 'Students will solve problems involving heights and distances using trigonometry'
                }
            ]
        }
    ]
    
    concept_id_map = {}  # To track concept IDs for prerequisites
    
    for subject_data in subjects_data:
        # Create subject
        subject = Subject(
            name=subject_data['name'],
            description=subject_data['description'],
            color=subject_data['color']
        )
        db.session.add(subject)
        db.session.flush()  # Get the ID
        
        # Create concepts for this subject
        for concept_data in subject_data['concepts']:
            concept = Concept(
                name=concept_data['name'],
                description=concept_data['description'],
                subject_id=subject.id,
                difficulty_level=concept_data['difficulty_level'],
                learning_objectives=concept_data['learning_objectives']
            )
            db.session.add(concept)
            db.session.flush()  # Get the ID
            
            # Store concept ID for prerequisite mapping
            concept_id_map[concept_data['name']] = concept.id
    
    # Set up prerequisites after all concepts are created
    for subject_data in subjects_data:
        for concept_data in subject_data['concepts']:
            if concept_data['prerequisites']:
                concept_name = concept_data['name']
                concept = Concept.query.get(concept_id_map[concept_name])
                prerequisite_ids = [concept_id_map[prereq] for prereq in concept_data['prerequisites']]
                concept.set_prerequisites(prerequisite_ids)
    
    db.session.commit()
    print("Created subjects and concepts")

def create_sample_questions(db):
    """Create sample questions with progressive hints"""
    
    # Get all concepts
    concepts = Concept.query.all()
    
    questions_data = {
        'Number Recognition': [
            {
                'text': 'What number comes after 15?',
                'type': 'multiple_choice',
                'options': ['14', '16', '17', '18'],
                'correct': '16',
                'hints': [
                    'Think about counting: 13, 14, 15, ?',
                    'When counting up, we add 1 to get the next number',
                    'If we have 15, adding 1 gives us 16'
                ],
                'explanation': 'When counting in order, 16 comes right after 15.'
            },
            {
                'text': 'Which number is bigger: 23 or 32?',
                'type': 'multiple_choice',
                'options': ['23', '32', 'They are the same', 'Cannot tell'],
                'correct': '32',
                'hints': [
                    'Look at the first digit of each number',
                    'Compare 2 (from 23) with 3 (from 32)',
                    '3 is bigger than 2, so 32 is bigger than 23'
                ],
                'explanation': '32 is bigger because 3 tens is more than 2 tens.'
            },
            {
                'text': 'What number comes before 50?',
                'type': 'multiple_choice',
                'options': ['48', '49', '51', '52'],
                'correct': '49',
                'hints': [
                    'Think about counting backwards from 50',
                    'When counting down, we subtract 1',
                    '50 - 1 = 49'
                ],
                'explanation': 'When counting backwards, 49 comes right before 50.'
            }
        ],
        'Basic Addition': [
            {
                'text': 'What is 7 + 5?',
                'type': 'multiple_choice',
                'options': ['11', '12', '13', '14'],
                'correct': '12',
                'hints': [
                    'Try counting on your fingers or using objects',
                    'Start with 7 and count up 5 more: 8, 9, 10, 11, 12',
                    '7 + 5 = 12'
                ],
                'explanation': 'When we add 7 + 5, we get 12. You can count up from 7 five times.'
            },
            {
                'text': 'If you have 4 apples and get 6 more, how many do you have?',
                'type': 'multiple_choice',
                'options': ['9', '10', '11', '12'],
                'correct': '10',
                'hints': [
                    'This is an addition problem: 4 + 6',
                    'You can count: 4 apples, then 6 more makes 5, 6, 7, 8, 9, 10',
                    '4 + 6 = 10 apples'
                ],
                'explanation': 'Adding 4 + 6 = 10. You would have 10 apples in total.'
            },
            {
                'text': 'What is 3 + 8?',
                'type': 'multiple_choice',
                'options': ['10', '11', '12', '13'],
                'correct': '11',
                'hints': [
                    'Start with the bigger number: 8',
                    'Count up 3 more: 9, 10, 11',
                    '3 + 8 = 11'
                ],
                'explanation': 'Adding 3 + 8 equals 11.'
            }
        ],
        'Basic Subtraction': [
            {
                'text': 'What is 9 - 4?',
                'type': 'multiple_choice',
                'options': ['4', '5', '6', '7'],
                'correct': '5',
                'hints': [
                    'Start with 9 and count backwards 4 times',
                    '9, 8, 7, 6, 5',
                    '9 - 4 = 5'
                ],
                'explanation': 'When we subtract 4 from 9, we get 5.'
            },
            {
                'text': 'If you have 8 cookies and eat 3, how many are left?',
                'type': 'multiple_choice',
                'options': ['4', '5', '6', '7'],
                'correct': '5',
                'hints': [
                    'This is a subtraction problem: 8 - 3',
                    'Count backwards from 8: 7, 6, 5',
                    '8 - 3 = 5 cookies left'
                ],
                'explanation': 'Subtracting 3 from 8 leaves you with 5 cookies.'
            }
        ],
        'Two-Digit Addition': [
            {
                'text': 'What is 23 + 15?',
                'type': 'multiple_choice',
                'options': ['37', '38', '39', '40'],
                'correct': '38',
                'hints': [
                    'Add the ones place first: 3 + 5 = 8',
                    'Add the tens place: 20 + 10 = 30',
                    'Combine: 30 + 8 = 38'
                ],
                'explanation': 'Adding 23 + 15: (20+10) + (3+5) = 30 + 8 = 38.'
            },
            {
                'text': 'What is 47 + 26?',
                'type': 'multiple_choice',
                'options': ['71', '72', '73', '74'],
                'correct': '73',
                'hints': [
                    'Add ones: 7 + 6 = 13 (write 3, carry 1)',
                    'Add tens: 4 + 2 + 1 = 7',
                    'Answer: 73'
                ],
                'explanation': 'Adding with regrouping: 47 + 26 = 73.'
            }
        ],
        'Multiplication Tables': [
            {
                'text': 'What is 6 × 7?',
                'type': 'multiple_choice',
                'options': ['40', '41', '42', '43'],
                'correct': '42',
                'hints': [
                    'Think of 6 groups of 7',
                    'Or 7 groups of 6',
                    '6 × 7 = 42'
                ],
                'explanation': '6 times 7 equals 42.'
            },
            {
                'text': 'What is 8 × 9?',
                'type': 'multiple_choice',
                'options': ['70', '71', '72', '73'],
                'correct': '72',
                'hints': [
                    'Think of 8 groups of 9',
                    'Or count by 8s nine times',
                    '8 × 9 = 72'
                ],
                'explanation': '8 times 9 equals 72.'
            }
        ],
        'Fractions Basics': [
            {
                'text': 'What fraction of this circle is shaded if 2 out of 4 parts are colored?',
                'type': 'multiple_choice',
                'options': ['1/4', '1/2', '2/3', '3/4'],
                'correct': '1/2',
                'hints': [
                    'Count the shaded parts: 2',
                    'Count the total parts: 4',
                    '2 out of 4 = 2/4 = 1/2'
                ],
                'explanation': '2 out of 4 parts is 2/4, which simplifies to 1/2.'
            }
        ],
        'Living vs Non-Living': [
            {
                'text': 'Which of these is a living thing?',
                'type': 'multiple_choice',
                'options': ['Rock', 'Tree', 'Car', 'Book'],
                'correct': 'Tree',
                'hints': [
                    'Living things grow, need food, and can reproduce',
                    'Think about which option can grow and needs water',
                    'Trees are plants - they grow, need sunlight and water, and are alive'
                ],
                'explanation': 'Trees are living things because they grow, need nutrients, and reproduce.'
            },
            {
                'text': 'Which of these is NOT a living thing?',
                'type': 'multiple_choice',
                'options': ['Dog', 'Fish', 'Flower', 'Chair'],
                'correct': 'Chair',
                'hints': [
                    'Living things can move, grow, and need food',
                    'Non-living things are made by humans or found in nature but don\'t grow',
                    'A chair is made of wood but is not alive'
                ],
                'explanation': 'A chair is non-living because it doesn\'t grow, move, or need food.'
            }
        ],
        'Animal Habitats': [
            {
                'text': 'Where do fish live?',
                'type': 'multiple_choice',
                'options': ['Trees', 'Water', 'Underground', 'Air'],
                'correct': 'Water',
                'hints': [
                    'Think about where you see fish',
                    'Fish need to breathe through gills',
                    'Fish live in oceans, rivers, and lakes'
                ],
                'explanation': 'Fish live in water because they breathe through gills and need water to survive.'
            }
        ],
        'Plant Parts': [
            {
                'text': 'Which part of the plant takes in water from the soil?',
                'type': 'multiple_choice',
                'options': ['Leaves', 'Flowers', 'Roots', 'Stem'],
                'correct': 'Roots',
                'hints': [
                    'Think about which part is underground',
                    'This part spreads out in the soil',
                    'Roots absorb water and nutrients'
                ],
                'explanation': 'Roots grow underground and absorb water and nutrients from the soil.'
            }
        ],
        'Weather Patterns': [
            {
                'text': 'What do we call frozen water that falls from the sky?',
                'type': 'multiple_choice',
                'options': ['Rain', 'Snow', 'Wind', 'Fog'],
                'correct': 'Snow',
                'hints': [
                    'This happens when it\'s very cold',
                    'It\'s white and fluffy',
                    'It melts when it gets warm'
                ],
                'explanation': 'Snow is frozen water that falls from clouds when it\'s cold.'
            }
        ],
        'Simple Machines': [
            {
                'text': 'Which of these is a simple machine?',
                'type': 'multiple_choice',
                'options': ['Computer', 'Lever', 'Car', 'Phone'],
                'correct': 'Lever',
                'hints': [
                    'Simple machines help us do work more easily',
                    'They have few or no moving parts',
                    'A lever helps us lift heavy things'
                ],
                'explanation': 'A lever is a simple machine that helps us lift or move heavy objects.'
            }
        ],
        'Letter Recognition': [
            {
                'text': 'Which letter comes after M in the alphabet?',
                'type': 'multiple_choice',
                'options': ['L', 'N', 'O', 'P'],
                'correct': 'N',
                'hints': [
                    'Try saying the alphabet: A, B, C, D, E, F, G, H, I, J, K, L, M, ?',
                    'The letter that comes right after M is N',
                    'The alphabet order is: ...L, M, N, O...'
                ],
                'explanation': 'In the alphabet, N comes right after M.'
            },
            {
                'text': 'Which of these is a vowel?',
                'type': 'multiple_choice',
                'options': ['B', 'C', 'E', 'F'],
                'correct': 'E',
                'hints': [
                    'Vowels are: A, E, I, O, U',
                    'Look for one of these special letters',
                    'E is a vowel'
                ],
                'explanation': 'E is one of the five vowels: A, E, I, O, U.'
            }
        ],
        'Phonics Basics': [
            {
                'text': 'What sound does the letter "B" make?',
                'type': 'multiple_choice',
                'options': ['/b/', '/d/', '/p/', '/t/'],
                'correct': '/b/',
                'hints': [
                    'Think of words that start with B',
                    'Like "ball" or "book"',
                    'B makes the /b/ sound'
                ],
                'explanation': 'The letter B makes the /b/ sound, like in "ball" and "book".'
            }
        ],
        'Sight Words': [
            {
                'text': 'Which word means "not big"?',
                'type': 'multiple_choice',
                'options': ['big', 'small', 'tall', 'wide'],
                'correct': 'small',
                'hints': [
                    'Think of the opposite of big',
                    'A mouse is this size compared to an elephant',
                    'Small means little or tiny'
                ],
                'explanation': 'Small means not big, little, or tiny in size.'
            }
        ],
        'Reading Comprehension': [
            {
                'text': 'In the sentence "The cat sat on the mat," what did the cat do?',
                'type': 'multiple_choice',
                'options': ['ran', 'sat', 'jumped', 'slept'],
                'correct': 'sat',
                'hints': [
                    'Look for the action word in the sentence',
                    'What did the cat do on the mat?',
                    'The sentence says the cat "sat"'
                ],
                'explanation': 'The sentence clearly states that the cat sat on the mat.'
            }
        ],
        'Sentence Structure': [
            {
                'text': 'Which of these is a complete sentence?',
                'type': 'multiple_choice',
                'options': ['The dog', 'Running fast', 'The dog runs fast.', 'Fast running'],
                'correct': 'The dog runs fast.',
                'hints': [
                    'A complete sentence needs a subject and a verb',
                    'It should tell us who did what',
                    'It should end with a period'
                ],
                'explanation': 'A complete sentence has a subject (the dog) and a verb (runs) and expresses a complete thought.'
            }
        ],
        'Arithmetic Progression': get_arithmetic_progression_questions(),
        'Geometric Progression': get_geometric_progression_questions(),
        'Trigonometry Basics': get_trigonometry_questions(),
        'Trigonometric Identities': [
            {
                'text': 'What is the value of sin²θ + cos²θ?',
                'type': 'multiple_choice',
                'options': ['0', '1', '2', 'θ'],
                'correct': '1',
                'hints': [
                    'This is the fundamental Pythagorean identity',
                    'It holds true for any angle θ',
                    'sin²θ + cos²θ = 1'
                ],
                'explanation': 'The Pythagorean identity states that sin²θ + cos²θ = 1 for any angle θ.'
            },
            {
                'text': 'If tan θ = 3/4, what is sec θ? (θ is acute)',
                'type': 'multiple_choice',
                'options': ['4/3', '5/4', '4/5', '5/3'],
                'correct': '5/4',
                'hints': [
                    'Use the identity: sec²θ = 1 + tan²θ',
                    'sec²θ = 1 + (3/4)² = 1 + 9/16 = 25/16',
                    'sec θ = 5/4 (positive since θ is acute)'
                ],
                'explanation': 'Using sec²θ = 1 + tan²θ: sec θ = √(1 + 9/16) = 5/4.'
            }
        ],
        'Heights and Distances': [
            {
                'text': 'A tower casts a shadow of 20m when the angle of elevation of the sun is 30°. What is the height of the tower?',
                'type': 'multiple_choice',
                'options': ['10m', '20/√3 m', '20√3 m', '40m'],
                'correct': '20/√3 m',
                'hints': [
                    'Use tan 30° = height/shadow',
                    'tan 30° = 1/√3',
                    'height = shadow × tan 30° = 20 × (1/√3) = 20/√3'
                ],
                'explanation': 'Using tan 30° = height/shadow: height = 20 × (1/√3) = 20/√3 m.'
            },
            {
                'text': 'From the top of a 50m building, the angle of depression to a car is 45°. How far is the car from the base of the building?',
                'type': 'multiple_choice',
                'options': ['25m', '50m', '75m', '100m'],
                'correct': '50m',
                'hints': [
                    'Angle of depression = angle of elevation from car to top',
                    'tan 45° = height/distance',
                    'Since tan 45° = 1, distance = height = 50m'
                ],
                'explanation': 'Using tan 45° = 50/distance and tan 45° = 1: distance = 50m.'
            }
        ]
    }
    
    for concept in concepts:
        if concept.name in questions_data:
            for q_data in questions_data[concept.name]:
                question = Question(
                    concept_id=concept.id,
                    question_text=q_data['text'],
                    question_type=q_data['type'],
                    explanation=q_data['explanation'],
                    difficulty=random.uniform(0.3, 0.8),  # Random IRT difficulty
                    discrimination=random.uniform(0.8, 2.0)  # Random IRT discrimination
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
    
    db.session.commit()
    print("Created sample questions with hints")

def create_achievements(db):
    """Create achievement badges"""
    
    achievements_data = [
        {
            'name': 'First Steps',
            'description': 'Answered your first question correctly',
            'icon': 'fas fa-baby',
            'color': '#28a745',
            'points': 10
        },
        {
            'name': 'Quick Learner',
            'description': 'Got 5 questions right in a row',
            'icon': 'fas fa-bolt',
            'color': '#ffc107',
            'points': 25
        },
        {
            'name': 'Perfect 10',
            'description': 'Got 10 questions right in a row',
            'icon': 'fas fa-trophy',
            'color': '#ffd700',
            'points': 50
        },
        {
            'name': 'Concept Master',
            'description': 'Mastered your first concept',
            'icon': 'fas fa-graduation-cap',
            'color': '#6f42c1',
            'points': 100
        },
        {
            'name': 'Dedicated Student',
            'description': 'Practiced for 7 days in a row',
            'icon': 'fas fa-calendar-check',
            'color': '#17a2b8',
            'points': 75
        },
        {
            'name': 'Speed Demon',
            'description': 'Answered a question in under 10 seconds',
            'icon': 'fas fa-rocket',
            'color': '#dc3545',
            'points': 20
        }
    ]
    
    for achievement_data in achievements_data:
        achievement = Achievement(
            name=achievement_data['name'],
            description=achievement_data['description'],
            badge_icon=achievement_data['icon'],
            badge_color=achievement_data['color'],
            points=achievement_data['points']
        )
        db.session.add(achievement)
    
    db.session.commit()
    print("Created achievement badges")

def simulate_student_progress(db):
    """Simulate realistic student progress data"""
    
    students = User.query.filter_by(role='student').all()
    concepts = Concept.query.all()
    
    for student in students:
        # Simulate different learning patterns for each student
        if student.username == 'student1':  # High achiever
            mastery_base = 0.7
            progress_variance = 0.2
        elif student.username == 'student2':  # Average student
            mastery_base = 0.5
            progress_variance = 0.3
        else:  # Struggling student
            mastery_base = 0.3
            progress_variance = 0.2
        
        for concept in concepts:
            # Create progress with some randomness
            mastery_prob = max(0.1, min(0.95, 
                mastery_base + random.uniform(-progress_variance, progress_variance)
            ))
            
            attempts = random.randint(5, 50)
            correct_ratio = min(mastery_prob + random.uniform(-0.1, 0.1), 1.0)
            correct_count = int(attempts * correct_ratio)
            
            progress = StudentProgress(
                student_id=student.id,
                concept_id=concept.id,
                mastery_probability=mastery_prob,
                attempts_count=attempts,
                correct_count=correct_count,
                streak_count=random.randint(0, min(5, correct_count)),
                mastery_achieved=(mastery_prob >= 0.95),
                last_updated=datetime.utcnow() - timedelta(days=random.randint(0, 30))
            )
            
            if progress.mastery_achieved:
                progress.mastery_date = progress.last_updated
            
            db.session.add(progress)
    
    db.session.commit()
    print("Simulated student progress data")

def create_learning_sessions(db):
    """Create realistic learning session history"""
    
    students = User.query.filter_by(role='student').all()
    subjects = Subject.query.all()
    
    for student in students:
        # Create 10-20 learning sessions per student
        num_sessions = random.randint(10, 20)
        
        for i in range(num_sessions):
            # Random session from the past month
            days_ago = random.randint(1, 30)
            start_time = datetime.utcnow() - timedelta(days=days_ago, 
                                                    hours=random.randint(0, 23),
                                                    minutes=random.randint(0, 59))
            
            # Session duration: 10-60 minutes
            duration_minutes = random.randint(10, 60)
            end_time = start_time + timedelta(minutes=duration_minutes)
            
            # Session statistics
            questions_attempted = random.randint(5, 25)
            accuracy = random.uniform(0.4, 0.9)  # 40-90% accuracy
            questions_correct = int(questions_attempted * accuracy)
            hints_used = random.randint(0, questions_attempted // 2)
            
            session = LearningSession(
                student_id=student.id,
                subject_id=random.choice(subjects).id,
                start_time=start_time,
                end_time=end_time,
                questions_attempted=questions_attempted,
                questions_correct=questions_correct,
                hints_used=hints_used,
                session_type=random.choice(['practice', 'assessment', 'review'])
            )
            
            # Add some practiced concepts
            concept_ids = [c.id for c in random.sample(
                Concept.query.filter_by(subject_id=session.subject_id).all(), 
                min(3, Concept.query.filter_by(subject_id=session.subject_id).count())
            )]
            session.set_concepts_practiced(concept_ids)
            
            db.session.add(session)
    
    # Award some achievements to students
    award_sample_achievements(db)
    
    db.session.commit()
    print("Created learning session history")

def award_sample_achievements(db):
    """Award some achievements to students for demo purposes"""
    
    students = User.query.filter_by(role='student').all()
    achievements = Achievement.query.all()
    
    for student in students:
        # Award 2-5 random achievements per student
        num_achievements = random.randint(2, 5)
        student_achievements = random.sample(achievements, num_achievements)
        
        for achievement in student_achievements:
            # Check if already awarded
            existing = StudentAchievement.query.filter_by(
                student_id=student.id,
                achievement_id=achievement.id
            ).first()
            
            if not existing:
                student_achievement = StudentAchievement(
                    student_id=student.id,
                    achievement_id=achievement.id,
                    earned_date=datetime.utcnow() - timedelta(days=random.randint(1, 30))
                )
                db.session.add(student_achievement)
    
    print("Awarded sample achievements")
