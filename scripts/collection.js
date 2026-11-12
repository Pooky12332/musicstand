const search = document.getElementById('search');
const cards  = Array.from(document.querySelectorAll('.albumCard'));
const count  = document.getElementById('count');

// Search function
search.addEventListener('input', () => {
  const q = search.value.trim().toLowerCase();
  let shown = 0;

  for (const card of cards) {
    const cardText = card.textContent.toLowerCase();
    const match = !q || cardText.includes(q);
    
    // Show or hide the card
    card.style.display = match ? '' : 'none';

    if (match) {
      shown++;
    }
  }

  // Update the count
  count.textContent = ` ${shown} album${shown === 1 ? '' : 's'}`;
});

// Modal function
function  openModal(cardElement) {
  // Grab data from the clicked card's data attributes (in the html variables (the very long line in 'collection.html'))
  const cover = cardElement.dataset.cover || '';
  const title = cardElement.dataset.title || 'unknown'; 
  const artist = cardElement.dataset.artist || 'unknown';
  const tracks = cardElement.dataset.trackCount || 'unknown';
  const releaseDate = cardElement.dataset.releaseDate ? cardElement.dataset.releaseDate.split('T')[0] : 'unknown';
  const plays = cardElement.dataset.playCount || 0;
  const lastPlayed = cardElement.dataset.playedLast ? cardElement.dataset.playedLast.split('T')[0] : 'unknown';
  const ean = cardElement.dataset.ean || "00ERR00UNKNOWN";

  // Then actually put the data into the page
  document.getElementById('modalImg').src = cover;
  document.getElementById('modalTitle').textContent = title;
  document.getElementById('modalArtist').textContent = "by: " + artist;
  document.getElementById('modalReleaseDate').textContent = "Released on " + releaseDate;
  document.getElementById('modalTracks').textContent = tracks + " tracks";
  document.getElementById('modalLastPlayed').textContent = "Last Listened to on " + lastPlayed;
  document.getElementById('modalPlays').textContent = "Plays: " + plays;
  document.getElementById('modalEan').textContent = ean;

  // The modal by toggling the display, once all the data is ready
  document.getElementById('modal').style.display = 'flex';
}

// Take a wild guess...
function closeModal(event) {
  document.getElementById('modal').style.display = 'none';
}