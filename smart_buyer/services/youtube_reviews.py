# smart_buyer/services/youtube_reviews.py
"""
YouTube reviews service - Original code unchanged
"""

from googleapiclient.discovery import build
from ..config.settings import YOUTUBE_API_KEY

def get_youtube_reviews(product_name, max_results=5):
    try:
        if YOUTUBE_API_KEY == "YOUR_YOUTUBE_API_KEY":
            return []
            
        youtube = build(
            serviceName="youtube",
            version="v3",
            developerKey=YOUTUBE_API_KEY
        )

        search_query = f"{product_name} review India"

        request = youtube.search().list(
            part="snippet",
            q=search_query,
            type="video",
            maxResults=max_results,
            relevanceLanguage="en",
            safeSearch="strict"
        )

        response = request.execute()

        reviews = []

        for item in response.get("items", []):
            video_id = item["id"]["videoId"]
            snippet = item["snippet"]

            reviews.append({
                "title": snippet["title"],
                "channel": snippet["channelTitle"],
                "video_id": video_id,
                "url": f"https://www.youtube.com/watch?v={video_id}",
                "thumbnail": snippet["thumbnails"]["default"]["url"]
            })

        return reviews
    except Exception as e:
        return []
