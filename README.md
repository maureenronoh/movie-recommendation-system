# Movie Recommendation System

A content-based movie recommendation system with a web interface that suggests movies based on user ratings and genre preferences.

## Features

- Interactive web UI for rating movies
- Personalized recommendations based on favorite genres
- Real-time rating updates
- Where to watch links (Netflix, Prime Video, etc.)
- Beautiful gradient design

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Get a free TMDB API key:
   - Sign up at https://www.themoviedb.org/
   - Go to Settings > API
   - Copy your API key

3. Set your API key as an environment variable:

Windows (CMD):
```bash
set TMDB_API_KEY=your_api_key_here
```

Windows (PowerShell):
```bash
$env:TMDB_API_KEY="your_api_key_here"
```

Linux/Mac:
```bash
export TMDB_API_KEY=your_api_key_here
```

## Run the App

Start the Flask server:
```bash
python app.py
```

Then open your browser to `http://localhost:5000`

## How It Works

1. Rate movies by clicking the stars (1-5)
2. Click "Where to Watch" to see streaming availability
3. Click "Get Recommendations" to see personalized suggestions
4. The system recommends movies matching your favorite genres
