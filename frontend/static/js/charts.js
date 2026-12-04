(() => {
  const data = window.SMARTQ_METRICS;
  const days = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
  const hours = Array.from({length: 12}, (_, i) => i + 8);
  const map = Object.fromEntries(data.heatmap.map(x => [`${x.day}-${+x.hour}`, x.count]));
  const max = Math.max(1, ...data.heatmap.map(x => x.count));
  const heatmap = document.getElementById('heatmap');
  days.forEach((day, dayIndex) => hours.forEach(hour => { const count = map[`${dayIndex}-${hour}`] || 0; const cell = document.createElement('i'); cell.className = 'heat-cell'; cell.dataset.tip = `${day} ${hour}:00 — ${count} bookings`; cell.style.background = count ? `rgba(36,107,254,${.16 + .84 * count / max})` : ''; heatmap.appendChild(cell); }));
  const load = document.getElementById('load-chart'); const loadMax = Math.max(1, ...data.doctor_load.map(x => x.count));
  data.doctor_load.forEach(row => { const el = document.createElement('div'); el.className = 'load-bar'; el.innerHTML = `<span>${row.name.replace('Dr. ', '')}</span><i><b style="width:${row.count / loadMax * 100}%"></b></i><strong>${row.count}</strong>`; load.appendChild(el); });
})();
