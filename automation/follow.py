"""
Automation — follow users / unfollow non-followers
"""

from instagrapi import Client
from utils.helpers import human_delay, timestamp, save_csv
from utils.logger import setup_logger

logger = setup_logger(__name__)


def follow_users(cl: Client, usernames: list[str]) -> list[str]:
    """
    Follow a list of usernames.
    Returns list of successfully followed usernames.
    """
    followed = []
    for username in usernames:
        try:
            user_id = cl.user_id_from_username(username)
            result = cl.user_follow(user_id)
            if result:
                logger.info(f"Followed @{username}")
                followed.append(username)
            else:
                logger.warning(f"Could not follow @{username}")
        except Exception as e:
            logger.error(f"Error following @{username}: {e}")
        human_delay(3, 8)

    print(f"\nFollowed {len(followed)}/{len(usernames)} users.")
    return followed


def unfollow_non_followers(cl: Client, limit: int = 50) -> list[str]:
    """
    Unfollow users who don't follow you back.
    Stops after `limit` unfollows.
    """
    my_id = cl.user_id

    logger.info("Fetching following list…")
    following = cl.user_following(my_id)

    logger.info("Fetching followers list…")
    followers = cl.user_followers(my_id)

    followers_ids = set(followers.keys())
    unfollowed = []

    for uid, user in following.items():
        if len(unfollowed) >= limit:
            break
        if uid not in followers_ids:
            try:
                cl.user_unfollow(uid)
                logger.info(f"Unfollowed @{user.username}")
                unfollowed.append({"username": user.username, "user_id": str(uid), "at": timestamp()})
            except Exception as e:
                logger.error(f"Error unfollowing @{user.username}: {e}")
            human_delay(4, 10)

    if unfollowed:
        save_csv(unfollowed, f"unfollowed_{timestamp()}.csv")

    print(f"\nUnfollowed {len(unfollowed)} non-followers.")
    return [u["username"] for u in unfollowed]
