const USER_ID = 'default_user';
let movies = [];
let userRatings = {};

// Load movies on page load
async function loadMovies() {
    const response = await fetch('/api/movies');
    movies = await response.json();
    
    const ratingsResponse = await fetch(`/api/ratings?user_id=${USER_ID}`);
    userRatings = await ratingsResponse.json();
    
    renderMovies();
}

// Render movies list
function renderMovies() {
    const moviesList = document.getElementById('movies-list');
    moviesList.innerHTML = '';
    
    movies.forEach(movie => {
        const card = createMovieCard(movie, userRatings[movie.id] || 0);
        moviesList.appendChild(card);
    });
}

// Create movie card
function createMovieCard(movie, currentRating) {
    const card = document.createElement('div');
    card.className = 'movie-card';
    
    const genresHTML = movie.genres.map(g => `<span class="genre-tag">${g}</span>`).join('');
    
    card.innerHTML = `
        <div class="movie-title">${movie.title}</div>
        <div class="movie-year">${movie.year}</div>
        <div class="movie-genres">${genresHTML}</div>
        <div class="rating-container">
            <div class="stars" data-movie-id="${movie.id}">
                ${[1, 2, 3, 4, 5].map(i => 
                    `<span class="star ${i <= currentRating ? 'active' : ''}" data-rating="${i}">★</span>`
                ).join('')}
            </div>
            ${currentRating > 0 ? `<span class="current-rating">${currentRating.toFixed(1)}</span>` : ''}
        </div>
        <button class="watch-btn" data-movie-id="${movie.id}">Where to Watch</button>
        <div class="watch-providers" id="providers-${movie.id}"></div>
    `;
    
    // Add click handlers for stars
    const stars = card.querySelectorAll('.star');
    stars.forEach(star => {
        star.addEventListener('click', () => {
            const rating = parseFloat(star.dataset.rating);
            rateMovie(movie.id, rating);
        });
        
        star.addEventListener('mouseenter', () => {
            const rating = parseFloat(star.dataset.rating);
            highlightStars(card, rating);
        });
    });
    
    const starsContainer = card.querySelector('.stars');
    starsContainer.addEventListener('mouseleave', () => {
        highlightStars(card, currentRating);
    });
    
    // Add watch button handler
    const watchBtn = card.querySelector('.watch-btn');
    watchBtn.addEventListener('click', () => {
        loadWatchProviders(movie.id);
    });
    
    return card;
}

// Highlight stars
function highlightStars(card, rating) {
    const stars = card.querySelectorAll('.star');
    stars.forEach((star, index) => {
        if (index < rating) {
            star.classList.add('active');
        } else {
            star.classList.remove('active');
        }
    });
}

// Rate a movie
async function rateMovie(movieId, rating) {
    await fetch('/api/rate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            user_id: USER_ID,
            movie_id: movieId,
            rating: rating
        })
    });
    
    userRatings[movieId] = rating;
    renderMovies();
}

// Get recommendations
async function getRecommendations() {
    const response = await fetch(`/api/recommendations?user_id=${USER_ID}&top_n=6`);
    const recommendations = await response.json();
    
    const recList = document.getElementById('recommendations-list');
    recList.innerHTML = '';
    
    if (recommendations.length === 0) {
        recList.innerHTML = '<p>Rate some movies to get recommendations!</p>';
        return;
    }
    
    recommendations.forEach(movie => {
        const card = createRecommendationCard(movie);
        recList.appendChild(card);
    });
}

// Create recommendation card
function createRecommendationCard(movie) {
    const card = document.createElement('div');
    card.className = 'movie-card recommendation-card';
    
    const genresHTML = movie.genres.map(g => `<span class="genre-tag">${g}</span>`).join('');
    
    card.innerHTML = `
        <div class="movie-title">${movie.title}</div>
        <div class="movie-year">${movie.year}</div>
        <div class="movie-genres">${genresHTML}</div>
        ${movie.score !== undefined ? `<div class="score">Match Score: ${movie.score}</div>` : ''}
        <button class="watch-btn watch-btn-light" data-movie-id="${movie.id}">Where to Watch</button>
        <div class="watch-providers" id="providers-${movie.id}"></div>
    `;
    
    // Add watch button handler
    const watchBtn = card.querySelector('.watch-btn');
    watchBtn.addEventListener('click', () => {
        loadWatchProviders(movie.id);
    });
    
    return card;
}

// Load watch providers
async function loadWatchProviders(movieId) {
    const providersDiv = document.getElementById(`providers-${movieId}`);
    providersDiv.innerHTML = '<div class="loading">Loading...</div>';
    
    try {
        const response = await fetch(`/api/watch-providers/${movieId}`);
        const data = await response.json();
        
        if (data.error) {
            providersDiv.innerHTML = `<div class="provider-info">Error loading providers</div>`;
            return;
        }
        
        let html = '';
        
        // Check if we have generic links (no API key)
        if (data.generic) {
            html += '<div class="provider-section"><strong>Search on:</strong><div class="generic-links">';
            data.links.forEach(link => {
                html += `<a href="${link.url}" target="_blank" class="generic-link">${link.icon} ${link.name}</a>`;
            });
            html += '</div></div>';
        } else {
            // TMDB API results
            if (data.tmdb_url) {
                html += `<div class="provider-section"><a href="${data.tmdb_url}" target="_blank" class="tmdb-link">View on TMDB</a></div>`;
            }
            
            const providers = data.providers;
            
            if (providers.stream && providers.stream.length > 0) {
                html += '<div class="provider-section"><strong>Stream:</strong><div class="provider-logos">';
                providers.stream.forEach(p => {
                    html += `<img src="https://image.tmdb.org/t/p/original${p.logo_path}" alt="${p.provider_name}" title="${p.provider_name}" class="provider-logo">`;
                });
                html += '</div></div>';
            }
            
            if (providers.rent && providers.rent.length > 0) {
                html += '<div class="provider-section"><strong>Rent:</strong><div class="provider-logos">';
                providers.rent.forEach(p => {
                    html += `<img src="https://image.tmdb.org/t/p/original${p.logo_path}" alt="${p.provider_name}" title="${p.provider_name}" class="provider-logo">`;
                });
                html += '</div></div>';
            }
            
            if (providers.buy && providers.buy.length > 0) {
                html += '<div class="provider-section"><strong>Buy:</strong><div class="provider-logos">';
                providers.buy.forEach(p => {
                    html += `<img src="https://image.tmdb.org/t/p/original${p.logo_path}" alt="${p.provider_name}" title="${p.provider_name}" class="provider-logo">`;
                });
                html += '</div></div>';
            }
            
            if (!html.includes('provider-section')) {
                html = '<div class="provider-info">No streaming info available for US region</div>';
            }
        }
        
        providersDiv.innerHTML = html;
        
    } catch (error) {
        providersDiv.innerHTML = '<div class="provider-info">Error loading providers</div>';
    }
}

// Event listeners
document.getElementById('get-recommendations').addEventListener('click', getRecommendations);

// Initialize
loadMovies();
