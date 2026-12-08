// Connect to FastAPI WebSocket
const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
const wsUrl = `${protocol}//${window.location.host}/ws`;

// Stops album text from being read as HTML
function escapeHtml(value) {
  const entities = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  return String(value ?? 'Unknown').replace(/[&<>"']/g, (c) => entities[c]);
}

// Update the UI card dynamically when an album is found
function showAlbum(data) {
  const cover = (data.coverUrl || '').replace('100x100bb', '600x600bb');
  const released = data.releaseDate ? data.releaseDate.split('T')[0] : null;

  document.getElementById('album-cont').innerHTML = `
    <h2 class="albumHeader">Album Found!</h2>
    ${cover ? `<img src="${escapeHtml(cover)}" alt="${escapeHtml(data.title)}">` : ''}
    <div class="albumDetails">
      <p class="albumInfo"><strong>Title:</strong> ${escapeHtml(data.title)}</p>
      <p class="albumInfo"><strong>Artist:</strong> ${escapeHtml(data.artist)}</p>
      <p class="albumInfo"><strong>Track Count:</strong> ${escapeHtml(data.trackCount)}</p>
      <p class="albumInfo"><strong>Release Date:</strong> ${escapeHtml(released)}</p>
    </div>
    <p class="albumInfoC">EAN: ${escapeHtml(data.ean13)}</p>
  `;
}

// Then actually make the connection to the Websocket to grab stuff using the above functions
function connect() {
  const ws = new WebSocket(wsUrl);

  ws.onopen = () => console.log('WebSocket connected successfully!');
  ws.onmessage = (event) => showAlbum(JSON.parse(event.data));

  // Reconnect if the Pi restarts or the network dies
  ws.onclose = () => {
    console.log('WebSocket disconnected, retrying...');
    setTimeout(connect, 3000);
  };
}

// DO IT
connect();