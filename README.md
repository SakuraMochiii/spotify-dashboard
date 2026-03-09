# Spotify Dashboard

A web app to view your Spotify listening stats and discover new music.

## Features

- **Top Tracks** — Your 20 most played songs with album art and rankings
- **Top Artists** — Your 20 most listened artists with popularity scores
- **Recently Played** — Last 20 tracks you listened to
- **Album Details** — Click any album to see the full tracklist, release date, and label info
- **Recommendations** — Discover new tracks based on your top artists, with embedded Spotify players
- **Time Range Filter** — Toggle between Last 4 Weeks, Last 6 Months, and All Time

## Setup

### 1. Create a Spotify App

1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create a new app
3. Set the Redirect URI to `http://127.0.0.1:5050/callback`
4. Enable **Web API**
5. Copy your Client ID and Client Secret

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and fill in your credentials:

```
SPOTIPY_CLIENT_ID=your_client_id
SPOTIPY_CLIENT_SECRET=your_client_secret
SPOTIPY_REDIRECT_URI=http://127.0.0.1:5050/callback
FLASK_SECRET_KEY=any-random-string
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run

```bash
python app.py
```

Open [http://127.0.0.1:5050](http://127.0.0.1:5050) and log in with your Spotify account.

## Tech Stack

- Python / Flask
- Spotipy (Spotify Web API wrapper)
- Spotify oEmbed players for recommendations
