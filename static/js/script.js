

const API = '';

const PATTERNS = {
  name    : /^[A-Za-z\s]{2,50}$/,
  email   : /^[\w\.-]+@[\w\.-]+\.\w{2,4}$/,
  phone   : /^[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}$/,
  password: /^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$/
};

// ── SVG icon helpers ──────────────────────────────────────────
const ICONS = {
  check   : `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>`,
  x       : `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>`,
  info    : `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>`,
  bolt    : `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>`,
  upload  : `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="16 16 12 12 8 16"/><line x1="12" y1="12" x2="12" y2="21"/><path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3"/></svg>`,
  file    : `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>`,
  warning : `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>`,
};

// ── Toast ─────────────────────────────────────────────────────
function showToast(message, type = 'info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;
  const iconMap = { success: ICONS.check, error: ICONS.x, info: ICONS.bolt };
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `${iconMap[type] || ICONS.info}<span>${message}</span>`;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 3500);
}

// ── Log box ───────────────────────────────────────────────────
function addLog(message) {
  const box = document.getElementById('logBox');
  if (!box) return;
  const line = document.createElement('div');
  line.className = 'log-line';
  const time = new Date().toLocaleTimeString();
  line.textContent = `[${time}] ${message}`;
  box.appendChild(line);
  box.scrollTop = box.scrollHeight;
}

// ── Progress ──────────────────────────────────────────────────
function setProgress(pct) {
  const bar   = document.getElementById('progressBar');
  const label = document.getElementById('progressPct');
  if (bar)   bar.style.width    = pct + '%';
  if (label) label.textContent  = pct + '%';
}

// ── Dark / Light mode ─────────────────────────────────────────
function initTheme() {
  const saved = localStorage.getItem('theme') || 'dark';
  applyTheme(saved);
}

function applyTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  localStorage.setItem('theme', theme);
  updateThemeIcon(theme);
}

function updateThemeIcon(theme) {
  const icon = document.getElementById('themeIcon');
  if (!icon) return;
  icon.innerHTML = theme === 'dark'
    ? `<circle cx="12" cy="12" r="5"/>
       <line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/>
       <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/>
       <line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/>
       <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>`
    : `<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>`;
}

function toggleTheme() {
  const current = localStorage.getItem('theme') || 'dark';
  applyTheme(current === 'dark' ? 'light' : 'dark');
}

// ── Client-side field validation ──────────────────────────────
function validateFieldClient(field, value) {
  const pattern = PATTERNS[field];
  if (!value.trim()) {
    setFieldUI(field, null, '');
    return;
  }
  const valid = pattern ? pattern.test(value) : value.length > 0;
  let message = '';

  if (field === 'name') {
    message = valid ? 'Valid name' : 'Name must be 2-50 letters only';
  } else if (field === 'email') {
    message = valid ? 'Valid email' : 'Use format: name@example.com';
  } else if (field === 'phone') {
    message = valid ? 'Valid phone' : 'Use format: +91 9876543210';
  } else if (field === 'password') {
    const strength = getPasswordStrength(value);
    message = valid ? 'Strong password' : 'Need uppercase, lowercase, number & special char (@$!%*?&)';
    updateStrengthBar(strength);
    const fb = document.getElementById('passwordFeedback');
    if (fb) {
      fb.textContent = `Strength: ${strength.label}`;
      fb.className   = `field-feedback ${valid ? 'success' : 'error'}`;
    }
  }

  setFieldUI(field, valid, message);
}

function setFieldUI(field, valid, message) {
  const input    = document.getElementById(field);
  const iconEl   = document.getElementById(field + 'Icon');
  const feedback = document.getElementById(field + 'Feedback');

  if (!input) return;

  input.classList.remove('valid', 'invalid');
  if (valid === true)  input.classList.add('valid');
  if (valid === false) input.classList.add('invalid');

  if (iconEl) {
    iconEl.innerHTML = valid === true ? ICONS.check : valid === false ? ICONS.x : '';
  }

  if (feedback && field !== 'password') {
    feedback.textContent = message;
    feedback.className   = `field-feedback ${valid ? 'success' : 'error'}`;
  }
}

// ── Password strength ─────────────────────────────────────────
function getPasswordStrength(password) {
  let score = 0;
  if (password.length >= 8)          score++;
  if (password.length >= 12)         score++;
  if (/[A-Z]/.test(password))        score++;
  if (/[a-z]/.test(password))        score++;
  if (/\d/.test(password))           score++;
  if (/[@$!%*?&]/.test(password))    score++;

  const levels = [
    { label: 'Very weak',   pct: 10,  color: '#ef4444' },
    { label: 'Weak',        pct: 25,  color: '#f97316' },
    { label: 'Weak',        pct: 35,  color: '#f97316' },
    { label: 'Medium',      pct: 55,  color: '#f59e0b' },
    { label: 'Medium',      pct: 65,  color: '#f59e0b' },
    { label: 'Strong',      pct: 80,  color: '#22c55e' },
    { label: 'Very strong', pct: 100, color: '#16a34a' },
  ];
  return levels[Math.min(score, 6)];
}

function updateStrengthBar(strength) {
  const fill = document.getElementById('strengthFill');
  if (!fill) return;
  fill.style.width      = strength.pct + '%';
  fill.style.background = strength.color;
}

