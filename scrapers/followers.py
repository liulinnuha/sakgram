from instagrapi import Client
from utils.helpers import save_json, save_csv, timestamp
from utils.logger import setup_logger

logger = setup_logger(__name__)


def scrape_followers(cl: Client, username: str, kind: str = "followers") -> list[dict]:
    """
    Scrape followers or following list.
    kind: 'followers' | 'following'
    """
    user_id = cl.user_id_from_username(username)
    logger.info(f"Scraping {kind} of @{username} (id={user_id})")

    if kind == "following":
        users = cl.user_following(user_id)
    else:
        users = cl.user_followers(user_id)

    rows = []
    for uid, u in users.items():
        rows.append({
            "user_id": str(uid),
            "username": u.username,
            "full_name": u.full_name,
            "is_private": u.is_private,
            "is_verified": u.is_verified,
            "profile_pic_url": str(u.profile_pic_url),
            "scraped_at": timestamp(),
        })

    fname = f"{kind}_{username}_{timestamp()}"
    save_json(rows, fname + ".json")
    save_csv(rows, fname + ".csv")

    print(f"\nFound {len(rows)} {kind} for @{username}")
    for r in rows[:10]:
        print(f"  @{r['username']}  ({r['full_name']})")
    if len(rows) > 10:
        print(f"  ... and {len(rows)-10} more (see output/)")

    return rows
