
from instagrapi import Client
from utils.helpers import save_json, save_csv, timestamp, human_delay
from utils.logger import setup_logger

logger = setup_logger(__name__)


def scrape_user_posts(cl: Client, username: str, amount: int = 12) -> list[dict]:
    """
    Scrape up to `amount` posts from a user's profile.
    Returns list of post dicts.
    """
    user_id = cl.user_id_from_username(username)
    logger.info(f"Scraping posts of @{username} (amount={amount})")
    medias = cl.user_medias(user_id, amount=amount)

    rows = []
    for m in medias:
        # Collect image URLs
        if m.media_type == 8:   # carousel
            urls = [str(r.thumbnail_url or r.video_url) for r in (m.resources or [])]
        elif m.media_type == 2:  # video
            urls = [str(m.video_url)]
        else:                    # photo
            urls = [str(m.thumbnail_url)]

        rows.append({
            "post_id": str(m.pk),
            "shortcode": m.code,
            "url": f"https://www.instagram.com/p/{m.code}/",
            "media_type": {1: "photo", 2: "video", 8: "carousel"}.get(m.media_type, str(m.media_type)),
            "caption": (m.caption_text or "").replace("\n", " ")[:500],
            "like_count": m.like_count,
            "comment_count": m.comment_count,
            "taken_at": str(m.taken_at),
            "image_urls": " | ".join(urls),
            "location": str(m.location) if m.location else None,
            "scraped_at": timestamp(),
        })
        human_delay(0.5, 1.5)

    fname = f"posts_{username}_{timestamp()}"
    save_json(rows, fname + ".json")
    save_csv(rows, fname + ".csv")

    print(f"\nScraped {len(rows)} posts from @{username}")
    for r in rows[:5]:
        print(f"  [{r['media_type']}] ❤ {r['like_count']}  💬 {r['comment_count']}  → {r['url']}")
    if len(rows) > 5:
        print(f"  ... and {len(rows)-5} more (see output/)")

    return rows
