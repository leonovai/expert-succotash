// Shared helper: save a test result to the backend. Include via:
//   <script src="/static/api.js"></script>
async function saveResult(test, score, details) {
  try {
    const res = await fetch('/api/results', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ test: test, score: score, details: details || {} })
    });
    if (!res.ok) {
      console.error('saveResult failed:', res.status, await res.text());
      return null;
    }
    return await res.json();
  } catch (err) {
    console.error('saveResult error:', err);
    return null;
  }
}
