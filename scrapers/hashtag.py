from instagrapi import Client
from utils.helpers import save_json, save_csv, timestamp, human_delay
from utils.logger import setup_logger

logger = setup_logger(__name__)


def scrape_hashtag(cl: Client, tag: str, amount: int = 20) -> list[dict]:
    """
    Scrape `amount` recent posts for a given hashtag.
    Returns list of post dicts.
    """
    logger.info(f"Scraping hashtag #{tag} — {amount} posts")
    medias = cl.hashtag_medias_recent(tag, amount=amount)

    rows = []
    for m in medias:
        rows.append({
            "post_id": str(m.pk),
            "shortcode": m.code,
            "url": f"https://www.instagram.com/p/{m.code}/",
            "owner_username": m.user.username,
            "owner_id": str(m.user.pk),
            "caption": (m.caption_text or "").replace("\n", " ")[:300],
            "like_count": m.like_count,
            "comment_count": m.comment_count,
            "media_type": m.media_type,
            "taken_at": str(m.taken_at),
            "scraped_at": timestamp(),
        })
        human_delay(0.5, 1.5)

    fname = f"hashtag_{tag}_{timestamp()}"
    save_json(rows, fname + ".json")
    save_csv(rows, fname + ".csv")

    print(f"\nScraped {len(rows)} posts for #{tag}")
    for r in rows[:5]:
        print(f"  @{r['owner_username']}  ❤ {r['like_count']}  💬 {r['comment_count']}  → {r['url']}")
    if len(rows) > 5:
        print(f"  ... and {len(rows)-5} more (see output/)")

    return rows
