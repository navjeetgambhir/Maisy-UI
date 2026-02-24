// DOM Elements
const viewOverview = document.getElementById('view-overview');
const viewDetail = document.getElementById('view-detail');
const pageTitle = document.getElementById('pageTitle');
const pageSubtitle = document.getElementById('pageSubtitle');

const patientList = document.getElementById('patientList');

// Overview Elements
const statTotal = document.getElementById('stat-total');
const statMonitor = document.getElementById('stat-monitor');
const statWarning = document.getElementById('stat-warning');
const statAlert = document.getElementById('stat-alert');
const categoryChart = document.getElementById('categoryChart');

// Detail Elements
const decisionTitle = document.getElementById('decisionTitle');
const decisionMessage = document.getElementById('decisionMessage');
const logicChain = document.getElementById('logicChain');
const rawLog = document.getElementById('rawLog');
const decisionCard = document.getElementById('decisionCard');
const historyLog = document.getElementById('historyLog');

// Vitals
const valAge = document.getElementById('val-age');
const valHr = document.getElementById('val-hr');
const valWeight = document.getElementById('val-weight');
const valPose = document.getElementById('val-pose');
const valHeight = document.getElementById('val-height');
const valBodyTemp = document.getElementById('val-body-temp');
const valMotion = document.getElementById('val-motion');
const valRoomTemp = document.getElementById('val-room-temp');
const valHumid = document.getElementById('val-humid');
const valRail = document.getElementById('val-rail');

// Viz
const vizBase = document.getElementById('vizBase');
const vizMattress = document.getElementById('vizMattress');
const vizPatient = document.getElementById('vizPatient');

// State
let allPatients = [];
let currentPatient = null;

// Init
async function init() {
    updateClock();
    setInterval(updateClock, 1000);
    await loadOverview(); // Load Stats first
    await loadPatients(); // Load list
}

function updateClock() {
    document.getElementById('clock').innerText = new Date().toLocaleTimeString();
}

function cleanText(text) {
    if (!text) return '';
    return text.toString()
        .replace(/_/g, ' ')
        //.replace(/([A-Z])/g, ' $1')
        .trim();
}

// --- NAV & VIEWS ---

function toggleSidebar() {
    const sb = document.getElementById('sidebar');
    sb.classList.toggle('collapsed');
}

function showOverview() {
    viewDetail.classList.add('hidden');
    viewOverview.classList.remove('hidden');

    pageTitle.innerText = "Welcome, Dr. Ibrahim";
    pageSubtitle.innerText = "Here is an overview of your patients";

    document.querySelectorAll('.patient-card').forEach(c => c.classList.remove('active'));

    // Reset Filter
    renderSidebar(allPatients);
    loadOverview();
}

function showDetail(p) {
    viewOverview.classList.add('hidden');
    viewDetail.classList.remove('hidden');

    pageTitle.innerText = `${p.patient_name || p.patient_id}`;
    pageSubtitle.innerText = `ID: ${p.patient_id}`;
}

// --- DATA ---

async function loadOverview() {
    try {
        const res = await fetch('/api/overview');
        const stats = await res.json();
        renderStats(stats);
    } catch (e) {
        console.error("Overview load failed", e);
    }
}

async function loadPatients() {
    try {
        const res = await fetch('/api/patients');
        allPatients = await res.json();
        renderSidebar(allPatients);
    } catch (e) {
        console.error("Failed to load patients", e);
    }
}

function renderSidebar(patients) {
    patientList.innerHTML = '';

    if (patients.length === 0) {
        patientList.innerHTML = '<div style="padding:1rem; color:#888">No patients found.</div>';
        return;
    }

    patients.forEach(p => {
        const el = document.createElement('div');
        el.className = 'patient-card';
        const displayName = p.patient_name || p.patient_id;

        el.innerHTML = `
            <div class="patient-id">${displayName}</div>
            <div class="patient-scenario">${cleanText(p.scenario_tag)}</div>
        `;
        el.onclick = () => selectPatient(p, el);
        patientList.appendChild(el);
    });
}

