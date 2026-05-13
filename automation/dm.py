
from instagrapi import Client
from utils.helpers import human_delay
from utils.logger import setup_logger

logger = setup_logger(__name__)


def send_dm(cl: Client, username: str, message: str) -> bool:
    """Send a DM to a single user."""
    try:
        user_id = cl.user_id_from_username(username)
        cl.direct_send(message, user_ids=[int(user_id)])
        logger.info(f"DM sent to @{username}")
        print(f"\n✓ DM sent to @{username}")
        return True
    except Exception as e:
        logger.error(f"Failed to DM @{username}: {e}")
        print(f"\n✗ Failed to send DM: {e}")
        return False


def send_dm_bulk(cl: Client, usernames: list[str], message: str) -> dict:
    """
    Send the same DM to multiple users.
    Returns a dict: {username: True/False}
    """
    results = {}
    for username in usernames:
        results[username] = send_dm(cl, username, message)
        human_delay(15, 30)   # large gap between DMs to avoid spam detection
    return results
