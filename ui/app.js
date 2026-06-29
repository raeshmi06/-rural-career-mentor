// State management
let userId = localStorage.getItem('rm_user_id') || `u-${generateUUID()}`;
localStorage.setItem('rm_user_id', userId);
let sessionId = null;
let currentLanguage = 'English';
let selectedRating = 0;

// Job trends database matching agent.py
const trendsDb = {
    agriculture: {
        title: "🌾 Modern Agriculture",
        outlook: "High — PM-KISAN, Digital Agriculture Mission driving demand",
        salary: "₹12,000 – ₹35,000 / month",
        jobs: [
            "Precision Agriculture Technician",
            "Agricultural Drone Operator",
            "Organic Farming Consultant",
            "FPO Manager",
            "Soil Health Card Technician"
        ],
        employers: "FPOs, Agri-startups, KVKs, State Agriculture Depts"
    },
    healthcare: {
        title: "Community Healthcare",
        outlook: "Very High — Ayushman Bharat expanding 1.5 lakh Health & Wellness Centres",
        salary: "₹10,000 – ₹28,000 / month",
        jobs: [
            "Community Health Worker (ASHA)",
            "ABHA Facilitator",
            "Rural Medical Assistant",
            "Pharmacy Assistant",
            "Telemedicine Coordinator"
        ],
        employers: "PHCs, CHCs, Telemedicine platforms, Health NGOs"
    },
    it: {
        title: "💻 IT & Digital Services",
        outlook: "High — Digital India, PM-WANI, BharatNet rural fiber expansion",
        salary: "₹12,000 – ₹30,000 / month",
        jobs: [
            "Data Entry Operator",
            "Common Service Centre (CSC) Operator",
            "Cyber Cafe Entrepreneur",
            "Solar PV Installer (Digital integration)",
            "Rural BPO Associate"
        ],
        employers: "CSCs, Digital Seva Kendras, Tech startups, Rural BPOs"
    },
    education: {
        title: "📚 Teaching & Education",
        outlook: "Steady — NEP 2020 promoting early education and vocational skills",
        salary: "₹8,000 – ₹22,000 / month",
        jobs: [
            "Primary School Tutor",
            "Anganwadi Helper",
            "Digital Literacy Trainer",
            "Sports Coach",
            "Skill Development Instructor"
        ],
        employers: "Rural schools, Anganwadi centers, NGO tutoring programs"
    }
};

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    initTabs();
    initOnboardingForm();
    initChatHandlers();
    initTrendsTab();
    initFeedbackWidget();
});

// UUID Generator helper
function generateUUID() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
        const r = Math.random() * 16 | 0, v = c == 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
    });
}

// Navigation Tabs
function initTabs() {
    const navButtons = document.querySelectorAll('.nav-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    const pageTitle = document.getElementById('page-title');

    navButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabId = btn.getAttribute('data-tab');
            
            navButtons.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));

            btn.classList.add('active');
            document.getElementById(`tab-${tabId}`).classList.add('active');

            // Update header title based on active tab
            switch(tabId) {
                case 'mentor': pageTitle.textContent = "Personalized Career Mentor"; break;
                case 'trends': pageTitle.textContent = "Rural Job Market Trends"; break;
                case 'skills': pageTitle.textContent = "Skill Development Centers"; break;
                case 'architecture': pageTitle.textContent = "ADK System Architecture"; break;
            }
        });
    });
}

