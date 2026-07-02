/* ═══════════════════════════════════════════════════════════
   CareerAI — Dashboard Application Logic
   ═══════════════════════════════════════════════════════════ */

// ═══════════════════════════════════════
// DATA
// ═══════════════════════════════════════

const SKILLS_DATA = {
    tier1: [
        { name: "Python (Advanced)", level: "unknown", target: "Expert" },
        { name: "Transformer Architecture", level: "unknown", target: "Expert" },
        { name: "PyTorch / JAX", level: "unknown", target: "Advanced" },
        { name: "Hugging Face Ecosystem", level: "unknown", target: "Advanced" },
        { name: "RAG Systems", level: "unknown", target: "Expert" },
        { name: "Fine-Tuning (LoRA/QLoRA)", level: "unknown", target: "Expert" },
        { name: "Prompt Engineering", level: "unknown", target: "Expert" },
    ],
    tier2: [
        { name: "Agentic AI (LangGraph)", level: "unknown", target: "Expert" },
        { name: "MCP / Tool Use", level: "unknown", target: "Advanced" },
        { name: "Vector Databases", level: "unknown", target: "Advanced" },
        { name: "Embedding Models", level: "unknown", target: "Advanced" },
        { name: "LLM Evaluation", level: "unknown", target: "Expert" },
        { name: "Guardrails & Safety", level: "unknown", target: "Advanced" },
        { name: "LangChain / LlamaIndex", level: "unknown", target: "Advanced" },
    ],
    tier3: [
        { name: "RLHF / DPO", level: "unknown", target: "Intermediate" },
        { name: "Quantization (GPTQ/GGUF)", level: "unknown", target: "Intermediate" },
        { name: "Inference Optimization", level: "unknown", target: "Advanced" },
        { name: "Multi-Modal Models", level: "unknown", target: "Intermediate" },
        { name: "Distributed Training", level: "unknown", target: "Intermediate" },
        { name: "Research Paper Reading", level: "unknown", target: "Advanced" },
        { name: "MLOps / Model Registry", level: "unknown", target: "Intermediate" },
    ],
    tier4: [
        { name: "Docker / Kubernetes", level: "unknown", target: "Intermediate" },
        { name: "FastAPI / REST APIs", level: "unknown", target: "Advanced" },
        { name: "PostgreSQL", level: "unknown", target: "Intermediate" },
        { name: "CI/CD (GitHub Actions)", level: "unknown", target: "Intermediate" },
        { name: "Cloud (AWS/GCP)", level: "unknown", target: "Intermediate" },
        { name: "Git / Version Control", level: "unknown", target: "Advanced" },
        { name: "Linux / CLI", level: "unknown", target: "Intermediate" },
    ],
};

const COMPANIES = {
    tier1: ["OpenAI", "Anthropic", "Google DeepMind", "Meta FAIR", "xAI", "Mistral AI", "Cohere"],
    tier2: ["Google", "Microsoft", "Amazon (AGI)", "Apple", "NVIDIA", "Meta", "Netflix"],
    tier3: ["Anyscale", "Modal", "Weights & Biases", "Hugging Face", "Pinecone", "LangChain", "Vercel AI", "Databricks"],
};

const SALARY_DATA = [
    { label: "Junior (0-2y)", range: "$130K–$200K", percent: 33, color: "#60a5fa" },
    { label: "Mid (2-5y)", range: "$180K–$350K", percent: 58, color: "#818cf8" },
    { label: "Senior (5-8y)", range: "$250K–$500K", percent: 83, color: "#a78bfa" },
    { label: "Staff+ (8y+)", range: "$400K–$800K+", percent: 100, color: "#c084fc" },
];

