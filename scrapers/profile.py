
from instagrapi import Client
from utils.helpers import save_json, save_csv, timestamp
from utils.logger import setup_logger

logger = setup_logger(__name__)


def scrape_profile(cl: Client, username: str) -> dict:
    """
    Fetch and export detailed profile information.
    Returns a dict with the profile data.
    """
    logger.info(f"Scraping profile: @{username}")
    user = cl.user_info_by_username(username)

    data = {
        "user_id": str(user.pk),
        "username": user.username,
        "full_name": user.full_name,
        "biography": user.biography,
        "external_url": str(user.external_url) if user.external_url else None,
        "follower_count": user.follower_count,
        "following_count": user.following_count,
        "media_count": user.media_count,
        "is_private": user.is_private,
        "is_verified": user.is_verified,
        "is_business": user.is_business,
        "business_category": getattr(user, "business_category_name", None),
        "profile_pic_url": str(user.profile_pic_url),
        "scraped_at": timestamp(),
    }

    fname = f"profile_{username}_{timestamp()}"
    save_json(data, fname + ".json")
    save_csv([data], fname + ".csv")

    print(f"\n{'─'*45}")
    print(f"  Username     : @{data['username']}")
    print(f"  Full name    : {data['full_name']}")
    print(f"  Followers    : {data['follower_count']:,}")
    print(f"  Following    : {data['following_count']:,}")
    print(f"  Posts        : {data['media_count']:,}")
    print(f"  Private      : {data['is_private']}")
    print(f"  Verified     : {data['is_verified']}")
    print(f"  Bio          : {data['biography']}")
    print(f"{'─'*45}\n")

    return data
