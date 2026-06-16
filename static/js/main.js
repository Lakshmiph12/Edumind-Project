/**
 * EduMind AI - Main JavaScript Functions
 * Handles interactive features, AJAX requests, and UI enhancements
 */

// Global variables
let currentQuestion = null;
let hintsUsed = 0;
let startTime = null;

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

/**
 * Initialize the application
 */
function initializeApp() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize charts if on dashboard
    if (document.getElementById('masteryChart')) {
        initializeDashboardCharts();
    }

    // Initialize practice interface if on practice page
    // Use a small delay to ensure DOM is fully ready
    const practiceInterface = document.getElementById('practiceInterface');
    if (practiceInterface) {
        // Wait a bit to ensure all elements are in the DOM
        setTimeout(() => {
            initializePracticeInterface();
        }, 50);
    }

    // Auto-refresh dashboard data every 30 seconds
    if (window.location.pathname.includes('dashboard')) {
        setInterval(refreshDashboardData, 30000);
    }
    
    // Real-time progress updates after practice sessions
    if (window.location.pathname.includes('practice')) {
        // Listen for practice completion events
        document.addEventListener('practiceCompleted', function(event) {
            updateProgressInRealTime(event.detail);
        });
    }

    // NEW: Initialize practice page with new API endpoints
    const practiceWrapper = document.getElementById('practice-wrapper');
    if (practiceWrapper) {
        fetchNextQuestion().then(q => { if (q) renderQuestion(q); });
        startDashboardPolling(15000);
    }

    // Role-specific enhancements
    const role = document.body.dataset.role;
    if (role === 'student') {
        loadStudentHabitData();
        loadStudentRecommendations();
    } else if (role === 'teacher') {
        loadTeacherAnalyticsLive();
        loadTeacherAtRiskStudents();
    }
}

// NEW: Fetch next question using updated API endpoint
async function fetchNextQuestion(conceptId) {
    let url = '/api/get_question';
    if (conceptId) url += '?concept_id=' + encodeURIComponent(conceptId);
    const resp = await fetch(url);
    const data = await resp.json();
    if (!resp.ok) {
        console.error('Failed to load question', data);
        return null;
    }
    return data;
}

// NEW: Render question into practice UI
function renderQuestion(q) {
    const questionIdEl = document.getElementById('practice-question-id');
    const questionTextEl = document.getElementById('practice-question-text');
    const optionsDiv = document.getElementById('practice-options');
    
    if (!questionIdEl || !questionTextEl || !optionsDiv) {
        console.error('Practice UI elements not found. Using fallback displayQuestion.');
        displayQuestion(q);
        return;
    }
    
    questionIdEl.value = q.id;
    questionTextEl.innerText = q.question_text;
    optionsDiv.innerHTML = '';
    if (q.options && q.options.length) {
        q.options.forEach((opt, i) => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'option-btn';
            btn.dataset.value = opt;
            btn.innerText = opt;
            btn.onclick = () => { document.getElementById('selected-answer').value = opt; };
            optionsDiv.appendChild(btn);
        });
    } else {
        // free text input
        optionsDiv.innerHTML = '<input id="free-answer" type="text" />';
    }
}

// NEW: Submit answer and refresh dashboard data
async function submitAnswerAndRefresh() {
    const questionIdEl = document.getElementById('practice-question-id');
    const selectedAnswerEl = document.getElementById('selected-answer');
    const freeAnswerEl = document.getElementById('free-answer');
    const questionTimerEl = document.getElementById('question-timer');
    const hintsUsedEl = document.getElementById('hints-used');
    
    if (!questionIdEl) {
        console.error('practice-question-id element not found');
        return;
    }
    
    const questionId = questionIdEl.value;
    const answer = (selectedAnswerEl?.value) || (freeAnswerEl?.value) || '';
    const timeTaken = parseInt(questionTimerEl?.dataset.seconds || 0);
    const hintsUsed = parseInt(hintsUsedEl?.innerText || 0);

    const resp = await fetch('/api/submit_answer', {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({
            question_id: questionId,
            answer: answer,
            time_taken: timeTaken,
            hints_used: hintsUsed
        })
    });
    const data = await resp.json();
    if (!resp.ok) {
        alert(data.error || 'Submit failed');
        return;
    }

    // Display immediate feedback
    if (data.correct) {
        showToast('Correct! 🎉');
    } else {
        showToast('Incorrect — explanation shown.');
    }
    // Update explanation & correct answer if provided
    const explanationEl = document.getElementById('explanation');
    if (explanationEl) {
        explanationEl.innerText = data.explanation || '';
    }

    // Use returned dashboard snapshot to update progress UI immediately
    if (data.dashboard) {
        updateDashboardUI(data.dashboard);
    } else {
        // fallback: fetch dashboard explicitly
        refreshStudentDashboard();
    }
}

// NEW: Refresh student dashboard (poll or call after submitting)
async function refreshStudentDashboard() {
    const userId = getCurrentUserId();
    if (!userId) {
        console.error('Cannot refresh dashboard: user ID not found');
        return;
    }
    const resp = await fetch(`/api/dashboard_data/${userId}`);
    if (!resp.ok) return;
    const snapshot = await resp.json();
    updateDashboardUI(snapshot);
}

// NEW: Minimal UI update from dashboard snapshot
function updateDashboardUI(snapshot) {
    if (!snapshot) return;
    const stats = snapshot.overall_stats || {};
    const masteryPercentEl = document.getElementById('mastery-percent');
    if (masteryPercentEl) {
        masteryPercentEl.innerText = Math.round(stats.average_mastery) + '%';
    }
    // update charts or progress bars as needed
    // update achievements list
    const achDiv = document.getElementById('recent-achievements-list');
    if (snapshot.achievements && achDiv) {
        achDiv.innerHTML = '';
        snapshot.achievements.slice(0,5).forEach(a => {
            const el = document.createElement('div');
            el.className = 'achievement-item';
            el.dataset.achievementId = a.id;
            el.innerHTML = `<strong>${a.title}</strong> <small>${a.earned_date || ''}</small>`;
            el.onclick = () => fetchAchievementHistory(a.id);
            achDiv.appendChild(el);
        });
    }
}