const HOT_SKILLS = [
    { name: "RAG Architecture", color: "#3b82f6", bg: "rgba(59,130,246,0.15)" },
    { name: "Agentic AI", color: "#8b5cf6", bg: "rgba(139,92,246,0.15)" },
    { name: "Fine-Tuning", color: "#f97316", bg: "rgba(249,115,22,0.15)" },
    { name: "LangGraph", color: "#a78bfa", bg: "rgba(167,139,250,0.15)" },
    { name: "MCP Protocol", color: "#60a5fa", bg: "rgba(96,165,250,0.15)" },
    { name: "Prompt Engineering", color: "#4ade80", bg: "rgba(74,222,128,0.15)" },
    { name: "LLM Evaluation", color: "#fbbf24", bg: "rgba(251,191,36,0.15)" },
    { name: "PyTorch", color: "#fb7185", bg: "rgba(251,113,133,0.15)" },
    { name: "Vector DBs", color: "#818cf8", bg: "rgba(129,140,248,0.15)" },
    { name: "Inference Optimization", color: "#34d399", bg: "rgba(52,211,153,0.15)" },
];

const TRENDS = [
    { icon: "🤖", title: "Agents Are the New Apps", desc: "85% of AI job postings now mention agentic workflows, LangGraph, or autonomous systems. This is the #1 hiring signal." },
    { icon: "📐", title: "RAG Is Table Stakes", desc: "RAG experience is expected for every AI/LLM role. The differentiator is evaluation (RAGAS) and advanced retrieval (hybrid search, re-ranking)." },
    { icon: "⚡", title: "Inference > Training", desc: "Companies care more about deploying models efficiently than training from scratch. Quantization, batching, and caching are hot." },
    { icon: "🧪", title: "Evaluation Is King", desc: "Teams that can measure AI quality systematically get hired faster. LLM-as-Judge, RAGAS, and A/B testing are critical skills." },
    { icon: "🔧", title: "MCP Protocol Surging", desc: "The Model Context Protocol is becoming standard for tool integration. MCP experience is a strong differentiator." },
    { icon: "💰", title: "Compensation Exploding", desc: "AI/LLM engineer salaries jumped 30-50% YoY. Even mid-level roles command $250K+ total comp at top companies." },
];

const WEEK_PLAN = [
    { day: 1, date: "Jul 7 (Mon)", title: "Python — Async, Type Hints, Decorators", detail: "async/await deep dive, typing module, decorator patterns", hours: "3h" },
    { day: 2, date: "Jul 8 (Tue)", title: "Python — Generators, Context Managers, OOP", detail: "Generator pipelines, contextlib, metaclasses, descriptors", hours: "3h" },
    { day: 3, date: "Jul 9 (Wed)", title: "Python — Data Structures & Concurrency", detail: "Collections, dataclasses, threading vs asyncio, profiling", hours: "3h" },
    { day: 4, date: "Jul 10 (Thu)", title: "Transformers — Self-Attention from Scratch", detail: "Q/K/V matrices, scaled dot-product, attention masks", hours: "3h" },
    { day: 5, date: "Jul 11 (Fri)", title: "Transformers — Multi-Head Attention & Position", detail: "Multi-head mechanics, RoPE, sinusoidal vs learned", hours: "3h" },
    { day: 6, date: "Jul 12 (Sat)", title: "Transformers — Layer Norm, FFN & Architecture", detail: "RMSNorm, SwiGLU, residual connections, full GPT block", hours: "3h" },
    { day: 7, date: "Jul 13 (Sun)", title: "Review & Mini-Project", detail: "Build a mini transformer from scratch (forward pass only)", hours: "2h" },
];

// ═══════════════════════════════════════
// NAVIGATION
// ═══════════════════════════════════════

const navItems = document.querySelectorAll('.nav-item');
const sections = document.querySelectorAll('.content-section');
const pageTitle = document.getElementById('pageTitle');
const menuToggle = document.getElementById('menuToggle');
const sidebar = document.getElementById('sidebar');

const sectionTitles = {
    dashboard: "Command Center",
    skills: "Skills Radar",
    projects: "Portfolio Projects",
    jobs: "Job Tracker",
    learning: "Learning Plan",
    interviews: "Interview Prep",
    market: "Market Intelligence",
};

