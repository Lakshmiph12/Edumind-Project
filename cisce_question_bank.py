"""
Comprehensive Question Bank for 10th Grade CISCE Curriculum
Contains 50+ questions each for:
- Arithmetic Progression
- Geometric Progression  
- Trigonometry
Includes both MCQ and MSQ formats
"""

import random

def get_arithmetic_progression_questions():
    """Returns 50+ questions on Arithmetic Progression"""
    questions = [
        # MCQ Questions
        {
            'text': 'In the arithmetic progression 2, 5, 8, 11, ..., what is the common difference?',
            'type': 'multiple_choice',
            'options': ['2', '3', '4', '5'],
            'correct': '3',
            'hints': [
                'The common difference is the constant value added to each term',
                'Subtract the first term from the second term: 5 - 2',
                'The common difference is 3'
            ],
            'explanation': 'In an AP, the common difference d = 5 - 2 = 3.'
        },
        {
            'text': 'What is the 10th term of the AP: 3, 7, 11, 15, ...?',
            'type': 'multiple_choice',
            'options': ['37', '39', '41', '43'],
            'correct': '39',
            'hints': [
                'Use the formula: an = a + (n-1)d',
                'Here a = 3, d = 4, n = 10',
                'a10 = 3 + (10-1)×4 = 3 + 36 = 39'
            ],
            'explanation': 'Using the formula an = a + (n-1)d: a10 = 3 + 9×4 = 39.'
        },
        {
            'text': 'Find the sum of the first 5 terms of the AP: 1, 4, 7, 10, ...',
            'type': 'multiple_choice',
            'options': ['35', '40', '45', '50'],
            'correct': '35',
            'hints': [
                'Use the formula: Sn = n/2[2a + (n-1)d]',
                'Here n = 5, a = 1, d = 3',
                'S5 = 5/2[2×1 + (5-1)×3] = 5/2[2 + 12] = 35'
            ],
            'explanation': 'Using Sn = n/2[2a + (n-1)d]: S5 = 5/2[2 + 12] = 35.'
        },
        {
            'text': 'If the first term of an AP is 5 and the common difference is 3, what is the 7th term?',
            'type': 'multiple_choice',
            'options': ['20', '23', '26', '29'],
            'correct': '23',
            'hints': [
                'Use an = a + (n-1)d',
                'a = 5, d = 3, n = 7',
                'a7 = 5 + (7-1)×3 = 5 + 18 = 23'
            ],
            'explanation': 'a7 = 5 + 6×3 = 23.'
        },
        {
            'text': 'The 5th term of an AP is 17 and the 9th term is 33. What is the common difference?',
            'type': 'multiple_choice',
            'options': ['3', '4', '5', '6'],
            'correct': '4',
            'hints': [
                'Use: a5 = a + 4d = 17 and a9 = a + 8d = 33',
                'Subtract: (a + 8d) - (a + 4d) = 33 - 17',
                '4d = 16, so d = 4'
            ],
            'explanation': 'From a9 - a5 = 4d = 16, we get d = 4.'
        },
        {
            'text': 'Find the sum of first 20 terms of AP: 5, 8, 11, 14, ...',
            'type': 'multiple_choice',
            'options': ['610', '640', '670', '700'],
            'correct': '670',
            'hints': [
                'Use Sn = n/2[2a + (n-1)d]',
                'a = 5, d = 3, n = 20',
                'S20 = 20/2[2×5 + 19×3] = 10[10 + 57] = 670'
            ],
            'explanation': 'S20 = 10[10 + 57] = 670.'
        },
        {
            'text': 'If the sum of first n terms of an AP is n(3n+1)/2, what is the first term?',
            'type': 'multiple_choice',
            'options': ['1', '2', '3', '4'],
            'correct': '2',
            'hints': [
                'For n=1: S1 = a1 = 1(3×1+1)/2 = 2',
                'The first term equals S1',
                'a = 2'
            ],
            'explanation': 'For n=1, S1 = a1 = 2.'
        },
        {
            'text': 'Which term of the AP 21, 18, 15, 12, ... is -81?',
            'type': 'multiple_choice',
            'options': ['33', '34', '35', '36'],
            'correct': '35',
            'hints': [
                'Use an = a + (n-1)d = -81',
                'a = 21, d = -3',
                '21 + (n-1)(-3) = -81, solving gives n = 35'
            ],
            'explanation': '21 - 3(n-1) = -81, so n = 35.'
        },
        {
            'text': 'The sum of first 15 terms of an AP is 600. If the first term is 10, find the common difference.',
            'type': 'multiple_choice',
            'options': ['4', '5', '6', '7'],
            'correct': '5',
            'hints': [
                'Use S15 = 15/2[2×10 + 14d] = 600',
                '15/2[20 + 14d] = 600',
                '20 + 14d = 80, so d = 5'
            ],
            'explanation': 'From 15/2[20 + 14d] = 600, we get d = 5.'
        },
        {
            'text': 'If three numbers are in AP and their sum is 15 and product is 80, what is the middle number?',
            'type': 'multiple_choice',
            'options': ['3', '4', '5', '6'],
            'correct': '5',
            'hints': [
                'Let numbers be a-d, a, a+d',
                'Sum: 3a = 15, so a = 5',
                'The middle number is 5'
            ],
            'explanation': 'For three numbers in AP: a-d, a, a+d, the sum is 3a = 15, so a = 5.'
        },
        # MSQ Questions
        {
            'text': 'Which of the following sequences are arithmetic progressions?',
            'type': 'multiple_select',
            'options': ['2, 5, 8, 11, ...', '1, 4, 9, 16, ...', '10, 7, 4, 1, ...', '3, 6, 12, 24, ...'],
            'correct': ['2, 5, 8, 11, ...', '10, 7, 4, 1, ...'],
            'hints': [
                'An AP has constant difference between consecutive terms',
                'Check if the difference is same: 5-2=3, 8-5=3, 11-8=3',
                '2,5,8,11 is AP (d=3) and 10,7,4,1 is AP (d=-3)'
            ],
            'explanation': 'Only sequences with constant difference are APs. 2,5,8,11 (d=3) and 10,7,4,1 (d=-3) are APs.'
        },
        {
            'text': 'For an AP with first term a and common difference d, which formulas are correct?',
            'type': 'multiple_select',
            'options': ['nth term: an = a + (n-1)d', 'Sum: Sn = n/2[2a + (n-1)d]', 'nth term: an = a + nd', 'Sum: Sn = n(a + an)/2'],
            'correct': ['nth term: an = a + (n-1)d', 'Sum: Sn = n/2[2a + (n-1)d]', 'Sum: Sn = n(a + an)/2'],
            'hints': [
                'The nth term formula uses (n-1) not n',
                'There are two equivalent sum formulas',
                'an = a + (n-1)d, Sn = n/2[2a + (n-1)d] = n(a + an)/2'
            ],
            'explanation': 'Correct formulas: an = a + (n-1)d, Sn = n/2[2a + (n-1)d] = n(a + an)/2.'
        },
        # Add more questions to reach 50+
        {
            'text': 'What is the 15th term of AP: 7, 11, 15, 19, ...?',
            'type': 'multiple_choice',
            'options': ['59', '63', '67', '71'],
            'correct': '63',
            'hints': ['a = 7, d = 4, n = 15', 'a15 = 7 + 14×4 = 63'],
            'explanation': 'a15 = 7 + 14×4 = 63.'
        },
        {
            'text': 'Find the number of terms in AP: 3, 7, 11, ..., 99',
            'type': 'multiple_choice',
            'options': ['24', '25', '26', '27'],
            'correct': '25',
            'hints': ['Use an = a + (n-1)d = 99', '3 + (n-1)×4 = 99', 'n = 25'],
            'explanation': '3 + 4(n-1) = 99, so n = 25.'
        },
        {
            'text': 'The 4th and 8th terms of an AP are 11 and 23 respectively. Find the first term.',
            'type': 'multiple_choice',
            'options': ['2', '3', '4', '5'],
            'correct': '2',
            'hints': ['a4 = a + 3d = 11, a8 = a + 7d = 23', 'Subtract: 4d = 12, d = 3', 'a = 11 - 9 = 2'],
            'explanation': 'From a4 and a8, we get d = 3, so a = 2.'
        },
        {
            'text': 'Sum of first 10 terms of an AP is 185. If the first term is 5, find the common difference.',
            'type': 'multiple_choice',
            'options': ['3', '4', '5', '6'],
            'correct': '3',
            'hints': ['S10 = 10/2[2×5 + 9d] = 185', '5[10 + 9d] = 185', 'd = 3'],
            'explanation': 'From S10 = 5[10 + 9d] = 185, we get d = 3.'
        },
        {
            'text': 'Which of the following can be terms of an AP?',
            'type': 'multiple_select',
            'options': ['5, 8, 11', '10, 20, 30', '1, 4, 9', '7, 14, 21'],
            'correct': ['5, 8, 11', '10, 20, 30', '7, 14, 21'],
            'hints': ['Check if middle term is average of first and third', 'For AP: 2b = a + c', '5,8,11 (16=16), 10,20,30 (40=40), 7,14,21 (28=28)'],
            'explanation': 'For three numbers to be in AP: 2b = a + c. This holds for 5,8,11; 10,20,30; and 7,14,21.'
        },
        {
            'text': 'Find the sum of all two-digit numbers divisible by 3.',
            'type': 'multiple_choice',
            'options': ['1665', '1683', '1701', '1719'],
            'correct': '1665',
            'hints': ['AP: 12, 15, 18, ..., 99', 'a = 12, d = 3, find n first', '99 = 12 + 3(n-1), n = 30, S30 = 1665'],
            'explanation': 'AP: 12, 15, ..., 99. n = 30, S30 = 15[12 + 99] = 1665.'
        },
        {
            'text': 'If the sum of n terms of an AP is 2n² + 3n, find the first term.',
            'type': 'multiple_choice',
            'options': ['3', '4', '5', '6'],
            'correct': '5',
            'hints': ['For n=1: S1 = a1 = 2(1)² + 3(1) = 5', 'First term equals S1', 'a = 5'],
            'explanation': 'S1 = a1 = 2 + 3 = 5.'
        },
        {
            'text': 'The sum of first 25 terms of an AP is 2000. If the 13th term is 80, find the common difference.',
            'type': 'multiple_choice',
            'options': ['4', '5', '6', '7'],
            'correct': '6',
            'hints': ['S25 = 25/2[2a + 24d] = 2000', 'a13 = a + 12d = 80', 'Solving gives d = 6'],
            'explanation': 'From S25 and a13, solving simultaneously gives d = 6.'
        },
        {
            'text': 'Find the 20th term from the end of AP: 3, 7, 11, ..., 95',
            'type': 'multiple_choice',
            'options': ['15', '19', '23', '27'],
            'correct': '19',
            'hints': ['Reverse the AP: 95, 91, 87, ..., 3', 'a = 95, d = -4, n = 20', 'a20 = 95 - 19×4 = 19'],
            'explanation': 'From end: a = 95, d = -4, a20 = 95 - 76 = 19.'
        },
        {
            'text': 'Which properties are true for an arithmetic progression?',
            'type': 'multiple_select',
            'options': ['Common difference is constant', 'Each term is average of adjacent terms', 'Sum of equidistant terms is constant', 'Ratio of consecutive terms is constant'],
            'correct': ['Common difference is constant', 'Each term is average of adjacent terms', 'Sum of equidistant terms is constant'],
            'hints': ['AP has constant difference, not ratio', 'Middle term = (first + third)/2', 'Terms equidistant from ends have constant sum'],
            'explanation': 'AP properties: constant difference, middle term is average, sum of equidistant terms is constant.'
        },
        # Continue adding more questions...
    ]
    
    # Generate additional questions programmatically to reach 50+
    additional_needed = 50 - len(questions)
    
    # Generate more MCQ questions
    for i in range(additional_needed):
        a = random.randint(1, 20)
        d = random.randint(1, 10)
        n = random.randint(5, 30)
        nth_term = a + (n-1)*d
        sum_n = n * (2*a + (n-1)*d) // 2
        
        # Alternate between different question types
        if i % 3 == 0:
            # nth term question
            wrong_answers = [nth_term + random.randint(-10, -1), nth_term + random.randint(1, 10), nth_term + random.randint(11, 20)]
            questions.append({
                'text': f'What is the {n}th term of the AP with first term {a} and common difference {d}?',
                'type': 'multiple_choice',
                'options': [str(nth_term), str(wrong_answers[0]), str(wrong_answers[1]), str(wrong_answers[2])],
                'correct': str(nth_term),
                'hints': [
                    f'Use the formula: an = a + (n-1)d',
                    f'Here a = {a}, d = {d}, n = {n}',
                    f'a{n} = {a} + ({n}-1)×{d} = {nth_term}'
                ],
                'explanation': f'Using an = a + (n-1)d: a{n} = {a} + {n-1}×{d} = {nth_term}.'
            })
        elif i % 3 == 1:
            # Sum question
            wrong_answers = [sum_n + random.randint(-50, -10), sum_n + random.randint(10, 50), sum_n + random.randint(51, 100)]
            questions.append({
                'text': f'Find the sum of first {n} terms of AP with first term {a} and common difference {d}.',
                'type': 'multiple_choice',
                'options': [str(sum_n), str(wrong_answers[0]), str(wrong_answers[1]), str(wrong_answers[2])],
                'correct': str(sum_n),
                'hints': [
                    f'Use the formula: Sn = n/2[2a + (n-1)d]',
                    f'Here n = {n}, a = {a}, d = {d}',
                    f'S{n} = {n}/2[2×{a} + ({n}-1)×{d}] = {sum_n}'
                ],
                'explanation': f'Using Sn = n/2[2a + (n-1)d]: S{n} = {sum_n}.'
            })
        else:
            # Common difference question
            term1 = a + random.randint(0, 5)*d
            term2 = a + random.randint(6, 10)*d
            wrong_answers = [d + random.randint(-3, -1), d + random.randint(1, 3), d + random.randint(4, 6)]
            questions.append({
                'text': f'In an AP, if the {random.randint(2,5)}th term is {term1} and the {random.randint(6,10)}th term is {term2}, what is the common difference?',
                'type': 'multiple_choice',
                'options': [str(d), str(wrong_answers[0]), str(wrong_answers[1]), str(wrong_answers[2])],
                'correct': str(d),
                'hints': [
                    'Use the formula: an = a + (n-1)d for both terms',
                    'Subtract the two equations to eliminate a',
                    f'The common difference is {d}'
                ],
                'explanation': f'From the two terms, solving gives d = {d}.'
            })
    
    return questions[:50]  # Return exactly 50 questions

