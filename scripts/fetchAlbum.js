// Connect to FastAPI WebSocket
const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
const wsUrl = `${protocol}//${window.location.host}/ws`;

const ws = new WebSocket(wsUrl);

ws.onopen = function() {
    console.log("WebSocket connected successfully!");
};

ws.onmessage = function(event) {
  const data = JSON.parse(event.data);
  
  // Update the UI card dynamically when an album is found
  const box = document.getElementById('album-cont');
  box.innerHTML = `
    <h2 class="albumHeader">Album Found!</h2>
    <img src="${data.coverUrl}" alt="${data.title}">
    <p class="albumInfo"><strong>Title:</strong> ${data.title}</p>
    <p class="albumInfo"><strong>Artist:</strong> ${data.artist}</p>
    <p class="albumInfo"><strong>Track Count:</strong> ${data.trackCount}</p>
    <p class="albumInfo"><strong>Release Date:</strong> ${data.releaseDate}</p>
    <p class="albumInfoC">EAN: ${data.ean13}</p>
  `;
};

ws.onclose = function() {
  console.log('WebSocket disconnected');
};