// Form & Onboarding
function initOnboardingForm() {
    const form = document.getElementById('onboarding-form');
    const onboardingCard = document.getElementById('onboarding-card');
    const chatContainer = document.getElementById('chat-container');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const name = document.getElementById('student-name').value;
        const education = document.getElementById('student-education').value;
        const state = document.getElementById('student-state').value;
        const interest = document.getElementById('student-interest').value;
        const language = document.getElementById('student-language').value;
        const notes = document.getElementById('student-notes').value;

        currentLanguage = language;
        
        // Hide form, show chat
        onboardingCard.classList.add('hidden');
        chatContainer.classList.remove('hidden');
        document.getElementById('chat-student-name').textContent = `Roadmap for ${name}`;

        // Populate badges
        const tagsBox = document.getElementById('profile-tags-container');
        tagsBox.innerHTML = `
            <span class="badge">🏫 ${education}</span>
            <span class="badge">📍 ${state}</span>
            <span class="badge">🌐 ${language}</span>
        `;

        // Start session on server
        addMessage('system', 'Initializing workflow session...');
        try {
            const sessionResponse = await fetch(`/apps/app/users/${userId}/sessions`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    state: {
                        preferred_language: language,
                        visit_count: 1
                    }
                })
            });
            const sessionData = await sessionResponse.json();
            sessionId = sessionData.id;
        } catch (err) {
            console.error('Failed to create session:', err);
            // Fallback session ID in case API fails
            sessionId = `s-${generateUUID()}`;
        }

        // Build first query prompt
        let initialPrompt = `Hello, my name is ${name}. I completed ${education} and live in ${state}. I have an interest in ${interest}. Preferred language: ${language}.`;
        if (notes.trim()) {
            initialPrompt += ` Additional details: ${notes}`;
        }
        initialPrompt += ` Please run the security checkpoint, evaluate my skills, and map a career roadmap for me.`;

        // Send to agent
        await sendUserMessage(initialPrompt);
    });

    document.getElementById('reset-onboarding').addEventListener('click', () => {
        form.reset();
        onboardingCard.classList.remove('hidden');
        chatContainer.classList.add('hidden');
        document.getElementById('chat-messages-box').innerHTML = `
            <div class="message system-message">
                <div class="msg-avatar">🤖</div>
                <div class="msg-content">
                    <p>AI Career Mentor is initializing the workflow graph...</p>
                </div>
            </div>
        `;
        sessionId = null;
    });
}

// Chat UI & Input handlers
function initChatHandlers() {
    const chatInput = document.getElementById('chat-input');
    const sendBtn = document.getElementById('chat-send-btn');

    const handleSend = async () => {
        const text = chatInput.value.trim();
        if (!text) return;

        chatInput.value = '';
        await sendUserMessage(text);
    };

    sendBtn.addEventListener('click', handleSend);
    chatInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') handleSend();
    });
}

// Add message element to chat window
function addMessage(sender, text) {
    const chatBox = document.getElementById('chat-messages-box');
    const messageDiv = document.createElement('div');
    messageDiv.classList.add('message', `${sender}-message`);

    const avatar = document.createElement('div');
    avatar.classList.add('msg-avatar');
    avatar.textContent = sender === 'user' ? '🧑' : (sender === 'system' ? '⚙️' : '🤖');

    const content = document.createElement('div');
    content.classList.add('msg-content');
    
    // Parse markdown to HTML for assistant responses
    if (sender === 'assistant') {
        content.innerHTML = renderMarkdown(text);
    } else {
        const p = document.createElement('p');
        p.textContent = text;
        content.appendChild(p);
    }

    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);
    chatBox.appendChild(messageDiv);
    chatBox.scrollTop = chatBox.scrollHeight;

    return content;
}

