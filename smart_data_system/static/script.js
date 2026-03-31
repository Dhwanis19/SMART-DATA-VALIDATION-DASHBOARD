let barChart = null, lineChart = null;

const ACCENT  = '#5b8af5';
const ACCENT2 = '#3de4b8';
const MUTED   = '#636b80';

document.getElementById('main-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  clearErrors();

  const name     = document.getElementById('name').value.trim();
  const email    = document.getElementById('email').value.trim();
  const phone    = document.getElementById('phone').value.trim();
  const password = document.getElementById('password').value;
  const fileEl   = document.getElementById('dataset');

  setLoading(true);

  const fd = new FormData();
  fd.append('name', name);
  fd.append('email', email);
  fd.append('phone', phone);
  fd.append('password', password);
  if (fileEl.files[0]) fd.append('dataset', fileEl.files[0]);

  try {
    const res  = await fetch('/process', { method: 'POST', body: fd });
    const data = await res.json();

    if (!res.ok || data.errors) {
      showErrors(data.errors || { general: data.error || 'Unknown error' });
      return;
    }

    showSuccess('Data processed successfully!');
    renderResults(data);
  } catch (err) {
    showAlert('global-error', 'Network error: ' + err.message);
  } finally {
    setLoading(false);
  }
});

function renderResults(data) {
  document.getElementById('results').classList.remove('hidden');

  // Stat table
  const stats = data.stats || {};
  let html = `<p class="section-title">Column Statistics</p>
    <table class="stat-table">
      <thead><tr><th>Column</th><th>Mean</th><th>Median</th><th>Std</th><th>Min</th><th>Max</th></tr></thead>
      <tbody>`;

  const cols = Object.keys(stats).filter(k => !k.startsWith('_'));
  for (const col of cols) {
    const s = stats[col];
    html += `<tr>
      <td>${col}</td>
      <td>${s.mean}</td><td>${s.median}</td>
      <td>${s.std}</td><td>${s.min}</td><td>${s.max}</td>
    </tr>`;
  }
  html += '</tbody></table>';
  document.getElementById('stat-block').innerHTML = html;

  // Charts
  const chartData = data.chart_data || {};
  const firstCol  = Object.keys(chartData)[0];
  if (firstCol) {
    const cd = chartData[firstCol];
    renderBar(firstCol, cd.labels, cd.values, cd.mean);
    renderLine(firstCol, cd.labels, cd.values);
  }

  // Concurrent block
  const threads = data.thread_results || [];
  const procs   = data.proc_results   || [];
  let cb = `<p class="concurrent-title">⚡ Concurrent Processing</p>
    <p style="font-size:.8rem;color:#636b80;margin-bottom:8px">Threads (${threads.length}) — column means:</p>`;
  for (const t of threads) {
    cb += `<span class="thread-pill">${t.column}: ${t.thread_mean}</span>`;
  }
  cb += `<p style="font-size:.8rem;color:#636b80;margin:10px 0 8px">Processes (${procs.length}) — std devs:</p>`;
  for (const p of procs) {
    cb += `<span class="thread-pill" style="border-color:rgba(61,228,184,.3)">${p.column}: ${p.proc_std}</span>`;
  }
  document.getElementById('concurrent-block').innerHTML = cb;
}

function renderBar(col, labels, values, mean) {
  if (barChart) barChart.destroy();
  const ctx = document.getElementById('bar-chart').getContext('2d');
  barChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels.slice(0, 20),
      datasets: [{
        label: col,
        data: values.slice(0, 20),
        backgroundColor: ACCENT + 'aa',
        borderColor: ACCENT,
        borderWidth: 1,
      }, {
        label: 'Mean',
        data: Array(Math.min(20, values.length)).fill(mean),
        type: 'line',
        borderColor: ACCENT2,
        borderWidth: 2,
        pointRadius: 0,
      }]
    },
    options: chartOptions('Bar Distribution — ' + col)
  });
}

function renderLine(col, labels, values) {
  if (lineChart) lineChart.destroy();
  const ctx = document.getElementById('line-chart').getContext('2d');
  lineChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels.slice(0, 30),
      datasets: [{
        label: col + ' trend',
        data: values.slice(0, 30),
        borderColor: ACCENT2,
        backgroundColor: ACCENT2 + '22',
        fill: true,
        tension: 0.4,
        pointRadius: 3,
      }]
    },
    options: chartOptions('Line Trend — ' + col)
  });
}

function chartOptions(title) {
  return {
    responsive: true,
    plugins: {
      legend: { labels: { color: '#e8eaf0', font: { size: 11 } } },
      title:  { display: true, text: title, color: '#636b80', font: { size: 12 } }
    },
    scales: {
      x: { ticks: { color: MUTED }, grid: { color: '#252933' } },
      y: { ticks: { color: MUTED }, grid: { color: '#252933' } }
    }
  };
}

function showErrors(errors) {
  const fieldMap = { name: 'err-name', email: 'err-email', phone: 'err-phone', password: 'err-password' };
  for (const [k, msg] of Object.entries(errors)) {
    const el = document.getElementById(fieldMap[k] || 'global-error');
    if (el) { el.textContent = msg; el.classList.remove('hidden'); }
  }
  if (errors.general) showAlert('global-error', errors.general);
}

function clearErrors() {
  ['err-name','err-email','err-phone','err-password'].forEach(id => {
    const el = document.getElementById(id);
    el.textContent = ''; el.classList.add('hidden');
  });
  document.getElementById('global-error').classList.add('hidden');
  document.getElementById('global-success').classList.add('hidden');
}

function showSuccess(msg) { showAlert('global-success', msg); }
function showAlert(id, msg) {
  const el = document.getElementById(id);
  el.textContent = msg;
  el.classList.remove('hidden');
}

function setLoading(on) {
  document.getElementById('btn-text').textContent = on ? 'Processing…' : 'Process & Analyse';
  document.getElementById('btn-loader').classList.toggle('hidden', !on);
  document.getElementById('submit-btn').disabled = on;
}
