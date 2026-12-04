async function refreshStatus() {
  try {
    const response = await fetch(window.SMARTQ_STATUS_URL, {cache: 'no-store'});
    const data = await response.json();
    document.getElementById('status-badge').textContent = data.status.replaceAll('_', ' ');
    document.getElementById('notification').textContent = data.message;
    if (!data.estimate) return;
    const estimate = data.estimate;
    document.getElementById('ahead').textContent = estimate.people_ahead;
    document.getElementById('wait').textContent = `${estimate.wait_minutes} min`;
    document.getElementById('arrival').textContent = estimate.arrival_time;
    document.getElementById('delay-note').textContent = estimate.delay_minutes ? `Includes ${estimate.delay_minutes}-minute doctor delay or break.` : 'ETA is based on the clinic’s recent consultation pace.';
  } catch (_) {
    document.getElementById('notification').textContent = 'Live update is reconnecting — your token is still reserved.';
  }
}
refreshStatus(); setInterval(refreshStatus, 15000);
