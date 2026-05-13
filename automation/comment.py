import random
from instagrapi import Client
from utils.helpers import human_delay
from utils.logger import setup_logger

logger = setup_logger(__name__)


def comment_on_posts(
    cl: Client,
    username: str,
    comment: str,
    amount: int = 3,
    randomize: bool = False,
) -> int:
    """
    Comment on the latest `amount` posts of a user.

    Args:
        cl:         Authenticated client.
        username:   Target Instagram username.
        comment:    Comment text (or pipe-separated variants if randomize=True).
        amount:     Number of posts to comment on.
        randomize:  If True and comment contains '|', pick a random variant.
    """
    user_id = cl.user_id_from_username(username)
    medias = cl.user_medias(user_id, amount=amount)

    variants = [c.strip() for c in comment.split("|")] if randomize and "|" in comment else [comment]

    commented = 0
    for m in medias:
        text = random.choice(variants)
        try:
            cl.media_comment(str(m.pk), text)
            logger.info(f"Commented on {m.code}: '{text}'")
            commented += 1
        except Exception as e:
            logger.error(f"Could not comment on {m.code}: {e}")
        human_delay(10, 20)   # longer delay for comments to avoid spam flags

    print(f"\nCommented on {commented}/{len(medias)} posts by @{username}")
    return commented
