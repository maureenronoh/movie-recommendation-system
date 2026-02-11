from flask import Flask, render_template, request, jsonify
from movie_recommender import MovieRecommender
import requests
import os

app = Flask(__name__)
recommender = MovieRecommender()

# TMDB API configuration
TMDB_API_KEY = os.environ.get('TMDB_API_KEY', '')  # Get from environment variable
TMDB_BASE_URL = 'https://api.themoviedb.org/3'

# Initialize with sample movies
def init_movies():
    movies = [
        (1, "The Shawshank Redemption", ["Drama"], 1994),
        (2, "The Dark Knight", ["Action", "Crime", "Drama"], 2008),
        (3, "Inception", ["Action", "Sci-Fi", "Thriller"], 2010),
        (4, "Pulp Fiction", ["Crime", "Drama"], 1994),
        (5, "Forrest Gump", ["Drama", "Romance"], 1994),
        (6, "The Matrix", ["Action", "Sci-Fi"], 1999),
        (7, "Interstellar", ["Adventure", "Drama", "Sci-Fi"], 2014),
        (8, "The Godfather", ["Crime", "Drama"], 1972),
        (9, "Fight Club", ["Drama", "Thriller"], 1999),
        (10, "The Lord of the Rings", ["Adventure", "Fantasy"], 2001),
        (11, "Star Wars", ["Action", "Adventure", "Sci-Fi"], 1977),
        (12, "Avengers: Endgame", ["Action", "Adventure", "Sci-Fi"], 2019),
        (13, "Parasite", ["Drama", "Thriller"], 2019),
        (14, "The Grand Budapest Hotel", ["Comedy", "Drama"], 2014),
        (15, "Spirited Away", ["Animation", "Fantasy"], 2001),
    ]
    for movie in movies:
        recommender.add_movie(*movie)

init_movies()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/movies', methods=['GET'])
def get_movies():
    return jsonify(recommender.movies)

@app.route('/api/rate', methods=['POST'])
def rate_movie():
    data = request.json
    user_id = data.get('user_id', 'default_user')
    movie_id = data['movie_id']
    rating = data['rating']
    
    recommender.rate_movie(user_id, movie_id, rating)
    return jsonify({'success': True})

@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    user_id = request.args.get('user_id', 'default_user')
    top_n = int(request.args.get('top_n', 5))
    
    recommendations = recommender.get_recommendations(user_id, top_n)
    return jsonify(recommendations)

@app.route('/api/ratings', methods=['GET'])
def get_ratings():
    user_id = request.args.get('user_id', 'default_user')
    ratings = recommender.user_ratings.get(user_id, {})
    return jsonify(ratings)

@app.route('/api/watch-providers/<int:movie_id>', methods=['GET'])
def get_watch_providers(movie_id):
    """Get streaming availability for a movie"""
    # Find movie in our database
    movie = next((m for m in recommender.movies if m['id'] == movie_id), None)
    if not movie:
        return jsonify({'error': 'Movie not found', 'providers': []})
    
    # If API key is available, try TMDB
    if TMDB_API_KEY:
        try:
            # Search for movie on TMDB
            search_url = f"{TMDB_BASE_URL}/search/movie"
            search_params = {
                'api_key': TMDB_API_KEY,
                'query': movie['title'],
                'year': movie['year']
            }
            search_response = requests.get(search_url, params=search_params, timeout=5)
            search_data = search_response.json()
            
            if search_data.get('results'):
                tmdb_id = search_data['results'][0]['id']
                tmdb_url = f"https://www.themoviedb.org/movie/{tmdb_id}"
                
                # Get watch providers
                providers_url = f"{TMDB_BASE_URL}/movie/{tmdb_id}/watch/providers"
                providers_params = {'api_key': TMDB_API_KEY}
                providers_response = requests.get(providers_url, params=providers_params, timeout=5)
                providers_data = providers_response.json()
                
                # Get US providers
                us_providers = providers_data.get('results', {}).get('US', {})
                
                result = {
                    'tmdb_url': tmdb_url,
                    'providers': {
                        'stream': us_providers.get('flatrate', []),
                        'rent': us_providers.get('rent', []),
                        'buy': us_providers.get('buy', [])
                    }
                }
                
                return jsonify(result)
        except Exception as e:
            pass  # Fall through to generic links
    
    # Fallback: Return generic search links
    import urllib.parse
    query = urllib.parse.quote(movie['title'])
    
    result = {
        'generic': True,
        'movie_title': movie['title'],
        'links': [
            {'name': 'Netflix', 'url': f'https://www.netflix.com/search?q={query}', 'icon': '🎬'},
            {'name': 'Prime Video', 'url': f'https://www.amazon.com/s?k={query}&i=instant-video', 'icon': '📺'},
            {'name': 'Disney+', 'url': f'https://www.disneyplus.com/search?q={query}', 'icon': '🏰'},
            {'name': 'Hulu', 'url': f'https://www.hulu.com/search?q={query}', 'icon': '🟢'},
            {'name': 'YouTube', 'url': f'https://www.youtube.com/results?search_query={query}+full+movie', 'icon': '▶️'},
            {'name': 'Google', 'url': f'https://www.google.com/search?q={query}+watch+online', 'icon': '🔍'}
        ]
    }
    
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
