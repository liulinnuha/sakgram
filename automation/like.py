
from instagrapi import Client
from utils.helpers import human_delay
from utils.logger import setup_logger

logger = setup_logger(__name__)


def like_user_posts(cl: Client, username: str, amount: int = 5) -> int:
    """Like the most recent `amount` posts from a user."""
    user_id = cl.user_id_from_username(username)
    medias = cl.user_medias(user_id, amount=amount)

    liked = 0
    for m in medias:
        try:
            cl.media_like(str(m.pk))
            logger.info(f"Liked post {m.code} by @{username}")
            liked += 1
        except Exception as e:
            logger.error(f"Could not like {m.code}: {e}")
        human_delay(3, 7)

    print(f"\nLiked {liked}/{len(medias)} posts from @{username}")
    return liked


def like_hashtag_posts(cl: Client, tag: str, amount: int = 5) -> int:
    """Like recent posts under a hashtag."""
    medias = cl.hashtag_medias_recent(tag, amount=amount)

    liked = 0
    for m in medias:
        try:
            cl.media_like(str(m.pk))
            logger.info(f"Liked #{tag} post {m.code}")
            liked += 1
        except Exception as e:
            logger.error(f"Could not like {m.code}: {e}")
        human_delay(3, 7)

    print(f"\nLiked {liked}/{len(medias)} posts for #{tag}")
    return liked
