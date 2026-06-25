import aiohttp
import os
from typing import Optional

TMDB_API_KEY = os.getenv("TMDB_API_KEY", "")
TMDB_BASE = "https://api.themoviedb.org/3"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

HEADERS = {"accept": "application/json"}


async def search_tmdb(query: str, search_type: str = "multi") -> list:
    """Search movies, series or anime by query."""
    params = {
        "api_key": TMDB_API_KEY,
        "query": query,
        "language": "ru-RU",
        "include_adult": False,
        "page": 1
    }
    url = f"{TMDB_BASE}/search/{search_type}"

    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params, headers=HEADERS) as resp:
            if resp.status != 200:
                return []
            data = await resp.json()
            return data.get("results", [])[:8]


async def get_trending(media_type: str = "all", time_window: str = "week") -> list:
    """Get trending movies/shows."""
    params = {"api_key": TMDB_API_KEY, "language": "ru-RU"}
    url = f"{TMDB_BASE}/trending/{media_type}/{time_window}"

    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params, headers=HEADERS) as resp:
            if resp.status != 200:
                return []
            data = await resp.json()
            return data.get("results", [])[:10]


async def get_new_releases() -> list:
    """Get movies released this week."""
    params = {
        "api_key": TMDB_API_KEY,
        "language": "ru-RU",
        "sort_by": "release_date.desc",
        "release_date.gte": get_week_ago(),
        "with_release_type": "3|2"
    }
    url = f"{TMDB_BASE}/discover/movie"

    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params, headers=HEADERS) as resp:
            if resp.status != 200:
                return []
            data = await resp.json()
            return data.get("results", [])[:5]


async def get_new_tv() -> list:
    """Get new TV shows."""
    params = {
        "api_key": TMDB_API_KEY,
        "language": "ru-RU",
        "sort_by": "first_air_date.desc",
        "first_air_date.gte": get_week_ago()
    }
    url = f"{TMDB_BASE}/discover/tv"

    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params, headers=HEADERS) as resp:
            if resp.status != 200:
                return []
            data = await resp.json()
            return data.get("results", [])[:5]


async def get_anime_new() -> list:
    """Get new anime (animation genre on TV)."""
    params = {
        "api_key": TMDB_API_KEY,
        "language": "ru-RU",
        "sort_by": "first_air_date.desc",
        "with_genres": "16",
        "with_origin_country": "JP",
        "first_air_date.gte": get_week_ago()
    }
    url = f"{TMDB_BASE}/discover/tv"

    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params, headers=HEADERS) as resp:
            if resp.status != 200:
                return []
            data = await resp.json()
            return data.get("results", [])[:5]


def get_week_ago() -> str:
    from datetime import datetime, timedelta
    d = datetime.now() - timedelta(days=7)
    return d.strftime("%Y-%m-%d")


def get_watch_links(title: str, year: Optional[str] = None) -> dict:
    """Generate watch links for various platforms."""
    query = f"{title} {year or ''}".strip().replace(" ", "+")
    encoded = query.replace(" ", "%20")

    return {
        "🎬 Kinobox": f"https://kinobox.tv/search?query={query}",
        "📺 Rezka": f"https://rezka.ag/search/?do=search&subaction=search&q={query}",
        "🎥 Lumex": f"https://lumexplay.com/search?q={encoded}",
        "🌐 Google": f"https://www.google.com/search?q={encoded}+смотреть+онлайн+бесплатно",
    }


def format_media_type(item: dict) -> str:
    media = item.get("media_type", "")
    genre_ids = item.get("genre_ids", [])

    if media == "movie":
        return "🎬 Фильм"
    elif media == "tv":
        if 16 in genre_ids:
            return "🎌 Аниме"
        return "📺 Сериал"
    elif media == "person":
        return "👤 Персона"

    if item.get("first_air_date"):
        if 16 in genre_ids:
            return "🎌 Аниме"
        return "📺 Сериал"
    return "🎬 Фильм"


def get_poster_url(item: dict) -> Optional[str]:
    path = item.get("poster_path")
    return f"{TMDB_IMG}{path}" if path else None


def get_year(item: dict) -> str:
    date = item.get("release_date") or item.get("first_air_date") or ""
    return date[:4] if date else "N/A"


def get_title(item: dict) -> str:
    return item.get("title") or item.get("name") or "Без названия"


def get_rating(item: dict) -> str:
    vote = item.get("vote_average", 0)
    if vote >= 8:
        return f"⭐⭐⭐ {vote:.1f}"
    elif vote >= 6:
        return f"⭐⭐ {vote:.1f}"
    elif vote > 0:
        return f"⭐ {vote:.1f}"
    return "Нет оценки"
