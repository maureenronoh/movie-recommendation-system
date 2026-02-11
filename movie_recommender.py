import json
from typing import List, Dict, Set

class MovieRecommender:
    def __init__(self):
        self.movies = []
        self.user_ratings = {}
    
    def add_movie(self, movie_id: int, title: str, genres: List[str], year: int):
        """Add a movie to the database"""
        self.movies.append({
            'id': movie_id,
            'title': title,
            'genres': genres,
            'year': year
        })
    
    def rate_movie(self, user_id: str, movie_id: int, rating: float):
        """Record a user's rating for a movie (1-5 stars)"""
        if user_id not in self.user_ratings:
            self.user_ratings[user_id] = {}
        self.user_ratings[user_id][movie_id] = rating
    
    def get_recommendations(self, user_id: str, top_n: int = 5) -> List[Dict]:
        """Get movie recommendations based on user's ratings"""
        if user_id not in self.user_ratings or not self.user_ratings[user_id]:
            return self._get_popular_movies(top_n)
        
        # Get user's favorite genres
        favorite_genres = self._get_favorite_genres(user_id)
        rated_movie_ids = set(self.user_ratings[user_id].keys())
        
        # Score unrated movies
        recommendations = []
        for movie in self.movies:
            if movie['id'] not in rated_movie_ids:
                score = self._calculate_score(movie, favorite_genres)
                recommendations.append({**movie, 'score': score})
        
        # Sort by score and return top N
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        return recommendations[:top_n]
    
    def _get_favorite_genres(self, user_id: str) -> Set[str]:
        """Identify user's favorite genres from highly rated movies"""
        favorite_genres = set()
        for movie_id, rating in self.user_ratings[user_id].items():
            if rating >= 4.0:
                movie = next((m for m in self.movies if m['id'] == movie_id), None)
                if movie:
                    favorite_genres.update(movie['genres'])
        return favorite_genres
    
    def _calculate_score(self, movie: Dict, favorite_genres: Set[str]) -> float:
        """Calculate recommendation score for a movie"""
        genre_match = len(set(movie['genres']) & favorite_genres)
        return genre_match
    
    def _get_popular_movies(self, top_n: int) -> List[Dict]:
        """Return popular movies for new users"""
        return self.movies[:top_n]


if __name__ == "__main__":
    # Example usage
    recommender = MovieRecommender()
    
    # Add sample movies
    recommender.add_movie(1, "The Shawshank Redemption", ["Drama"], 1994)
    recommender.add_movie(2, "The Dark Knight", ["Action", "Crime", "Drama"], 2008)
    recommender.add_movie(3, "Inception", ["Action", "Sci-Fi", "Thriller"], 2010)
    recommender.add_movie(4, "Pulp Fiction", ["Crime", "Drama"], 1994)
    recommender.add_movie(5, "Forrest Gump", ["Drama", "Romance"], 1994)
    recommender.add_movie(6, "The Matrix", ["Action", "Sci-Fi"], 1999)
    recommender.add_movie(7, "Interstellar", ["Adventure", "Drama", "Sci-Fi"], 2014)
    
    # User rates some movies
    recommender.rate_movie("user1", 1, 5.0)
    recommender.rate_movie("user1", 3, 4.5)
    recommender.rate_movie("user1", 6, 4.0)
    
    # Get recommendations
    recommendations = recommender.get_recommendations("user1", top_n=3)
    
    print("Recommended movies for user1:")
    for movie in recommendations:
        print(f"- {movie['title']} ({movie['year']}) - Genres: {', '.join(movie['genres'])}")
