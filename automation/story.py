from instagrapi import Client
from utils.helpers import human_delay
from utils.logger import setup_logger

logger = setup_logger(__name__)


def view_stories(cl: Client, username: str) -> int:
    """
    View all current stories from a user.
    Returns number of stories viewed.
    """
    try:
        user_id = cl.user_id_from_username(username)
        stories = cl.user_stories(user_id)

        if not stories:
            print(f"\n@{username} has no active stories.")
            return 0

        story_ids = [s.pk for s in stories]
        cl.story_seen(story_ids)
        logger.info(f"Viewed {len(story_ids)} stories from @{username}")
        print(f"\n✓ Viewed {len(story_ids)} stories from @{username}")
        return len(story_ids)
    except Exception as e:
        logger.error(f"Error viewing stories of @{username}: {e}")
        print(f"\n✗ Error: {e}")
        return 0


def react_to_story(cl: Client, username: str, emoji: str = "❤️") -> bool:
    """React to the most recent story of a user."""
    try:
        user_id = cl.user_id_from_username(username)
        stories = cl.user_stories(user_id)
        if not stories:
            print(f"@{username} has no active stories.")
            return False
        story = stories[0]
        cl.story_react(story.pk, emoji)
        logger.info(f"Reacted {emoji} to @{username}'s story")
        print(f"✓ Reacted {emoji} to @{username}'s story")
        return True
    except Exception as e:
        logger.error(f"Error reacting to story: {e}")
        return False