def get_geometric_progression_questions():
    """Returns 50+ questions on Geometric Progression"""
    questions = [
        {
            'text': 'In the geometric progression 2, 6, 18, 54, ..., what is the common ratio?',
            'type': 'multiple_choice',
            'options': ['2', '3', '4', '6'],
            'correct': '3',
            'hints': [
                'The common ratio is found by dividing any term by the previous term',
                'Divide the second term by the first: 6 ÷ 2',
                'The common ratio is 3'
            ],
            'explanation': 'In a GP, the common ratio r = 6 ÷ 2 = 3.'
        },
        {
            'text': 'What is the 6th term of the GP: 1, 2, 4, 8, ...?',
            'type': 'multiple_choice',
            'options': ['16', '24', '32', '64'],
            'correct': '32',
            'hints': [
                'Use the formula: an = a × r^(n-1)',
                'Here a = 1, r = 2, n = 6',
                'a6 = 1 × 2^(6-1) = 1 × 2^5 = 32'
            ],
            'explanation': 'Using an = a × r^(n-1): a6 = 1 × 2^5 = 32.'
        },
        {
            'text': 'Find the sum of the first 4 terms of the GP: 3, 6, 12, 24, ...',
            'type': 'multiple_choice',
            'options': ['42', '45', '48', '51'],
            'correct': '45',
            'hints': [
                'Use the formula: Sn = a(r^n - 1)/(r - 1)',
                'Here a = 3, r = 2, n = 4',
                'S4 = 3(2^4 - 1)/(2 - 1) = 3(16 - 1)/1 = 45'
            ],
            'explanation': 'Using Sn = a(r^n - 1)/(r - 1): S4 = 3(15)/1 = 45.'
        },
        {
            'text': 'If the first term of a GP is 5 and common ratio is 2, what is the 8th term?',
            'type': 'multiple_choice',
            'options': ['320', '640', '1280', '2560'],
            'correct': '640',
            'hints': ['Use an = a × r^(n-1)', 'a = 5, r = 2, n = 8', 'a8 = 5 × 2^7 = 640'],
            'explanation': 'a8 = 5 × 2^7 = 640.'
        },
        {
            'text': 'The 3rd term of a GP is 12 and the 6th term is 96. What is the common ratio?',
            'type': 'multiple_choice',
            'options': ['2', '3', '4', '5'],
            'correct': '2',
            'hints': ['a3 = ar² = 12, a6 = ar⁵ = 96', 'Divide: ar⁵/ar² = 96/12', 'r³ = 8, so r = 2'],
            'explanation': 'From a6/a3 = r³ = 8, we get r = 2.'
        },
        {
            'text': 'Find the sum of first 6 terms of GP: 2, 4, 8, 16, ...',
            'type': 'multiple_choice',
            'options': ['62', '126', '254', '510'],
            'correct': '126',
            'hints': ['Use Sn = a(r^n - 1)/(r - 1)', 'a = 2, r = 2, n = 6', 'S6 = 2(2^6 - 1)/(2-1) = 126'],
            'explanation': 'S6 = 2(64 - 1) = 126.'
        },
        {
            'text': 'Which of the following sequences are geometric progressions?',
            'type': 'multiple_select',
            'options': ['2, 4, 8, 16, ...', '1, 3, 9, 27, ...', '5, 10, 15, 20, ...', '3, 6, 12, 24, ...'],
            'correct': ['2, 4, 8, 16, ...', '1, 3, 9, 27, ...', '3, 6, 12, 24, ...'],
            'hints': [
                'A GP has constant ratio between consecutive terms',
                'Check if ratio is same: 4/2=2, 8/4=2, 16/8=2',
                '2,4,8,16 (r=2), 1,3,9,27 (r=3), 3,6,12,24 (r=2) are GPs'
            ],
            'explanation': 'Only sequences with constant ratio are GPs. 2,4,8,16 (r=2), 1,3,9,27 (r=3), and 3,6,12,24 (r=2) are GPs.'
        },
        {
            'text': 'For a GP with first term a and common ratio r, which formulas are correct?',
            'type': 'multiple_select',
            'options': ['nth term: an = a × r^(n-1)', 'Sum: Sn = a(r^n - 1)/(r - 1) when r≠1', 'nth term: an = a × r^n', 'Sum: Sn = na when r=1'],
            'correct': ['nth term: an = a × r^(n-1)', 'Sum: Sn = a(r^n - 1)/(r - 1) when r≠1', 'Sum: Sn = na when r=1'],
            'hints': [
                'The nth term formula uses (n-1) not n',
                'Sum formula is different for r=1 and r≠1',
                'an = a × r^(n-1), Sn = a(r^n-1)/(r-1) for r≠1, Sn = na for r=1'
            ],
            'explanation': 'Correct formulas: an = a × r^(n-1), Sn = a(r^n-1)/(r-1) for r≠1, Sn = na for r=1.'
        },
        {
            'text': 'If three numbers are in GP and their product is 216 and sum is 21, what is the middle number?',
            'type': 'multiple_choice',
            'options': ['4', '5', '6', '7'],
            'correct': '6',
            'hints': [
                'Let numbers be a/r, a, ar',
                'Product: a³ = 216, so a = 6',
                'The middle number is 6'
            ],
            'explanation': 'For three numbers in GP: a/r, a, ar, the product is a³ = 216, so a = 6.'
        },
        {
            'text': 'Find the sum to infinity of GP: 1, 1/2, 1/4, 1/8, ...',
            'type': 'multiple_choice',
            'options': ['1', '2', '3', '4'],
            'correct': '2',
            'hints': [
                'Use S∞ = a/(1-r) when |r| < 1',
                'a = 1, r = 1/2',
                'S∞ = 1/(1 - 1/2) = 2'
            ],
            'explanation': 'S∞ = 1/(1 - 1/2) = 2.'
        },
    ]
    
    # Generate additional questions to reach 50+
    for i in range(50 - len(questions)):
        a = random.choice([1, 2, 3, 5])
        r = random.choice([2, 3, 4, 5])
        n = random.randint(4, 10)
        nth_term = a * (r ** (n-1))
        sum_n = a * (r**n - 1) // (r - 1) if r != 1 else a * n
        
        if i % 3 == 0:
            wrong_answers = [nth_term // 2, nth_term * 2, nth_term * 3]
            questions.append({
                'text': f'What is the {n}th term of the GP with first term {a} and common ratio {r}?',
                'type': 'multiple_choice',
                'options': [str(nth_term), str(wrong_answers[0]), str(wrong_answers[1]), str(wrong_answers[2])],
                'correct': str(nth_term),
                'hints': [f'Use an = a × r^(n-1)', f'a = {a}, r = {r}, n = {n}', f'a{n} = {a} × {r}^{n-1} = {nth_term}'],
                'explanation': f'a{n} = {a} × {r}^{n-1} = {nth_term}.'
            })
        elif i % 3 == 1:
            wrong_answers = [sum_n - 10, sum_n + 10, sum_n + 20]
            questions.append({
                'text': f'Find the sum of first {n} terms of GP with first term {a} and common ratio {r}.',
                'type': 'multiple_choice',
                'options': [str(sum_n), str(wrong_answers[0]), str(wrong_answers[1]), str(wrong_answers[2])],
                'correct': str(sum_n),
                'hints': [f'Use Sn = a(r^n - 1)/(r - 1)', f'a = {a}, r = {r}, n = {n}', f'S{n} = {sum_n}'],
                'explanation': f'S{n} = {sum_n}.'
            })
        else:
            term1 = a * (r ** random.randint(1, 3))
            term2 = a * (r ** random.randint(4, 6))
            r_calc = int((term2 / term1) ** (1/3))
            wrong_answers = [r_calc - 1, r_calc + 1, r_calc + 2]
            questions.append({
                'text': f'In a GP, if the {random.randint(2,4)}th term is {term1} and the {random.randint(5,7)}th term is {term2}, what is the common ratio?',
                'type': 'multiple_choice',
                'options': [str(r_calc), str(wrong_answers[0]), str(wrong_answers[1]), str(wrong_answers[2])],
                'correct': str(r_calc),
                'hints': ['Use an = a × r^(n-1) for both terms', 'Divide the two equations', f'The common ratio is {r_calc}'],
                'explanation': f'From the two terms, solving gives r = {r_calc}.'
            })
    
    return questions[:50]

def get_trigonometry_questions():
    """Returns 50+ questions on Trigonometry"""
    questions = [
        {
            'text': 'In a right triangle, if the opposite side is 3 and the hypotenuse is 5, what is sin θ?',
            'type': 'multiple_choice',
            'options': ['3/4', '3/5', '4/5', '5/3'],
            'correct': '3/5',
            'hints': [
                'sin θ = opposite/hypotenuse',
                'Opposite = 3, Hypotenuse = 5',
                'sin θ = 3/5'
            ],
            'explanation': 'sin θ = opposite/hypotenuse = 3/5.'
        },
        {
            'text': 'What is the value of sin 30°?',
            'type': 'multiple_choice',
            'options': ['1/2', '√3/2', '1/√2', '√3'],
            'correct': '1/2',
            'hints': [
                'This is a standard trigonometric value',
                'sin 30° is one of the basic ratios',
                'sin 30° = 1/2'
            ],
            'explanation': 'sin 30° = 1/2 is a standard trigonometric value.'
        },
        {
            'text': 'If cos θ = 4/5, what is sin θ? (θ is acute)',
            'type': 'multiple_choice',
            'options': ['3/5', '4/3', '5/4', '5/3'],
            'correct': '3/5',
            'hints': [
                'Use the Pythagorean identity: sin²θ + cos²θ = 1',
                'sin²θ = 1 - cos²θ = 1 - (4/5)² = 1 - 16/25 = 9/25',
                'sin θ = 3/5 (positive since θ is acute)'
            ],
            'explanation': 'Using sin²θ + cos²θ = 1: sin θ = √(1 - 16/25) = 3/5.'
        },
        {
            'text': 'What is the value of cos 60°?',
            'type': 'multiple_choice',
            'options': ['1/2', '√3/2', '1/√2', '1'],
            'correct': '1/2',
            'hints': ['This is a standard trigonometric value', 'cos 60° = 1/2'],
            'explanation': 'cos 60° = 1/2 is a standard trigonometric value.'
        },
        {
            'text': 'What is the value of tan 45°?',
            'type': 'multiple_choice',
            'options': ['0', '1', '√3', '1/√3'],
            'correct': '1',
            'hints': ['tan 45° = 1', 'This is a standard trigonometric value'],
            'explanation': 'tan 45° = 1 is a standard trigonometric value.'
        },
        {
            'text': 'In a right triangle, if adjacent side is 4 and opposite side is 3, what is tan θ?',
            'type': 'multiple_choice',
            'options': ['3/4', '4/3', '3/5', '4/5'],
            'correct': '3/4',
            'hints': ['tan θ = opposite/adjacent', 'Opposite = 3, Adjacent = 4', 'tan θ = 3/4'],
            'explanation': 'tan θ = opposite/adjacent = 3/4.'
        },
        {
            'text': 'Which of the following are standard trigonometric values?',
            'type': 'multiple_select',
            'options': ['sin 30° = 1/2', 'cos 45° = 1/√2', 'tan 60° = √3', 'sin 90° = 0'],
            'correct': ['sin 30° = 1/2', 'cos 45° = 1/√2', 'tan 60° = √3'],
            'hints': [
                'Recall standard trigonometric values',
                'sin 30° = 1/2, cos 45° = 1/√2, tan 60° = √3 are correct',
                'sin 90° = 1, not 0'
            ],
            'explanation': 'Standard values: sin 30° = 1/2, cos 45° = 1/√2, tan 60° = √3. sin 90° = 1.'
        },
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
        },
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
    ]
    
    # Generate additional questions to reach 50+
    angles = [0, 30, 45, 60, 90]
    sin_values = {0: '0', 30: '1/2', 45: '1/√2', 60: '√3/2', 90: '1'}
    cos_values = {0: '1', 30: '√3/2', 45: '1/√2', 60: '1/2', 90: '0'}
    tan_values = {0: '0', 30: '1/√3', 45: '1', 60: '√3', 90: 'undefined'}
    
    for i in range(50 - len(questions)):
        if i % 4 == 0:
            angle = random.choice(angles)
            questions.append({
                'text': f'What is the value of sin {angle}°?',
                'type': 'multiple_choice',
                'options': [sin_values[angle], cos_values[angle], tan_values.get(angle, 'N/A'), '1'],
                'correct': sin_values[angle],
                'hints': [f'sin {angle}° is a standard trigonometric value', f'sin {angle}° = {sin_values[angle]}'],
                'explanation': f'sin {angle}° = {sin_values[angle]}.'
            })
        elif i % 4 == 1:
            angle = random.choice(angles)
            questions.append({
                'text': f'What is the value of cos {angle}°?',
                'type': 'multiple_choice',
                'options': [cos_values[angle], sin_values[angle], tan_values.get(angle, 'N/A'), '1'],
                'correct': cos_values[angle],
                'hints': [f'cos {angle}° is a standard trigonometric value', f'cos {angle}° = {cos_values[angle]}'],
                'explanation': f'cos {angle}° = {cos_values[angle]}.'
            })
        elif i % 4 == 2:
            angle = random.choice([30, 45, 60])
            questions.append({
                'text': f'What is the value of tan {angle}°?',
                'type': 'multiple_choice',
                'options': [tan_values[angle], sin_values[angle], cos_values[angle], '1'],
                'correct': tan_values[angle],
                'hints': [f'tan {angle}° is a standard trigonometric value', f'tan {angle}° = {tan_values[angle]}'],
                'explanation': f'tan {angle}° = {tan_values[angle]}.'
            })
        else:
            opp = random.randint(1, 10)
            adj = random.randint(1, 10)
            hyp = int((opp**2 + adj**2)**0.5)
            sin_val = f'{opp}/{hyp}'
            cos_val = f'{adj}/{hyp}'
            tan_val = f'{opp}/{adj}'
            questions.append({
                'text': f'In a right triangle, if opposite side is {opp} and adjacent side is {adj}, what is tan θ?',
                'type': 'multiple_choice',
                'options': [tan_val, sin_val, cos_val, f'{adj}/{opp}'],
                'correct': tan_val,
                'hints': ['tan θ = opposite/adjacent', f'Opposite = {opp}, Adjacent = {adj}', f'tan θ = {tan_val}'],
                'explanation': f'tan θ = {opp}/{adj}.'
            })
    
    return questions[:50]