// NEW: Fetch and display achievement history or activity for clicked achievement
async function fetchAchievementHistory(achievementId) {
    const resp = await fetch('/api/achievements');
    if (!resp.ok) return;
    const data = await resp.json();
    // find the achievement and show recent activity (simple example)
    const historyDiv = document.getElementById('achievement-history');
    historyDiv.innerHTML = '<h4>Recent activity</h4>';
    (data.recent_activity || []).forEach(act => {
        const p = document.createElement('p');
        p.innerText = `${act.timestamp}: Q${act.question_id} → ${act.is_correct ? 'Correct' : 'Incorrect'}`;
        historyDiv.appendChild(p);
    });
}

// NEW: Teacher/admin dashboards can poll for live updates
function startDashboardPolling(interval = 10000) {
    setInterval(() => {
        refreshStudentDashboard();   // for student view
        // and call teacher-specific endpoints to refresh class analytics if needed
    }, interval);
}

/**
 * Initialize dashboard charts
 */
function initializeDashboardCharts() {
    // Subject mastery chart
    const masteryCtx = document.getElementById('masteryChart');
    if (masteryCtx) {
        createMasteryChart(masteryCtx);
    }

    // Progress over time chart
    const progressCtx = document.getElementById('progressChart');
    if (progressCtx) {
        createProgressChart(progressCtx);
    }

    // Activity heatmap
    const activityCtx = document.getElementById('activityChart');
    if (activityCtx) {
        createActivityChart(activityCtx);
    }
}

/**
 * Create mastery chart
 */
function createMasteryChart(ctx) {
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Mastered', 'Learning', 'Not Started'],
            datasets: [{
                data: [65, 25, 10],
                backgroundColor: [
                    '#28a745',
                    '#ffc107',
                    '#6c757d'
                ],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 20,
                        usePointStyle: true
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.label + ': ' + context.parsed + '%';
                        }
                    }
                }
            }
        }
    });
}

/**
 * Create progress over time chart
 */