// Stream query response from ADK API
async function sendUserMessage(messageText) {
    // Add user message to display
    addMessage('user', messageText);

    // Create placeholder for streaming assistant response
    const responseBox = addMessage('assistant', 'Generating recommendations...');
    responseBox.textContent = ''; // clear text

    try {
        const response = await fetch('/run_sse', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                app_name: 'app',
                user_id: userId,
                session_id: sessionId,
                new_message: {
                    role: 'user',
                    parts: [{ text: messageText }]
                },
                streaming: true
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! Status: ${response.status}`);
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';
        let fullResponseText = '';

        while (true) {
            const { value, done } = await reader.read();
            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split('\n');
            buffer = lines.pop(); // keep last incomplete line

            for (const line of lines) {
                if (line.trim().startsWith('data: ')) {
                    const dataStr = line.trim().slice(6);
                    if (dataStr) {
                        try {
                            const event = JSON.parse(dataStr);
                            if (event.content && event.content.parts) {
                                const chunkText = event.content.parts.map(p => p.text).join('');
                                fullResponseText += chunkText;
                                // Render markdown real-time
                                responseBox.innerHTML = renderMarkdown(fullResponseText);
                                document.getElementById('chat-messages-box').scrollTop = document.getElementById('chat-messages-box').scrollHeight;
                            }
                        } catch (err) {
                            console.error('Failed to parse line JSON:', err);
                        }
                    }
                }
            }
        }
    } catch (error) {
        console.error('Streaming failed:', error);
        responseBox.innerHTML = `<p style="color:var(--accent-red)">⚠️ Error connecting to the Career Mentor Agent. Please make sure the backend server is running and try again.</p>`;
    }
}

// Section icon map — picks an emoji based on heading keywords
function getSectionIcon(heading) {
    const h = heading.toLowerCase();
    if (h.includes('career') || h.includes('path') || h.includes('roadmap')) return '🎯';
    if (h.includes('skill') || h.includes('learn') || h.includes('training')) return '📚';
    if (h.includes('salary') || h.includes('income') || h.includes('earn') || h.includes('pay')) return '💰';
    if (h.includes('scheme') || h.includes('government') || h.includes('yojana') || h.includes('programme')) return '🏛️';
    if (h.includes('step') || h.includes('action') || h.includes('plan') || h.includes('next')) return '🚀';
    if (h.includes('job') || h.includes('employ') || h.includes('work') || h.includes('role')) return '💼';
    if (h.includes('certif') || h.includes('course') || h.includes('qualif')) return '🎓';
    if (h.includes('district') || h.includes('local') || h.includes('center') || h.includes('near')) return '📍';
    if (h.includes('health') || h.includes('medical')) return '🏥';
    if (h.includes('agri') || h.includes('farm') || h.includes('crop')) return '🌾';
    if (h.includes('digital') || h.includes('tech') || h.includes('it') || h.includes('computer')) return '💻';
    if (h.includes('summary') || h.includes('overview') || h.includes('profile')) return '📋';
    if (h.includes('warning') || h.includes('note') || h.includes('important')) return '⚠️';
    return '✨';
}

// Section colour class map
function getSectionAccent(index) {
    const accents = ['emerald', 'violet', 'blue', 'amber', 'rose', 'cyan', 'emerald', 'violet'];
    return accents[index % accents.length];
}

// Bullet emoji picker — returns a relevant emoji based on item content
function getBulletEmoji(text) {
    const t = text.toLowerCase();
    if (t.includes('salary') || t.includes('income') || t.includes('earn') || t.includes('₹') || t.includes('pay') || t.includes('stipend')) return '💰';
    if (t.includes('job') || t.includes('role') || t.includes('position') || t.includes('employ') || t.includes('work') || t.includes('career')) return '💼';
    if (t.includes('course') || t.includes('certif') || t.includes('train') || t.includes('skill') || t.includes('learn') || t.includes('qualif') || t.includes('pmkvy')) return '📚';
    if (t.includes('government') || t.includes('scheme') || t.includes('yojana') || t.includes('programme') || t.includes('policy') || t.includes('ministry')) return '🏛️';
    if (t.includes('health') || t.includes('medical') || t.includes('hospital') || t.includes('doctor') || t.includes('nurse') || t.includes('asha')) return '🏥';
    if (t.includes('agri') || t.includes('farm') || t.includes('crop') || t.includes('soil') || t.includes('kisan') || t.includes('field')) return '🌾';
    if (t.includes('digital') || t.includes('tech') || t.includes('computer') || t.includes('internet') || t.includes('software') || t.includes('it ') || t.includes('csc')) return '💻';
    if (t.includes('district') || t.includes('village') || t.includes('local') || t.includes('center') || t.includes('near') || t.includes('location')) return '📍';
    if (t.includes('contact') || t.includes('apply') || t.includes('register') || t.includes('enroll') || t.includes('visit') || t.includes('call')) return '📞';
    if (t.includes('document') || t.includes('certificate') || t.includes('id') || t.includes('aadhar') || t.includes('proof')) return '📄';
    if (t.includes('step') || t.includes('first') || t.includes('next') || t.includes('then') || t.includes('finally') || t.includes('start')) return '🚀';
    if (t.includes('time') || t.includes('month') || t.includes('week') || t.includes('day') || t.includes('year') || t.includes('duration')) return '⏰';
    if (t.includes('tip') || t.includes('advice') || t.includes('suggest') || t.includes('recommend') || t.includes('note') || t.includes('important')) return '💡';
    if (t.includes('benefit') || t.includes('advantage') || t.includes('opportunity') || t.includes('growth') || t.includes('future')) return '🌟';
    if (t.includes('transport') || t.includes('bus') || t.includes('train') || t.includes('travel') || t.includes('road')) return '🚌';
    if (t.includes('bank') || t.includes('loan') || t.includes('finance') || t.includes('money') || t.includes('fund')) return '🏦';
    return '✅';
}

// Rich Markdown → Beautiful HTML renderer
function renderMarkdown(text) {
    if (!text) return '';

    const lines = text.split('\n');
    let html = '';
    let inSection = false;
    let inList = false;
    let inOrderedList = false;
    let sectionIndex = 0;
    let listItems = [];

    const flushList = () => {
        if (inList && listItems.length > 0) {
            html += `<ul class="rm-list">${listItems.map(item =>
                `<li class="rm-list-item"><span class="rm-bullet">${getBulletEmoji(item)}</span><span>${item}</span></li>`
            ).join('')}</ul>`;
            listItems = [];
            inList = false;
        }
        if (inOrderedList && listItems.length > 0) {
            html += `<ol class="rm-ordered-list">${listItems.map((item, i) =>
                `<li class="rm-step-item"><span class="rm-step-num">${i + 1}</span><span>${item}</span></li>`
            ).join('')}</ol>`;
            listItems = [];
            inOrderedList = false;
        }
    };

    const closeSection = () => {
        if (inSection) {
            flushList();
            html += `</div></div>`;
            inSection = false;
        }
    };

    const parseInline = (str) => str
        .replace(/\*\*(.*?)\*\*/g, '<strong class="rm-bold">$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`(.*?)`/g, '<code class="rm-code">$1</code>')
        .replace(/₹[\d,\-\s]+(?:\/\s*month|\/\s*year|\/\s*day|per month|per year)?/gi,
            m => `<span class="rm-chip rm-chip-green">${m}</span>`)
        .replace(/\b(PMKVY|PM-KISAN|MGNREGA|NHM|KVK|CSC|NEP|ABHA|FPO|BPO|ANM|ASHA)\b/g,
            m => `<span class="rm-chip rm-chip-blue">${m}</span>`);

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        const trimmed = line.trim();

        // H1 — main title
        if (/^# /.test(trimmed)) {
            closeSection();
            const title = trimmed.replace(/^# /, '');
            html += `<div class="rm-title"><span class="rm-title-icon">🌱</span>${parseInline(title)}</div>`;
            continue;
        }

        // H2 — section card
        if (/^## /.test(trimmed)) {
            closeSection();
            const heading = trimmed.replace(/^## /, '');
            const icon = getSectionIcon(heading);
            const accent = getSectionAccent(sectionIndex++);
            html += `<div class="rm-section rm-section-${accent}">
                        <div class="rm-section-header">
                            <span class="rm-section-icon">${icon}</span>
                            <span class="rm-section-title">${parseInline(heading)}</span>
                        </div>
                        <div class="rm-section-body">`;
            inSection = true;
            continue;
        }

        // H3 — sub-heading inside section
        if (/^### /.test(trimmed)) {
            flushList();
            const heading = trimmed.replace(/^### /, '');
            html += `<div class="rm-subheading">${parseInline(heading)}</div>`;
            continue;
        }

        // Ordered list
        if (/^\d+\.\s/.test(trimmed)) {
            if (inList) flushList();
            inOrderedList = true;
            listItems.push(parseInline(trimmed.replace(/^\d+\.\s+/, '')));
            continue;
        }

        // Unordered list
        if (/^[-*•]\s/.test(trimmed)) {
            if (inOrderedList) flushList();
            inList = true;
            listItems.push(parseInline(trimmed.replace(/^[-*•]\s+/, '')));
            continue;
        }

        // Horizontal rule — divider
        if (/^---+$/.test(trimmed)) {
            flushList();
            html += `<hr class="rm-divider">`;
            continue;
        }

        // Empty line — paragraph break
        if (trimmed === '') {
            flushList();
            html += `<div class="rm-spacer"></div>`;
            continue;
        }

        // Plain paragraph text
        flushList();
        if (trimmed) {
            html += `<p class="rm-para">${parseInline(trimmed)}</p>`;
        }
    }

    closeSection();
    flushList();

    return `<div class="rm-output">${html}</div>`;
}

// Trends tab explorer
function initTrendsTab() {
    const tabBtns = document.querySelectorAll('.trend-tab-btn');
    const detailsBox = document.getElementById('trend-details-box');

    const renderSectorTrends = (sectorKey) => {
        const sector = trendsDb[sectorKey];
        detailsBox.innerHTML = `
            <div class="trend-grid">
                <div class="trend-section">
                    <h4>🔥 Trending Careers in ${sector.title}</h4>
                    <div class="trend-list">
                        ${sector.jobs.map(job => `
                            <div class="trend-item">
                                <strong>💼 ${job}</strong>
                                <p style="font-size:0.8rem; color:var(--text-secondary); margin-top:0.25rem;">Requires: 10th-12th pass, vocational certification</p>
                            </div>
                        `).join('')}
                    </div>
                </div>
                <div class="trend-stats">
                    <div class="stat-item">
                        <span style="font-size:0.8rem; color:var(--text-secondary);">Market Growth Outlook</span>
                        <div class="stat-val" style="font-size:1.15rem; margin-top:0.25rem;">${sector.outlook}</div>
                    </div>
                    <div class="stat-item">
                        <span style="font-size:0.8rem; color:var(--text-secondary);">Avg. Local Salary Range</span>
                        <div class="stat-val">${sector.salary}</div>
                    </div>
                    <div class="stat-item">
                        <span style="font-size:0.8rem; color:var(--text-secondary);">Key Employers</span>
                        <div style="font-size:0.85rem; margin-top:0.25rem; font-weight:500;">${sector.employers}</div>
                    </div>
                </div>
            </div>
        `;
    };

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            const sector = btn.getAttribute('data-sector');
            renderSectorTrends(sector);
        });
    });

    // Load initial
    renderSectorTrends('agriculture');
}

// Feedback widget logic
function initFeedbackWidget() {
    const toggleBtn = document.getElementById('feedback-toggle-btn');
    const panel = document.getElementById('feedback-panel');
    const stars = document.querySelectorAll('.feedback-rating .star');
    const submitBtn = document.getElementById('feedback-submit-btn');
    const feedbackText = document.getElementById('feedback-text');

    toggleBtn.addEventListener('click', () => {
        panel.classList.toggle('hidden');
    });

    stars.forEach(star => {
        star.addEventListener('click', () => {
            selectedRating = parseInt(star.getAttribute('data-rating'));
            stars.forEach((s, idx) => {
                if (idx < selectedRating) {
                    s.classList.add('selected');
                } else {
                    s.classList.remove('selected');
                }
            });
        });
    });

    submitBtn.addEventListener('click', async () => {
        const text = feedbackText.value.trim();
        if (!text) return;

        submitBtn.disabled = true;
        submitBtn.textContent = 'Submitting...';

        try {
            await fetch('/feedback', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    rating: selectedRating,
                    text: text,
                    user_id: userId
                })
            });

            feedbackText.value = '';
            stars.forEach(s => s.classList.remove('selected'));
            selectedRating = 0;
            panel.classList.add('hidden');
            alert('Thank you for your valuable feedback!');
        } catch (err) {
            console.error('Feedback submit failed:', err);
            alert('Failed to submit feedback. Please try again.');
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = 'Submit Feedback';
        }
    });
}