// ── Attach listeners on DOM ready ─────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  initTheme();

  // live validation for each field
  ['name', 'email', 'phone', 'password'].forEach(field => {
    const el = document.getElementById(field);
    if (!el) return;
    let timer;
    el.addEventListener('input', () => {
      clearTimeout(timer);
      timer = setTimeout(() => {
        validateFieldClient(field, el.value);
      }, 400);
    });
  });

  // upload zone
  const zone  = document.getElementById('uploadZone');
  const input = document.getElementById('fileInput');
  if (zone && input) {
    zone.addEventListener('click', () => input.click());

    zone.addEventListener('dragover', (e) => {
      e.preventDefault();
      zone.classList.add('dragover');
    });
    zone.addEventListener('dragleave', () => zone.classList.remove('dragover'));
    zone.addEventListener('drop', (e) => {
      e.preventDefault();
      zone.classList.remove('dragover');
      const file = e.dataTransfer.files[0];
      if (file) handleFileSelected(file);
    });
    input.addEventListener('change', () => {
      if (input.files[0]) handleFileSelected(input.files[0]);
    });
  }
});

// ── File selected ─────────────────────────────────────────────
let selectedFile = null;
function handleFileSelected(file) {
  const allowed = ['.csv', '.json'];
  const ext     = '.' + file.name.split('.').pop().toLowerCase();
  if (!allowed.includes(ext)) {
    showToast('Only CSV and JSON files allowed!', 'error');
    return;
  }
  selectedFile = file;
  const display = document.getElementById('fileNameDisplay');
  if (display) {
    display.innerHTML = `${ICONS.file} ${file.name} (${(file.size/1024).toFixed(1)} KB)`;
  }
  const zone = document.getElementById('uploadZone');
  if (zone) zone.style.borderColor = 'var(--accent)';
  showToast(`File ready: ${file.name}`, 'success');
}

// ── Main process handler ──────────────────────────────────────
async function handleProcess() {
  const name     = document.getElementById('name')?.value.trim();
  const email    = document.getElementById('email')?.value.trim();
  const phone    = document.getElementById('phone')?.value.trim();
  const password = document.getElementById('password')?.value.trim();

  let allValid = true;
  ['name', 'email', 'phone', 'password'].forEach(f => {
    const val   = document.getElementById(f)?.value.trim();
    const valid = PATTERNS[f]?.test(val || '');
    if (!valid) {
      allValid = false;
      setFieldUI(f, false,
        f === 'name'     ? 'Invalid name'     :
        f === 'email'    ? 'Invalid email'    :
        f === 'phone'    ? 'Invalid phone'    :
        'Password too weak'
      );
    }
  });

  if (!allValid) {
    showToast('Fix highlighted fields first!', 'error');
    return;
  }

  if (!selectedFile) {
    showToast('Please upload a CSV or JSON file!', 'error');
    return;
  }

  const btn          = document.getElementById('processBtn');
  const progressWrap = document.getElementById('progressWrap');
  const logWrap      = document.getElementById('logWrap');

  if (progressWrap) progressWrap.classList.remove('hidden');
  if (logWrap)      logWrap.classList.remove('hidden');
  if (btn) {
    btn.disabled  = true;
    btn.innerHTML = '<span class="spinner"></span> Processing...';
  }

  addLog('Starting validation...');
  setProgress(15);

  try {
    const valRes  = await fetch(`${API}/api/validate`, {
      method : 'POST',
      headers: { 'Content-Type': 'application/json' },
      body   : JSON.stringify({ name, email, phone, password })
    });
    const valData = await valRes.json();

    if (!valData.all_valid) {
      showToast('Validation failed!', 'error');
      addLog('Validation failed — ' + valData.summary);
      resetBtn(btn);
      return;
    }

    addLog('Validation passed — ' + valData.summary);
    setProgress(35);

    addLog(`Uploading ${selectedFile.name}...`);
    const formData = new FormData();
    formData.append('file', selectedFile);

    const uploadRes  = await fetch(`${API}/api/upload`, { method: 'POST', body: formData });
    const uploadData = await uploadRes.json();

    if (uploadData.error) {
      showToast('Upload failed: ' + uploadData.error, 'error');
      addLog(uploadData.error);
      resetBtn(btn);
      return;
    }

    addLog(`Uploaded — ${uploadData.rows} rows, ${uploadData.columns.length} columns`);
    setProgress(60);

    addLog('Running analysis (threading + multiprocessing)...');
    const procRes  = await fetch(`${API}/api/process`, { method: 'POST' });
    const procData = await procRes.json();

    if (procData.success) {
      setProgress(100);
      addLog('Analysis complete!');
      addLog('Charts generated');
      addLog('Session saved to datasets.json');
      showToast('Done! Opening dashboard...', 'success');
      localStorage.setItem('dashboardData', JSON.stringify(procData));
      setTimeout(() => { window.location.href = '/dashboard'; }, 1800);
    } else {
      showToast(procData.error || 'Processing failed', 'error');
      addLog('Processing failed');
      resetBtn(btn);
    }

  } catch (err) {
    showToast('Connection error — is Flask running on port 5000?', 'error');
    addLog('Error: ' + err.message);
    resetBtn(btn);
    setProgress(0);
  }
}

function resetBtn(btn) {
  if (!btn) return;
  btn.disabled  = false;
  btn.innerHTML = `${ICONS.bolt} Process Dataset`;
}