navItems.forEach(item => {
    item.addEventListener('click', () => {
        const section = item.dataset.section;

        navItems.forEach(n => n.classList.remove('active'));
        item.classList.add('active');

        sections.forEach(s => s.classList.remove('active'));
        document.getElementById(`section-${section}`).classList.add('active');

        pageTitle.textContent = sectionTitles[section] || "Dashboard";

        // Close mobile sidebar
        sidebar.classList.remove('open');
    });
});

menuToggle.addEventListener('click', () => {
    sidebar.classList.toggle('open');
});

// ═══════════════════════════════════════
// DATE DISPLAY
// ═══════════════════════════════════════

const dateDisplay = document.getElementById('dateDisplay');
const now = new Date();
dateDisplay.textContent = now.toLocaleDateString('en-US', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric',
});

// ═══════════════════════════════════════
// READINESS RING
// ═══════════════════════════════════════

function animateReadinessRing(percent) {
    const circumference = 2 * Math.PI * 52; // r=52
    const ring = document.getElementById('ringProgress');
    const value = document.getElementById('readinessValue');

    // Add SVG gradient
    const svg = ring.closest('svg');
    const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
    const grad = document.createElementNS('http://www.w3.org/2000/svg', 'linearGradient');
    grad.id = 'ringGradient';
    grad.setAttribute('x1', '0%');
    grad.setAttribute('y1', '0%');
    grad.setAttribute('x2', '100%');
    grad.setAttribute('y2', '100%');
    const stop1 = document.createElementNS('http://www.w3.org/2000/svg', 'stop');
    stop1.setAttribute('offset', '0%');
    stop1.setAttribute('stop-color', '#818cf8');
    const stop2 = document.createElementNS('http://www.w3.org/2000/svg', 'stop');
    stop2.setAttribute('offset', '100%');
    stop2.setAttribute('stop-color', '#60a5fa');
    grad.appendChild(stop1);
    grad.appendChild(stop2);
    defs.appendChild(grad);
    svg.prepend(defs);

    ring.style.stroke = 'url(#ringGradient)';
    ring.style.strokeDasharray = circumference;

    setTimeout(() => {
        const offset = circumference - (percent / 100) * circumference;
        ring.style.strokeDashoffset = offset;
    }, 300);

    // Animate number
    let current = 0;
    const step = percent / 40;
    const interval = setInterval(() => {
        current += step;
        if (current >= percent) {
            current = percent;
            clearInterval(interval);
        }
        value.textContent = Math.round(current);
    }, 25);
}

// ═══════════════════════════════════════
// SKILLS SECTION
// ═══════════════════════════════════════

function renderSkills() {
    const tiers = { tier1: 'tier1Skills', tier2: 'tier2Skills', tier3: 'tier3Skills', tier4: 'tier4Skills' };

    for (const [tier, containerId] of Object.entries(tiers)) {
        const container = document.getElementById(containerId);
        if (!container) continue;

        SKILLS_DATA[tier].forEach(skill => {
            const item = document.createElement('div');
            item.className = 'skill-item';
            item.innerHTML = `
                <span class="skill-name">${skill.name}</span>
                <span class="skill-level level-${skill.level}">
                    ${skill.level === 'unknown' ? '❓ To Assess' : skill.level}
                </span>
            `;
            container.appendChild(item);
        });
    }
}