function renderStats(stats) {
    statTotal.innerText = stats.total;
    statMonitor.innerText = stats.monitoring;
    statWarning.innerText = stats.warnings;
    statAlert.innerText = stats.alerts;

    categoryChart.innerHTML = '';
    const cats = stats.categories;
    const maxVal = Math.max(...Object.values(cats), 1);

    const colorMap = {
        'SILENT_MONITOR': 'var(--success)',
        'MONITORING_EDGE_SITTING': 'var(--success)',
        'WARNING': 'var(--warning)',
        'ALERT': 'var(--danger)',
        'PREVENTATIVE_ALERT': 'var(--danger)',
        'CRITICAL_CLINICAL_ALERT': 'var(--danger)',
        'INFECTION_RISK': 'var(--warning)',
        'ENVIRONMENTAL_ALERT': '#38bdf8',
        'SKIN_INTEGRITY_ALERT': '#a78bfa'
    };

    Object.entries(cats).forEach(([label, count]) => {
        const barGroup = document.createElement('div');
        barGroup.className = 'chart-bar-group';
        barGroup.style.cursor = 'pointer';
        barGroup.onclick = () => filterByStatus(label);

        const heightPct = (count / maxVal) * 100;
        const color = colorMap[label] || 'var(--primary)';
        const displayLabel = label.replace(/_/g, ' ').replace('ALERT', '').replace('MONITORING', '');

        barGroup.innerHTML = `
            <div class="chart-bar" style="height: ${heightPct}%; background: ${color};">
                <div class="bar-val">${count}</div>
            </div>
            <div class="bar-label">${displayLabel}</div>
        `;
        categoryChart.appendChild(barGroup);
    });
}

async function filterByStatus(status) {
    pageSubtitle.innerText = `Filtering by: ${cleanText(status)}`;
    patientList.innerHTML = '<div style="padding:1rem">Filtering...</div>';

    // To filter reliably with live updates, we fetch current state for all
    // Or we could implement /api/filter backend but sticking to lightweight

    const filtered = [];
    // We can rely on the scenario tag if it was updated by previous Overview calls? 
    // Actually backend app.py updates scenario_tag in memory on /overview call!
    // So let's refresh list first

    await loadPatients(); // Get latest tags

    // The backend now updates 'scenario_tag' to match the decision!
    // But 'status' format differs. Let's do a loose match or use the API logic

    // Fallback: Client side Eval (most robust for demo)
    for (const p of allPatients) {
        try {
            const res = await fetch('/api/evaluate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(p.sensor_data)
            });
            const d = await res.json();
            if (d.decision_output === status) {
                filtered.push(p);
            }
        } catch (e) { }
    }
    renderSidebar(filtered);
}


// --- INTERACTION ---

async function selectPatient(p, cardEl) {
    currentPatient = p;
    showDetail(p);

    document.querySelectorAll('.patient-card').forEach(c => c.classList.remove('active'));
    if (cardEl) cardEl.classList.add('active');

    // Render State
    updateVitalsUI(p.sensor_data);
    updateViz(p.sensor_data);
    updateHistoryUI(p.history || []);

    // Eval
    try {
        const res = await fetch('/api/evaluate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(p.sensor_data)
        });
        const decision = await res.json();
        updateDecisionUI(decision);
    } catch (e) {
        console.error("Inference failed", e);
    }
}

async function triggerAction(actionType) {
    if (!currentPatient) return;

    // Optimistic UI update
    const btn = document.querySelector('.action-btn');
    if (btn) btn.innerText = "Processing...";

    try {
        const res = await fetch('/api/action', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                patient_id: currentPatient.patient_id,
                action_type: actionType
            })
        });

        const data = await res.json();

        if (data.status === 'success') {
            // Update local state
            currentPatient.sensor_data = data.modified_sensors;
            currentPatient.history = data.history;

            // Refund screen
            selectPatient(currentPatient, null);

            // Refresh Background Stats
            loadOverview();
        }
    } catch (e) {
        alert("Action Failed");
    }
}

// --- MANUAL UPDATE ---
async function manualUpdate() {
    if (!currentPatient) return;

    const updates = {
        hr_bpm: parseInt(valHr.value),
        weight_kg: parseFloat(valWeight.value),
        posture: valPose.value,
        bed_height_cm: parseFloat(valHeight.value),
        body_temp_c: parseFloat(valBodyTemp.value),
        motion_activity: valMotion.value,
        room_temp_c: parseFloat(valRoomTemp.value),
        humidity_percent: parseFloat(valHumid.value),
        rail_state: valRail.value
    };

    try {
        const res = await fetch('/api/update_patient', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                patient_id: currentPatient.patient_id,
                updates: updates
            })
        });

        const data = await res.json();

        if (data.status === 'success') {
            currentPatient.sensor_data = data.modified_sensors;
            currentPatient.history = data.history;

            // Re-eval local logic visualization
            updateViz(currentPatient.sensor_data);
            updateHistoryUI(currentPatient.history);

            // Trigger full inference
            const resEval = await fetch('/api/evaluate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(currentPatient.sensor_data)
            });
            const decision = await resEval.json();
            updateDecisionUI(decision);

            // Refresh Background
            loadOverview();
        }

    } catch (e) {
        console.error("Manual Update Failed", e);
    }
}

