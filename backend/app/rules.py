from datetime import datetime
from math import radians, sin, cos, asin, sqrt

def distance_m(lat1, lon1, lat2, lon2):
    """Haversine distance in metres."""
    a = sin(radians(lat2 - lat1) / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371000 * asin(sqrt(a))

def priority(category, reports, created_at, near_sensitive):
    days = (datetime.utcnow() - created_at).days
    return ({"pothole": 30, "garbage": 20}[category] + min(reports * 5, 20)
            + min(days * 2, 30) + (20 if near_sensitive else 0))