function drawRadar() {
    const canvas = document.getElementById('skillsRadar');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const centerX = 250;
    const centerY = 250;
    const maxRadius = 190;
    const categories = ['Foundation', 'Hire-Me', 'Expert Edge', 'Infrastructure', 'Interview', 'Projects'];
    const values = [0, 0, 0, 0, 0, 15]; // Current levels (% of target)
    const targets = [100, 100, 100, 100, 100, 100];
    const n = categories.length;

    ctx.clearRect(0, 0, 500, 500);

    // Draw grid rings
    for (let ring = 1; ring <= 5; ring++) {
        const r = (ring / 5) * maxRadius;
        ctx.beginPath();
        for (let i = 0; i <= n; i++) {
            const angle = (Math.PI * 2 * i) / n - Math.PI / 2;
            const x = centerX + r * Math.cos(angle);
            const y = centerY + r * Math.sin(angle);
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }
        ctx.strokeStyle = 'rgba(148, 163, 184, 0.08)';
        ctx.lineWidth = 1;
        ctx.stroke();
    }

    // Draw axes
    for (let i = 0; i < n; i++) {
        const angle = (Math.PI * 2 * i) / n - Math.PI / 2;
        ctx.beginPath();
        ctx.moveTo(centerX, centerY);
        ctx.lineTo(centerX + maxRadius * Math.cos(angle), centerY + maxRadius * Math.sin(angle));
        ctx.strokeStyle = 'rgba(148, 163, 184, 0.1)';
        ctx.stroke();
    }

    // Draw target polygon
    ctx.beginPath();
    for (let i = 0; i <= n; i++) {
        const angle = (Math.PI * 2 * (i % n)) / n - Math.PI / 2;
        const r = (targets[i % n] / 100) * maxRadius;
        const x = centerX + r * Math.cos(angle);
        const y = centerY + r * Math.sin(angle);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    }
    ctx.strokeStyle = 'rgba(129, 140, 248, 0.3)';
    ctx.lineWidth = 2;
    ctx.setLineDash([6, 4]);
    ctx.stroke();
    ctx.setLineDash([]);

    // Draw current polygon
    ctx.beginPath();
    for (let i = 0; i <= n; i++) {
        const angle = (Math.PI * 2 * (i % n)) / n - Math.PI / 2;
        const r = (values[i % n] / 100) * maxRadius;
        const x = centerX + r * Math.cos(angle);
        const y = centerY + r * Math.sin(angle);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    }
    ctx.fillStyle = 'rgba(129, 140, 248, 0.12)';
    ctx.fill();
    ctx.strokeStyle = '#818cf8';
    ctx.lineWidth = 2.5;
    ctx.stroke();

    // Draw dots
    for (let i = 0; i < n; i++) {
        const angle = (Math.PI * 2 * i) / n - Math.PI / 2;
        const r = (values[i] / 100) * maxRadius;
        const x = centerX + r * Math.cos(angle);
        const y = centerY + r * Math.sin(angle);

        ctx.beginPath();
        ctx.arc(x, y, 5, 0, Math.PI * 2);
        ctx.fillStyle = '#818cf8';
        ctx.fill();
        ctx.strokeStyle = '#0a0a0f';
        ctx.lineWidth = 2;
        ctx.stroke();
    }

    // Labels
    ctx.font = '12px Inter, sans-serif';
    ctx.fillStyle = '#94a3b8';
    ctx.textAlign = 'center';

    for (let i = 0; i < n; i++) {
        const angle = (Math.PI * 2 * i) / n - Math.PI / 2;
        const labelR = maxRadius + 24;
        const x = centerX + labelR * Math.cos(angle);
        const y = centerY + labelR * Math.sin(angle);
        ctx.fillText(categories[i], x, y + 4);
    }
}

// ═══════════════════════════════════════
// COMPANIES
// ═══════════════════════════════════════

function renderCompanies() {
    for (const [tier, companies] of Object.entries(COMPANIES)) {
        const container = document.getElementById(`${tier}Companies`);
        if (!container) continue;
        companies.forEach(name => {
            const chip = document.createElement('span');
            chip.className = 'company-chip';
            chip.textContent = name;
            container.appendChild(chip);
        });
    }
}

// ═══════════════════════════════════════
// LEARNING PLAN
// ═══════════════════════════════════════