function updateVitalsUI(data) {
    valAge.value = data.age || 0;
    valHr.value = data.hr_bpm;
    valWeight.value = data.weight_kg;
    valPose.value = cleanText(data.posture) === "Sitting Up" ? "SittingUp" : data.posture; // Fix mismatch? 
    // Actually generator uses 'SittingUp' OneWord. Logic uses OneWord.
    valPose.value = data.posture;

    valHeight.value = data.bed_height_cm;
    valBodyTemp.value = data.body_temp_c;
    valMotion.value = data.motion_activity;
    valRoomTemp.value = data.room_temp_c;
    valHumid.value = data.humidity_percent;
    valRail.value = data.rail_state;
}

function updateViz(data) {
    const baseHeight = 20 + (data.bed_height_cm * 0.5);
    vizBase.style.bottom = `${baseHeight}px`;
    vizMattress.style.bottom = `${baseHeight + 10}px`;

    const pBottom = baseHeight + 25;
    vizPatient.style.bottom = `${pBottom}px`;

    if (data.posture === 'SittingUp' || data.posture === 'EdgeSitting') {
        vizPatient.style.height = '40px';
        vizPatient.style.width = '20px';
        vizPatient.style.transform = 'rotate(0deg)';
    } else {
        vizPatient.style.height = '15px';
        vizPatient.style.width = '80px';
    }

    if (data.posture === 'EdgeSitting') {
        vizPatient.style.transform = 'translateX(40px)';
    }
}

function updateDecisionUI(d) {
    const cleanDecision = cleanText(d.decision_output);
    decisionTitle.innerText = cleanDecision;
    decisionMessage.innerText = d.human_readable_message;

    decisionTitle.className = 'alert-status';
    decisionCard.classList.remove('animate-alert');

    if (d.decision_output.includes('ALERT')) {
        decisionTitle.classList.add('status-ALERT');
        decisionCard.classList.add('animate-alert');
    } else if (d.decision_output.includes('WARNING') || d.decision_output.includes('RISK')) {
        decisionTitle.classList.add('status-WARNING');
    } else {
        decisionTitle.classList.add('status-SAFE');
    }

    logicChain.innerHTML = '';
    const chain = d.logic_chain || {};
    Object.entries(chain).forEach(([key, val]) => {
        const row = document.createElement('div');
        row.className = 'logic-step';
        row.innerHTML = `<span style="font-weight:500">${cleanText(key)}:</span> ${cleanText(val)}`;
        logicChain.appendChild(row);
    });

    // --- ACTIONS ---
    let actionText = null;
    let actionType = null;

    if (d.decision_output === 'PREVENTATIVE_ALERT') {
        actionText = "Initiate Bed Exit Protocol (Secure Bed)";
        actionType = "LOWER_BED";
    } else if (d.decision_output === 'CRITICAL_CLINICAL_ALERT') {
        actionText = "Stabilize Patient Vitals";
        actionType = "NORMALIZE_HR";
    } else if (d.decision_output === 'INFECTION_RISK') {
        actionText = "Administer Antipyretics / Cooling";
        actionType = "TREAT_INFECTION";
    } else if (d.decision_output === 'ENVIRONMENTAL_ALERT') {
        actionText = "stabilize room temperature";
        actionType = "NORMALIZE_ENV";
    } else if (d.decision_output === 'ENVIRONMENTAL_WARNING') {
        actionText = "Adjust Room Temperature";
        actionType = "NORMALIZE_ENV";
    } else if (d.decision_output === 'SKIN_INTEGRITY_ALERT') {
        actionText = "Reposition Patient";
        actionType = "REPOSITION";
    }

    if (actionText) {
        const btn = document.createElement('button');
        btn.className = 'action-btn';
        btn.innerText = `Recommended: ${actionText}`;
        btn.onclick = () => triggerAction(actionType);
        logicChain.appendChild(btn);
    }

    rawLog.innerText = JSON.stringify(d, null, 2);
}

function updateHistoryUI(history) {
    if (!history || history.length === 0) {
        historyLog.innerHTML = '<div style="color:#666; font-size:0.8rem; padding:0.5rem">No actions recorded.</div>';
        return;
    }

    historyLog.innerHTML = '';
    history.forEach(h => {
        const row = document.createElement('div');
        row.className = 'history-item';
        row.innerHTML = `
            <div class="hist-time">${h.timestamp}</div>
            <div class="hist-content">
                <div class="hist-action">${cleanText(h.action)}</div>
                <div class="hist-detail">${h.details}</div>
            </div>
        `;
        historyLog.appendChild(row);
    });
}

// Start
init();