function createProgressChart(ctx) {
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
            datasets: [{
                label: 'Mastery %',
                data: [20, 35, 50, 65],
                borderColor: '#007bff',
                backgroundColor: 'rgba(0, 123, 255, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

/**
 * Create activity chart
 */
function createActivityChart(ctx) {
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [{
                label: 'Minutes Practiced',
                data: [45, 30, 60, 40, 55, 20, 15],
                backgroundColor: '#17a2b8',
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

/**
 * Initialize practice interface
 */
function initializePracticeInterface() {
    const practiceInterface = document.getElementById('practiceInterface');
    if (!practiceInterface) {
        console.error('practiceInterface element not found');
        return;
    }
    
    // Ensure questionContainer exists
    let questionContainer = document.getElementById('questionContainer');
    if (!questionContainer) {
        // Create it if it doesn't exist
        questionContainer = document.createElement('div');
        questionContainer.id = 'questionContainer';
        questionContainer.innerHTML = `
            <div class="text-center py-5">
                <div class="spinner-border text-primary mb-3" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <p>Loading your first question...</p>
            </div>
        `;
        practiceInterface.appendChild(questionContainer);
    }
    
    const conceptId = practiceInterface.dataset.conceptId;
    if (!conceptId) {
        console.error('conceptId not found in practiceInterface data attributes');
        showError('Concept ID not found. Please go back and try again.');
        return;
    }
    
    // Small delay to ensure DOM is fully ready
    setTimeout(() => {
        loadNextQuestion(conceptId);
    }, 100);
}

/**
 * Load next question for practice
 */
function loadNextQuestion(conceptId) {
    const spinnerHtml = `
        <div class="text-center py-5">
            <div class="spinner-border text-primary mb-3" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            <p>Loading next question...</p>
        </div>
    `;
    
    const questionContainer = document.getElementById('questionContainer');
    if (questionContainer) {
        questionContainer.innerHTML = spinnerHtml;
    } else {
        showLoading('Loading next question...');
    }
    
    // Ensure conceptId is a number
    const conceptIdNum = conceptId ? parseInt(conceptId, 10) : null;
    if (conceptId && isNaN(conceptIdNum)) {
        console.error('Invalid conceptId:', conceptId);
        showError('Invalid concept ID. Please go back and try again.');
        hideLoading();
        return;
    }
    
    // Use the correct API endpoint with query parameter
    const url = conceptIdNum ? `/api/get_question?concept_id=${conceptIdNum}` : '/api/get_question';
    
    fetch(url)
        .then(response => {
            if (!response.ok) {
                // If response is not ok, try to parse error message
                return response.json().then(data => {
                    throw new Error(data.error || `HTTP ${response.status}: ${response.statusText}`);
                }).catch(() => {
                    throw new Error(`HTTP ${response.status}: ${response.statusText}`);
                });
            }
            return response.json();
        })
        .then(data => {
            if (data.error) {
                showError(data.error);
                return;
            }
            
            currentQuestion = data;
            hintsUsed = 0;
            startTime = new Date();
            displayQuestion(data);
            hideLoading();
        })
        .catch(error => {
            console.error('Error loading question:', error);
            showError(error.message || 'Failed to load question. Please try again.');
            if (questionContainer) {
                questionContainer.innerHTML = `
                    <div class="alert alert-danger">
                        <p class="mb-0">${error.message || 'Failed to load question.'}</p>
                    </div>
                `;
            }
            hideLoading();
        });
}

/**
 * Display question in the interface
 */
function displayQuestion(question) {
    let container = document.getElementById('questionContainer');
    
    // If container doesn't exist, try to create it
    if (!container) {
        const practiceInterface = document.getElementById('practiceInterface');
        if (practiceInterface) {
            container = document.createElement('div');
            container.id = 'questionContainer';
            practiceInterface.appendChild(container);
        } else {
            console.error('Neither questionContainer nor practiceInterface found');
            showError('Page structure error. Please refresh the page.');
            return;
        }
    }
    
    // Handle both 'text' and 'question_text' for compatibility
    const questionText = question.question_text || question.text || 'Question text not available';
    
    let html = `
        <div class="question-container">
            <div class="question-text">${questionText}</div>
            <div id="hintsContainer"></div>
            <div class="answers-container">
    `;
    
    // Handle both 'type' and 'question_type' for compatibility
    const qType = question.question_type || question.type;
    
    if ((qType === 'multiple_choice' || qType === 'multiple_select') && question.options) {
        const isMSQ = qType === 'multiple_select';
        question.options.forEach((option, index) => {
            const inputType = isMSQ ? 'checkbox' : 'radio';
            const inputName = isMSQ ? 'msq_answer' : 'mcq_answer';
            html += `
                <div class="answer-option" onclick="selectAnswer('${option}', this, ${isMSQ})">
                    <div class="d-flex align-items-center">
                        <div class="form-check me-3">
                            <input class="form-check-input" type="${inputType}" name="${inputName}" 
                                   value="${option}" id="option_${index}" ${isMSQ ? '' : 'required'}>
                        </div>
                        <div class="option-letter me-3">${String.fromCharCode(65 + index)}</div>
                        <div class="option-text">${option}</div>
                    </div>
                </div>
            `;
        });
        if (isMSQ) {
            html += `<small class="text-muted d-block mt-2"><i class="fas fa-info-circle me-1"></i>Select all correct answers</small>`;
        }
    } else {
        html += `
            <div class="mb-3">
                <input type="text" id="answerInput" class="form-control form-control-lg" 
                       placeholder="Type your answer here..." onkeypress="handleEnterKey(event)">
            </div>
        `;
    }
    
    html += `
            </div>
            <div class="question-actions mt-4">
                <button class="btn btn-info me-2" onclick="getHint()">
                    <i class="fas fa-lightbulb me-1"></i>
                    Get Hint
                </button>
                <button class="btn btn-primary" onclick="submitAnswer()" id="submitBtn">
                    <i class="fas fa-check me-1"></i>
                    Submit Answer
                </button>
            </div>
        </div>
    `;
    
    container.innerHTML = html;
}

/**
 * Select an answer option
 */
function selectAnswer(answer, element, isMSQ = false) {
    if (isMSQ) {
        // For MSQ, toggle selection
        element.classList.toggle('selected');
        const checkbox = element.querySelector('input[type="checkbox"]');
        if (checkbox) {
            checkbox.checked = !checkbox.checked;
        }
    } else {
        // For MCQ, single selection
        document.querySelectorAll('.answer-option').forEach(option => {
            option.classList.remove('selected');
            const radio = option.querySelector('input[type="radio"]');
            if (radio) radio.checked = false;
        });
        
        element.classList.add('selected');
        const radio = element.querySelector('input[type="radio"]');
        if (radio) radio.checked = true;
        element.dataset.selected = answer;
    }
}

/**
 * Handle Enter key press in text input
 */
function handleEnterKey(event) {
    if (event.key === 'Enter') {
        submitAnswer();
    }
}

/**
 * Get a hint for the current question
 */
function getHint() {
    if (!currentQuestion) return;
    
    hintsUsed++;
    showLoading('Getting hint...');
    
    fetch(`/api/get_hint/${currentQuestion.id}?level=${hintsUsed}`)
        .then(response => response.json())
        .then(data => {
            displayHint(data);
            hideLoading();
        })
        .catch(error => {
            console.error('Error getting hint:', error);
            showError('Failed to get hint. Please try again.');
            hideLoading();
        });
}

/**
 * Display hint in the interface
 */
function displayHint(hintData) {
    const container = document.getElementById('hintsContainer');
    
    if (!container) {
        console.error('hintsContainer element not found');
        // Try to find it within questionContainer as a fallback
        const questionContainer = document.getElementById('questionContainer');
        if (questionContainer) {
            // Create hintsContainer if it doesn't exist
            const hintsDiv = document.createElement('div');
            hintsDiv.id = 'hintsContainer';
            questionContainer.insertBefore(hintsDiv, questionContainer.firstChild);
            container = hintsDiv;
        } else {
            showError('Hint container not found. Please refresh the page.');
            return;
        }
    }
    
    const hintHtml = `
        <div class="hint-container">
            <div class="hint-level">Hint ${hintsUsed}</div>
            <div class="hint-text">${hintData.hint}</div>
            ${hintData.explanation ? `<div class="hint-explanation mt-2"><small class="text-muted">${hintData.explanation}</small></div>` : ''}
        </div>
    `;
    
    container.innerHTML += hintHtml;
    
    // Scroll to the new hint
    container.lastElementChild.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/**
 * Submit the current answer
 */
function submitAnswer() {
    if (!currentQuestion) return;
    
    let answer = '';
    
    // Get answer based on question type (handle both 'type' and 'question_type')
    const questionType = currentQuestion.question_type || currentQuestion.type;
    
    if (questionType === 'multiple_choice') {
        const selected = document.querySelector('.answer-option.selected');
        if (!selected) {
            showError('Please select an answer before submitting.');
            return;
        }
        answer = selected.dataset.selected;
    } else if (questionType === 'multiple_select') {
        const checkboxes = document.querySelectorAll('input[name="msq_answer"]:checked');
        if (checkboxes.length === 0) {
            showError('Please select at least one answer before submitting.');
            return;
        }
        answer = Array.from(checkboxes).map(cb => cb.value);
    } else {
        const input = document.getElementById('answerInput');
        if (!input || !input.value.trim()) {
            showError('Please enter an answer before submitting.');
            return;
        }
        answer = input.value.trim();
    }
    
    // Calculate time taken
    const timeTaken = startTime ? Math.floor((new Date() - startTime) / 1000) : 0;
    
    // Disable submit button
    const submitBtn = document.getElementById('submitBtn');
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner me-1"></span>Submitting...';
    
    // Submit answer
    fetch('/api/submit_answer', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            question_id: currentQuestion.id,
            answer: answer,
            time_taken: timeTaken,
            hints_used: hintsUsed
        })
    })
    .then(response => response.json())
    .then(data => {
        displayAnswerResult(data);
        
        // Trigger real-time progress update
        const practiceCompletedEvent = new CustomEvent('practiceCompleted', {
            detail: {
                questionId: currentQuestion.id,
                isCorrect: data.correct,
                conceptId: document.getElementById('practiceInterface').dataset.conceptId
            }
        });
        document.dispatchEvent(practiceCompletedEvent);
        
        setTimeout(() => {
            const conceptId = document.getElementById('practiceInterface').dataset.conceptId;
            loadNextQuestion(conceptId);
        }, 3000);
    })
    .catch(error => {
        console.error('Error submitting answer:', error);
        showError('Failed to submit answer. Please try again.');
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<i class="fas fa-check me-1"></i>Submit Answer';
    });
}

/**
 * Display the result of the submitted answer
 */
function displayAnswerResult(result) {
    const container = document.getElementById('questionContainer');
    
    if (!container) {
        console.error('questionContainer element not found');
        showError('Question container not found. Please refresh the page.');
        return;
    }
    
    const resultClass = result.correct ? 'success' : 'danger';
    const resultIcon = result.correct ? 'check-circle' : 'times-circle';
    const resultText = result.correct ? 'Correct!' : 'Incorrect';
    
    let html = `
        <div class="alert alert-${resultClass} text-center">
            <i class="fas fa-${resultIcon} fa-3x mb-3"></i>
            <h4>${resultText}</h4>
            ${result.explanation ? `<p class="mb-0">${result.explanation}</p>` : ''}
            ${!result.correct && result.correct_answer ? `
                <p class="mt-2"><strong>Correct answer${Array.isArray(result.correct_answer) ? 's' : ''}:</strong> 
                ${Array.isArray(result.correct_answer) ? result.correct_answer.join(', ') : result.correct_answer}</p>
            ` : ''}
        </div>
        <div class="text-center">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading next question...</span>
            </div>
            <p class="mt-2">Loading next question...</p>
        </div>
    `;
    
    container.innerHTML = html;
}

/**
 * Show loading indicator
 */
function showLoading(message = 'Loading...') {
    let indicator = document.getElementById('globalLoadingIndicator');
    if (!indicator) {
        indicator = document.createElement('div');
        indicator.id = 'globalLoadingIndicator';
        indicator.className = 'position-fixed top-0 start-50 translate-middle-x mt-5 zindex-tooltip';
        indicator.style.minWidth = '280px';
        indicator.innerHTML = `
            <div class="card shadow">
                <div class="card-body text-center">
                    <div class="spinner-border text-primary mb-3" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                    <p class="mb-0" id="globalLoadingMessage">${message}</p>
                </div>
            </div>
        `;
        document.body.appendChild(indicator);
    } else {
        const messageEl = document.getElementById('globalLoadingMessage');
        if (messageEl) {
            messageEl.textContent = message;
        }
        indicator.style.display = 'block';
    }
}

/**
 * Hide loading indicator
 */
function hideLoading() {
    const indicator = document.getElementById('globalLoadingIndicator');
    if (indicator) {
        indicator.style.display = 'none';
    }
}

/**
 * Show error message
 */
function showError(message) {
    if (!message) {
        console.error('showError called without message');
        return;
    }
    
    const alertHtml = `
        <div class="alert alert-danger alert-dismissible fade show" role="alert">
            <i class="fas fa-exclamation-triangle me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    // Try multiple locations to insert the error
    const main = document.querySelector('main');
    if (main) {
        main.insertAdjacentHTML('afterbegin', alertHtml);
    } else {
        // Fallback: try body or a container
        const body = document.body;
        const container = document.querySelector('.container, .container-fluid');
        const target = container || body;
        if (target) {
            target.insertAdjacentHTML('afterbegin', alertHtml);
        } else {
            // Last resort: use alert
            alert(message);
        }
    }
}

/**
 * Show success message
 */
function showSuccess(message) {
    const alertHtml = `
        <div class="alert alert-success alert-dismissible fade show" role="alert">
            <i class="fas fa-check-circle me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    // Insert at the top of the main content
    const main = document.querySelector('main');
    if (main) {
        main.insertAdjacentHTML('afterbegin', alertHtml);
    }
}

// NEW: Show toast notification (complementary to showSuccess/showError)
function showToast(message) {
    // Create toast element if it doesn't exist
    let toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.className = 'position-fixed top-0 end-0 p-3';
        toastContainer.style.zIndex = '9999';
        document.body.appendChild(toastContainer);
    }
    
    const toastId = 'toast-' + Date.now();
    const toastHtml = `
        <div id="${toastId}" class="toast align-items-center text-white bg-primary border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    
    // Show the toast
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement);
    toast.show();
    
    // Remove from DOM after hide
    toastElement.addEventListener('hidden.bs.toast', () => {
        toastElement.remove();
    });
}

/**
 * Refresh dashboard data
 * Note: Consolidated version - see later definition for full implementation
 */

/**
 * Update a stat card value
 */
function updateStatCard(cardId, value) {
    const card = document.getElementById(cardId);
    if (card) {
        card.textContent = value;
        // Add a subtle animation to show the update
        card.style.transform = 'scale(1.1)';
        setTimeout(() => {
            card.style.transform = 'scale(1)';
        }, 200);
    }
}

/**
 * Animate progress bars
 */
function animateProgressBars() {
    const progressBars = document.querySelectorAll('.progress-bar');
    progressBars.forEach(bar => {
        const targetWidth = bar.style.width;
        bar.style.width = '0%';
        setTimeout(() => {
            bar.style.width = targetWidth;
        }, 100);
    });
}

/**
 * Initialize progress bar animations when they come into view
 */
function initializeProgressAnimations() {
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const progressBar = entry.target.querySelector('.progress-bar');
                if (progressBar) {
                    const targetWidth = progressBar.dataset.width || progressBar.style.width;
                    progressBar.style.width = '0%';
                    setTimeout(() => {
                        progressBar.style.width = targetWidth;
                    }, 100);
                }
            }
        });
    });
    
    document.querySelectorAll('.progress').forEach(progress => {
        observer.observe(progress);
    });
}

/**
 * Format time duration
 */
function formatDuration(minutes) {
    if (minutes < 60) {
        return minutes + ' min';
    } else {
        const hours = Math.floor(minutes / 60);
        const mins = minutes % 60;
        return hours + 'h ' + mins + 'm';
    }
}

/**
 * Format date for display
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now - date);
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    
    if (diffDays === 1) {
        return 'Yesterday';
    } else if (diffDays < 7) {
        return diffDays + ' days ago';
    } else {
        return date.toLocaleDateString();
    }
}

/**
 * Refresh dashboard data in real-time
 */
function refreshDashboardData() {
    const userId = getCurrentUserId();
    if (!userId) return;
    
    fetch(`/api/dashboard_data/${userId}`)
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                console.error('Error refreshing dashboard:', data.error);
                return;
            }
            
            updateDashboardStats(data);
            updateProgressCharts(data);
        })
        .catch(error => {
            console.error('Error refreshing dashboard:', error);
        });
}

/**
 * Update dashboard statistics in real-time
 */
function updateDashboardStats(data) {
    // Update overall stats
    if (data.overall_stats) {
        updateStatCard('totalConcepts', data.overall_stats.total_concepts);
        updateStatCard('masteredConcepts', data.overall_stats.mastered_concepts);
        updateStatCard('masteryPercentage', Math.round(data.overall_stats.mastery_percentage) + '%');
        updateStatCard('averageMastery', Math.round(data.overall_stats.average_mastery) + '%');
    }
    
    // Update weekly stats
    if (data.weekly_stats) {
        updateStatCard('weeklyQuestions', data.weekly_stats.questions_attempted);
        updateStatCard('weeklyCorrect', data.weekly_stats.questions_correct);
        updateStatCard('weeklyAccuracy', Math.round(data.weekly_stats.accuracy_percentage) + '%');
        updateStatCard('weeklyTime', data.weekly_stats.time_spent_minutes + ' min');
    }
    
    // Update progress bars if available
    if (data.progress_records) {
        updateProgressBars(data.progress_records);
    }
}

/**
 * Update progress bars with new data
 */
function updateProgressBars(progressRecords) {
    progressRecords.forEach(progress => {
        const progressBar = document.querySelector(`[data-concept-id="${progress.concept_id}"] .progress-bar`);
        if (progressBar) {
            const percentage = Math.round(progress.mastery_probability * 100);
            progressBar.style.width = percentage + '%';
            progressBar.setAttribute('aria-valuenow', percentage);
            
            // Update progress text
            const progressText = progressBar.parentElement.nextElementSibling;
            if (progressText) {
                progressText.textContent = percentage + '%';
            }
        }
    });
}

/**
 * Update progress charts with new data
 */
function updateProgressCharts(data) {
    // Update mastery chart if it exists
    if (window.masteryChart && data.subject_mastery) {
        const subjects = Object.keys(data.subject_mastery);
        const masteryValues = subjects.map(subject => Math.round(data.subject_mastery[subject] * 100));
        
        window.masteryChart.data.labels = subjects;
        window.masteryChart.data.datasets[0].data = masteryValues;
        window.masteryChart.update();
    }
}

/**
 * Update progress in real-time after practice completion
 */
function updateProgressInRealTime(practiceData) {
    // Show a notification about progress update
    showProgressNotification(practiceData);
    
    // Refresh dashboard data immediately
    setTimeout(refreshDashboardData, 1000);
}

/**
 * Show progress notification
 */
function showProgressNotification(practiceData) {
    const notification = document.createElement('div');
    notification.className = 'alert alert-success alert-dismissible fade show position-fixed';
    notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    
    notification.innerHTML = `
        <i class="fas fa-chart-line me-2"></i>
        <strong>Progress Updated!</strong> Your mastery level has been updated based on your recent practice.
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

/**
 * Get current user ID from session or page data
 */
function getCurrentUserId() {
    // Try to get from a data attribute or global variable
    const userIdElement = document.querySelector('[data-user-id]');
    if (userIdElement) {
        return userIdElement.dataset.userId;
    }
    
    // Fallback: try to extract from URL or other sources
    const pathParts = window.location.pathname.split('/');
    if (pathParts.includes('dashboard') && pathParts.length > 2) {
        const potentialId = pathParts[pathParts.length - 1];
        if (!isNaN(potentialId)) {
            return potentialId;
        }
    }
    
    return null;
}

// ---------- Student Habit & Recommendation Widgets ----------

async function loadStudentHabitData() {
    const streakEl = document.getElementById('streakValue');
    const todayEl = document.getElementById('todayQuestionsValue');
    const weeklyList = document.getElementById('weeklyHabitList');
    const habitMsg = document.getElementById('habitMessage');
    if (!streakEl || !todayEl || !weeklyList) return;

    try {
        const resp = await fetch('/api/student/habit_data');
        if (!resp.ok) return;
        const data = await resp.json();

        streakEl.textContent = data.streak_days || 0;
        const goal = data.suggested_daily_goal || 10;
        todayEl.textContent = `${data.today_attempts || 0}/${goal}`;

        if (habitMsg) {
            if (data.streak_days >= 5) {
                habitMsg.textContent = `Amazing – you’re on a ${data.streak_days}-day streak. Keep it going today to strengthen long-term memory.`;
            } else if (data.streak_days >= 1) {
                habitMsg.textContent = `Nice start! Turn this ${data.streak_days}-day streak into a habit by answering a few questions daily.`;
            } else {
                habitMsg.textContent = 'Start a new streak today – even 10 quick questions are enough to get momentum.';
            }
        }

        weeklyList.innerHTML = '';
        (data.weekly || []).forEach(d => {
            const li = document.createElement('li');
            li.className = 'd-flex justify-content-between align-items-center mb-1';
            const dateLabel = new Date(d.date).toLocaleDateString(undefined, { weekday: 'short' });
            li.innerHTML = `
                <span>${dateLabel}</span>
                <span class="text-muted">${d.attempts} q • ${Math.round(d.accuracy)}%</span>
            `;
            weeklyList.appendChild(li);
        });
    } catch (e) {
        console.error('Failed to load student habit data', e);
    }
}

async function loadStudentRecommendations() {
    const container = document.getElementById('recommendationsContainer');
    const list = document.getElementById('recommendationsList');
    const loading = document.getElementById('recommendationsLoading');
    if (!container || !list) return;

    try {
        const resp = await fetch('/api/student/recommendations');
        const data = await resp.json();
        if (loading) loading.style.display = 'none';
        list.innerHTML = '';

        if (!resp.ok || !data.recommendations || data.recommendations.length === 0) {
            list.innerHTML = '<div class="text-muted small">No specific recommendations right now. Keep exploring your subjects.</div>';
            return;
        }

        data.recommendations.forEach(rec => {
            const div = document.createElement('div');
            div.className = 'mb-2 p-2 border rounded';
            const badge = rec.badge ? `<span class="badge bg-primary me-2">${rec.badge}</span>` : '';
            div.innerHTML = `
                <div class="d-flex justify-content-between align-items-start">
                    <div>
                        <div class="fw-bold">${badge}${rec.title}</div>
                        <div class="text-muted small mt-1">${rec.reason}</div>
                    </div>
                    ${rec.action_url ? `<a href="${rec.action_url}" class="btn btn-sm btn-outline-primary ms-2">Go</a>` : ''}
                </div>
            `;
            list.appendChild(div);
        });
    } catch (e) {
        console.error('Failed to load student recommendations', e);
        if (loading) {
            loading.textContent = 'Could not load recommendations right now.';
        }
    }
}

// ---------- Teacher live analytics ----------

async function loadTeacherAnalyticsLive() {
    const totalEl = document.getElementById('teacherTotalStudents');
    const activeEl = document.getElementById('teacherActiveStudents');
    const avgEl = document.getElementById('teacherClassAverage');
    if (!totalEl || !activeEl || !avgEl) return;

    try {
        const resp = await fetch('/api/teacher/analytics_data');
        if (!resp.ok) return;
        const data = await resp.json();

        totalEl.textContent = data.total_students ?? '-';
        activeEl.textContent = data.active_students ?? '-';
        avgEl.textContent = data.avg_mastery ? Math.round(data.avg_mastery) + '%' : '-';
    } catch (e) {
        console.error('Failed to load teacher analytics data', e);
    }
}

async function loadTeacherAtRiskStudents() {
    const list = document.getElementById('atRiskStudentsList');
    const meta = document.getElementById('atRiskMeta');
    if (!list) return;

    try {
        const resp = await fetch('/api/teacher/at_risk_students');
        const data = await resp.json();
        list.innerHTML = '';

        if (!resp.ok || !data.at_risk || data.at_risk.length === 0) {
            list.innerHTML = '<div class="text-muted small">No students are currently flagged as at-risk. 🎉</div>';
            if (meta) meta.textContent = '';
            return;
        }

        data.at_risk.slice(0, 5).forEach(s => {
            const item = document.createElement('a');
            item.href = `/teacher/student/${s.id}`;
            item.className = 'list-group-item list-group-item-action d-flex justify-content-between align-items-start';
            const daysText = s.days_inactive == null ? 'No recent activity' : `${s.days_inactive}d inactive`;
            item.innerHTML = `
                <div>
                    <div class="fw-bold">${s.name}</div>
                    <div class="text-muted small">${s.reasons.join(' • ')}</div>
                </div>
                <div class="text-end">
                    <div class="badge bg-danger mb-1">${Math.round(s.avg_mastery)}%</div>
                    <div class="text-muted small">${daysText}</div>
                </div>
            `;
            list.appendChild(item);
        });

        if (meta) {
            meta.textContent = `${data.at_risk.length} student(s) flagged`;
        }
    } catch (e) {
        console.error('Failed to load at-risk students', e);
        list.innerHTML = '<div class="text-muted small">Unable to load at-risk students right now.</div>';
        if (meta) meta.textContent = '';
    }
}

// Initialize animations when page loads
document.addEventListener('DOMContentLoaded', function() {
    setTimeout(() => {
        animateProgressBars();
        initializeProgressAnimations();
    }, 500);
    
    // Initialize chat widget
    initializeChatWidget();
});

// Chat Widget Functions
let chatSessionId = null;
let chatHistoryLoaded = false;

function initializeChatWidget() {
    if (window.EDUMIND_DISABLE_CHAT === true || document.body.dataset.chatDisabled === 'true') {
        const existingWidget = document.getElementById('chatWidget');
        if (existingWidget) {
            existingWidget.remove();
        }
        return;
    }
    // Check if chat widget exists
    const chatWidget = document.getElementById('chatWidget');
    if (!chatWidget) return;
    
    // Generate session ID (use user ID from page or default)
    const userId = getCurrentUserId() || 'user';
    chatSessionId = `chat_${userId}`;
    
    // Check if chat is available
    checkChatStatus();
    
    // Load chat history
    loadChatHistory();
    
    // Check chat status periodically (every 30 seconds)
    setInterval(checkChatStatus, 30000);
}

function checkChatStatus() {
    fetch('/api/chat/check_status')
        .then(response => response.json())
        .then(data => {
            const chatWidget = document.getElementById('chatWidget');
            if (chatWidget) {
                if (data.available === false) {
                    chatWidget.classList.add('disabled');
                    chatWidget.title = data.reason || 'Chat unavailable';
                } else {
                    chatWidget.classList.remove('disabled');
                    chatWidget.title = 'Chat with EduMind AI';
                }
            }
        })
        .catch(error => {
            console.error('Error checking chat status:', error);
        });
}

function toggleChat() {
    const chatWindow = document.getElementById('chatWindow');
    const chatToggle = document.getElementById('chatToggle');
    
    if (!chatWindow || !chatToggle) return;
    
    const isVisible = chatWindow.style.display !== 'none';
    
    if (isVisible) {
        chatWindow.style.display = 'none';
        chatToggle.classList.remove('active');
    } else {
        // Check if chat is disabled
        const chatWidget = document.getElementById('chatWidget');
        if (chatWidget && chatWidget.classList.contains('disabled')) {
            alert('Chat is currently unavailable. It is disabled during test sessions for students.');
            return;
        }
        
        chatWindow.style.display = 'flex';
        chatToggle.classList.add('active');
        
        // Load history if not loaded
        if (!chatHistoryLoaded) {
            loadChatHistory();
        }
        
        // Scroll to bottom
        scrollChatToBottom();
        
        // Focus input
        const chatInput = document.getElementById('chatInput');
        if (chatInput) {
            setTimeout(() => chatInput.focus(), 100);
        }
    }
}

function loadChatHistory() {
    if (chatHistoryLoaded) return;
    
    fetch(`/api/chat/history?session_id=${chatSessionId || 'default'}`)
        .then(response => response.json())
        .then(data => {
            if (data.history && data.history.length > 0) {
                const chatMessages = document.getElementById('chatMessages');
                if (chatMessages) {
                    // Clear initial message
                    chatMessages.innerHTML = '';
                    
                    // Add history
                    data.history.forEach(msg => {
                        addChatMessage(msg.message, 'user');
                        addChatMessage(msg.response, 'bot', false);
                    });
                }
            }
            chatHistoryLoaded = true;
        })
        .catch(error => {
            console.error('Error loading chat history:', error);
        });
}

function sendChatMessage() {
    const chatInput = document.getElementById('chatInput');
    if (!chatInput) return;
    
    const message = chatInput.value.trim();
    if (!message) return;
    
    // Check if chat is disabled
    const chatWidget = document.getElementById('chatWidget');
    if (chatWidget && chatWidget.classList.contains('disabled')) {
        alert('Chat is currently unavailable. It is disabled during test sessions for students.');
        return;
    }
    
    // Add user message to UI
    addChatMessage(message, 'user');
    chatInput.value = '';
    
    // Show typing indicator
    showTypingIndicator();
    
    // Send to server
    fetch('/api/chat/send', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            message: message,
            session_id: chatSessionId || 'default'
        })
    })
    .then(response => response.json())
    .then(data => {
        hideTypingIndicator();
        
        if (data.error) {
            if (data.disabled) {
                addChatMessage('Chat is disabled during test sessions. Please complete your test first.', 'bot', false);
                chatWidget.classList.add('disabled');
            } else {
                addChatMessage('Sorry, I encountered an error. Please try again.', 'bot', false);
            }
        } else {
            addChatMessage(data.response, 'bot', false);
        }
    })
    .catch(error => {
        hideTypingIndicator();
        console.error('Error sending chat message:', error);
        addChatMessage('Sorry, I encountered an error. Please try again.', 'bot', false);
    });
}

function addChatMessage(message, type, scroll = true) {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${type}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    if (type === 'bot') {
        contentDiv.innerHTML = `<i class="fas fa-robot me-2"></i>${escapeHtml(message)}`;
    } else {
        contentDiv.textContent = message;
    }
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    if (scroll) {
        scrollChatToBottom();
    }
}

function showTypingIndicator() {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;
    
    const typingDiv = document.createElement('div');
    typingDiv.id = 'typingIndicator';
    typingDiv.className = 'chat-message bot-message';
    typingDiv.innerHTML = `
        <div class="message-content">
            <i class="fas fa-robot me-2"></i>
            <span class="typing-dots">
                <span>.</span><span>.</span><span>.</span>
            </span>
        </div>
    `;
    chatMessages.appendChild(typingDiv);
    scrollChatToBottom();
}

function hideTypingIndicator() {
    const typingIndicator = document.getElementById('typingIndicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

function scrollChatToBottom() {
    const chatMessages = document.getElementById('chatMessages');
    if (chatMessages) {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
}

function handleChatEnter(event) {
    if (event.key === 'Enter') {
        sendChatMessage();
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**

 * Chat Widget Functions
 */

// Toggle chat window visibility
function toggleChat() {
    const chatWindow = document.getElementById('chatWindow');
    const chatToggle = document.getElementById('chatToggle');
    
    if (chatWindow.style.display === 'none' || !chatWindow.style.display) {
        chatWindow.style.display = 'flex';
        chatToggle.style.display = 'none';
        
        // Focus on input
        const chatInput = document.getElementById('chatInput');
        if (chatInput) {
            chatInput.focus();
        }
        
        // Load chat history if not loaded
        if (!window.chatHistoryLoaded) {
            loadChatHistory();
            window.chatHistoryLoaded = true;
        }
    } else {
        chatWindow.style.display = 'none';
        chatToggle.style.display = 'flex';
    }
}

// Handle Enter key in chat input
function handleChatEnter(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendChatMessage();
    }
}

// Send chat message
function sendChatMessage() {
    const chatInput = document.getElementById('chatInput');
    const message = chatInput.value.trim();
    
    if (!message) {
        return;
    }
    
    // Clear input
    chatInput.value = '';
    
    // Add user message to chat
    addChatMessage(message, 'user');
    
    // Show typing indicator
    showTypingIndicator();
    
    // Send to backend
    fetch('/api/chat/send', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            message: message
        })
    })
    .then(response => response.json())
    .then(data => {
        hideTypingIndicator();
        
        if (data.error) {
            addChatMessage('Sorry, I encountered an error: ' + data.error, 'bot');
        } else {
            addChatMessage(data.response, 'bot');
        }
    })
    .catch(error => {
        console.error('Error sending chat message:', error);
        hideTypingIndicator();
        addChatMessage('Sorry, I could not process your message. Please try again.', 'bot');
    });
}

// Add message to chat window
function addChatMessage(message, sender) {
    const chatMessages = document.getElementById('chatMessages');
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${sender}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    if (sender === 'bot') {
        contentDiv.innerHTML = `<i class="fas fa-robot me-2"></i>${message}`;
    } else {
        contentDiv.textContent = message;
    }
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Show typing indicator
function showTypingIndicator() {
    const chatMessages = document.getElementById('chatMessages');
    
    const typingDiv = document.createElement('div');
    typingDiv.id = 'typingIndicator';
    typingDiv.className = 'chat-message bot-message';
    typingDiv.innerHTML = `
        <div class="message-content">
            <i class="fas fa-robot me-2"></i>
            <span class="typing-dots">
                <span>.</span><span>.</span><span>.</span>
            </span>
            <small class="d-block mt-1 text-muted">Thinking... (first response may take 10-30 seconds)</small>
        </div>
    `;
    
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Hide typing indicator
function hideTypingIndicator() {
    const typingIndicator = document.getElementById('typingIndicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

// Load chat history
function loadChatHistory() {
    fetch('/api/chat/history')
        .then(response => response.json())
        .then(data => {
            if (data.history && data.history.length > 0) {
                const chatMessages = document.getElementById('chatMessages');
                // Clear welcome message
                chatMessages.innerHTML = '';
                
                // Add history messages
                data.history.forEach(msg => {
                    addChatMessage(msg.message, 'user');
                    addChatMessage(msg.response, 'bot');
                });
            }
        })
        .catch(error => {
            console.error('Error loading chat history:', error);
        });
}

// Get current user ID from body data attribute
function getCurrentUserId() {
    const body = document.body;
    return body.dataset.userId || null;
}

// Clear chat history
function clearChat() {
    // Show confirmation dialog
    if (!confirm('Are you sure you want to clear the chat history? This will remove all messages from the current conversation.')) {
        return;
    }
    
    const chatMessages = document.getElementById('chatMessages');
    
    // Show loading state
    const originalContent = chatMessages.innerHTML;
    chatMessages.innerHTML = `
        <div class="text-center py-4">
            <div class="spinner-border text-primary mb-2" role="status">
                <span class="visually-hidden">Clearing...</span>
            </div>
            <p class="text-muted">Clearing chat history...</p>
        </div>
    `;
    
    // Clear from server (database)
    fetch('/api/chat/clear', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Clear all messages from UI
            chatMessages.innerHTML = '';
            
            // Add welcome message back
            const welcomeMessage = document.createElement('div');
            welcomeMessage.className = 'chat-message bot-message';
            welcomeMessage.innerHTML = `
                <div class="message-content">
                    <i class="fas fa-robot me-2"></i>
                    Hello! I'm EduMind AI, your learning assistant. How can I help you today?
                </div>
            `;
            chatMessages.appendChild(welcomeMessage);
            
            // Reset chat history loaded flag
            window.chatHistoryLoaded = false;
            
            // Show success message
            showToast(`✅ Chat cleared! (${data.deleted_count} messages removed)`);
        } else {
            // Restore original content on error
            chatMessages.innerHTML = originalContent;
            showToast('❌ Failed to clear chat history');
        }
    })
    .catch(error => {
        console.error('Error clearing chat history:', error);
        // Restore original content on error
        chatMessages.innerHTML = originalContent;
        showToast('❌ Error clearing chat history');
    });
}


// IMPROVED Clear chat history function with better error handling
function clearChatImproved() {
    console.log('clearChat() called');
    
    // Show confirmation dialog
    if (!confirm('Are you sure you want to clear the chat history? This will remove all messages from the current conversation.')) {
        console.log('User cancelled clear operation');
        return;
    }

    console.log('User confirmed, proceeding with clear...');
    const chatMessages = document.getElementById('chatMessages');
    
    if (!chatMessages) {
        console.error('chatMessages element not found!');
        alert('Error: Chat messages container not found');
        return;
    }
    
    // Show loading state
    const originalContent = chatMessages.innerHTML;
    chatMessages.innerHTML = `
        <div class="text-center py-4">
            <div class="spinner-border text-primary mb-2" role="status">
                <span class="visually-hidden">Clearing...</span>
            </div>
            <p class="text-muted">Clearing chat history...</p>
        </div>
    `;

    console.log('Sending clear request to server...');
    
    // Clear from server (database)
    fetch('/api/chat/clear', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        credentials: 'same-origin'  // Ensure cookies are sent
    })
    .then(response => {
        console.log('Server response status:', response.status);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return response.json();
    })
    .then(data => {
        console.log('Server response data:', data);
        
        if (data.success) {
            // Clear all messages from UI
            chatMessages.innerHTML = '';

            // Add welcome message back
            const welcomeMessage = document.createElement('div');
            welcomeMessage.className = 'chat-message bot-message';
            welcomeMessage.innerHTML = `
                <div class="message-content">
                    <i class="fas fa-robot me-2"></i>
                    Hello! I'm EduMind AI, your learning assistant. How can I help you today?
                </div>
            `;
            chatMessages.appendChild(welcomeMessage);

            // Reset chat history loaded flag
            window.chatHistoryLoaded = false;

            console.log(`Successfully cleared ${data.deleted_count} messages`);
            
            // Show success message
            if (typeof showToast === 'function') {
                showToast(`✅ Chat cleared! (${data.deleted_count} messages removed)`);
            } else {
                alert(`Chat cleared! (${data.deleted_count} messages removed)`);
            }
        } else {
            console.error('Server returned success=false:', data);
            // Restore original content on error
            chatMessages.innerHTML = originalContent;
            if (typeof showToast === 'function') {
                showToast('❌ Failed to clear chat history');
            } else {
                alert('Failed to clear chat history');
            }
        }
    })
    .catch(error => {
        console.error('Error clearing chat history:', error);
        // Restore original content on error
        chatMessages.innerHTML = originalContent;
        const errorMsg = 'Error clearing chat history: ' + error.message;
        if (typeof showToast === 'function') {
            showToast('❌ ' + errorMsg);
        } else {
            alert(errorMsg);
        }
    });
}

// Override the old clearChat with the improved version
if (typeof clearChat !== 'undefined') {
    console.log('Replacing old clearChat function with improved version');
}
clearChat = clearChatImproved;


// ============================================================================
// CLEAR CHAT FUNCTION - SIMPLE WORKING VERSION
// ============================================================================

window.clearChatHistory = function() {
    console.log('🗑️ Clear chat initiated');
    
    // Confirm with user
    if (!confirm('Are you sure you want to clear all chat messages?')) {
        console.log('❌ User cancelled');
        return;
    }
    
    console.log('✅ User confirmed, clearing...');
    
    // Get chat messages container
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) {
        console.error('❌ Chat messages container not found!');
        alert('Error: Cannot find chat messages');
        return;
    }
    
    // Save original content in case of error
    const originalHTML = chatMessages.innerHTML;
    
    // Show loading
    chatMessages.innerHTML = `
        <div class="text-center py-4">
            <div class="spinner-border text-primary" role="status"></div>
            <p class="mt-2">Clearing chat...</p>
        </div>
    `;
    
    console.log('📤 Sending DELETE request to server...');
    
    // Call backend API
    fetch('/api/chat/clear', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        credentials: 'same-origin'
    })
    .then(response => {
        console.log('📥 Response status:', response.status);
        
        if (!response.ok) {
            throw new Error('Server returned ' + response.status);
        }
        
        return response.json();
    })
    .then(data => {
        console.log('📥 Response data:', data);
        
        if (data.success) {
            // SUCCESS - Clear UI and show welcome message
            console.log('✅ Success! Cleared', data.deleted_count, 'messages');
            
            chatMessages.innerHTML = `
                <div class="chat-message bot-message">
                    <div class="message-content">
                        <i class="fas fa-robot me-2"></i>
                        Hello! I'm EduMind AI, your learning assistant. How can I help you today?
                    </div>
                </div>
            `;
            
            // Reset flag
            window.chatHistoryLoaded = false;
            
            // Show success message
            alert('✅ Chat cleared! Removed ' + data.deleted_count + ' messages.');
            
        } else {
            // FAILURE - Restore original
            console.error('❌ Server returned success=false');
            chatMessages.innerHTML = originalHTML;
            alert('❌ Failed to clear chat: ' + (data.error || 'Unknown error'));
        }
    })
    .catch(error => {
        // ERROR - Restore original
        console.error('❌ Error:', error);
        chatMessages.innerHTML = originalHTML;
        alert('❌ Error clearing chat: ' + error.message);
    });
};

// Override any existing clearChat function
window.clearChat = window.clearChatHistory;

console.log('✅ Clear chat function loaded and ready!');