function renderLearningPlan() {
    const container = document.getElementById('dayCards');
    if (!container) return;

    WEEK_PLAN.forEach(day => {
        const card = document.createElement('div');
        card.className = 'day-card';
        card.innerHTML = `
            <span class="day-number">${String(day.day).padStart(2, '0')}</span>
            <div class="day-info">
                <div class="day-title">${day.date} — ${day.title}</div>
                <div class="day-detail">${day.detail}</div>
            </div>
            <span class="day-hours">${day.hours}</span>
            <div class="day-check" data-day="${day.day}"></div>
        `;
        container.appendChild(card);
    });

    // Checkbox toggle
    container.querySelectorAll('.day-check').forEach(check => {
        check.addEventListener('click', (e) => {
            e.stopPropagation();
            check.classList.toggle('checked');
            saveLearningProgress();
        });
    });

    loadLearningProgress();
}

function saveLearningProgress() {
    const checks = {};
    document.querySelectorAll('.day-check').forEach(check => {
        checks[check.dataset.day] = check.classList.contains('checked');
    });
    localStorage.setItem('careerai_week1_progress', JSON.stringify(checks));
}

function loadLearningProgress() {
    const saved = localStorage.getItem('careerai_week1_progress');
    if (!saved) return;
    const checks = JSON.parse(saved);
    document.querySelectorAll('.day-check').forEach(check => {
        if (checks[check.dataset.day]) {
            check.classList.add('checked');
        }
    });
}

// ═══════════════════════════════════════
// MARKET INTELLIGENCE
// ═══════════════════════════════════════

function renderSalaryBars() {
    const container = document.getElementById('salaryBars');
    if (!container) return;

    SALARY_DATA.forEach(item => {
        const row = document.createElement('div');
        row.className = 'salary-row';
        row.innerHTML = `
            <span class="salary-label">${item.label}</span>
            <div class="salary-bar-track">
                <div class="salary-bar-fill" style="width: 0%; background: ${item.color};">
                    ${item.range}
                </div>
            </div>
        `;
        container.appendChild(row);

        // Animate on load
        setTimeout(() => {
            row.querySelector('.salary-bar-fill').style.width = `${item.percent}%`;
        }, 500);
    });
}

function renderHotSkills() {
    const container = document.getElementById('hotSkills');
    if (!container) return;

    HOT_SKILLS.forEach(skill => {
        const tag = document.createElement('span');
        tag.className = 'hot-skill';
        tag.textContent = skill.name;
        tag.style.color = skill.color;
        tag.style.background = skill.bg;
        tag.style.border = `1px solid ${skill.color}33`;
        container.appendChild(tag);
    });
}

function renderTrends() {
    const container = document.getElementById('trendsGrid');
    if (!container) return;

    TRENDS.forEach(trend => {
        const card = document.createElement('div');
        card.className = 'trend-card';
        card.innerHTML = `
            <div class="trend-icon">${trend.icon}</div>
            <h4>${trend.title}</h4>
            <p>${trend.desc}</p>
        `;
        container.appendChild(card);
    });
}

// ═══════════════════════════════════════
// TIMELINE
// ═══════════════════════════════════════

function renderTimeline() {
    const weeksContainer = document.getElementById('timelineWeeks');
    if (!weeksContainer) return;

    for (let i = 1; i <= 12; i++) {
        const tick = document.createElement('span');
        tick.className = 'week-tick';
        tick.textContent = `W${i}`;
        if (i === 1) tick.classList.add('current');
        weeksContainer.appendChild(tick);
    }

    // Set timeline progress (week 0 of 12)
    const progress = document.getElementById('timelineProgress');
    if (progress) {
        setTimeout(() => {
            progress.style.width = '2%';
        }, 500);
    }
}

// ═══════════════════════════════════════
// INIT
// ═══════════════════════════════════════

document.addEventListener('DOMContentLoaded', () => {
    animateReadinessRing(12);
    renderSkills();
    drawRadar();
    renderCompanies();
    renderLearningPlan();
    renderSalaryBars();
    renderHotSkills();
    renderTrends();
    renderTimeline();
});
