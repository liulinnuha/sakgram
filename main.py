#!/usr/bin/env python3

import os
import sys
from dotenv import load_dotenv
from utils.auth import login, load_session
from utils.logger import setup_logger
from scrapers.profile import scrape_profile
from scrapers.hashtag import scrape_hashtag
from scrapers.followers import scrape_followers
from scrapers.posts import scrape_user_posts
from automation.follow import follow_users, unfollow_non_followers
from automation.like import like_user_posts, like_hashtag_posts
from automation.comment import comment_on_posts
from automation.dm import send_dm
from automation.story import view_stories

load_dotenv()
logger = setup_logger(__name__)

BANNER = r"""
╔══════════════════════════════════════════════════════╗
║       Instagram Automation & Scraper Tool            ║
╚══════════════════════════════════════════════════════╝
"""

MENU = """
[SCRAPING]
  1.  Scrape user profile info
  2.  Scrape posts by hashtag
  3.  Scrape followers/following list
  4.  Scrape all posts from a user

[AUTOMATION]
  5.  Follow a list of users
  6.  Unfollow non-followers
  7.  Like posts from a user
  8.  Like posts by hashtag
  9.  Comment on posts
  10. Send direct message (DM)
  11. View user stories

[SYSTEM]
  0.  Exit
"""


def get_client():
    """Return an authenticated instagrapi Client."""
    session_file = os.getenv("SESSION_FILE", "session.json")
    client = load_session(session_file)
    if client:
        logger.info("Loaded existing session.")
        return client
    logger.info("No session found — logging in fresh.")
    client = login(
        username=str(os.getenv("IG_USERNAME")),
        password=str(os.getenv("IG_PASSWORD")),
        session_file=session_file,
    )
    return client


def main():
    print(BANNER)
    try:
        cl = get_client()
    except Exception as e:
        logger.error(f"Authentication failed: {e}")
        sys.exit(1)

    while True:
        print(MENU)
        choice = input("Enter option: ").strip()

        try:
            if choice == "0":
                print("Goodbye!")
                break

            # ── SCRAPING ──────────────────────────────────────────────
            elif choice == "1":
                username = input("Target username: ").strip()
                scrape_profile(cl, username)

            elif choice == "2":
                tag = input("Hashtag (without #): ").strip()
                amount = int(input("Number of posts to scrape [20]: ").strip() or 20)
                scrape_hashtag(cl, tag, amount)

            elif choice == "3":
                username = input("Target username: ").strip()
                kind = input("followers / following [followers]: ").strip() or "followers"
                scrape_followers(cl, username, kind)

            elif choice == "4":
                username = input("Target username: ").strip()
                amount = int(input("Number of posts [12]: ").strip() or 12)
                scrape_user_posts(cl, username, amount)

            # ── AUTOMATION ────────────────────────────────────────────
            elif choice == "5":
                raw = input("Usernames to follow (comma-separated): ").strip()
                users = [u.strip() for u in raw.split(",") if u.strip()]
                follow_users(cl, users)

            elif choice == "6":
                limit = int(input("Max users to unfollow [50]: ").strip() or 50)
                unfollow_non_followers(cl, limit)

            elif choice == "7":
                username = input("Target username: ").strip()
                amount = int(input("Number of posts to like [5]: ").strip() or 5)
                like_user_posts(cl, username, amount)

            elif choice == "8":
                tag = input("Hashtag (without #): ").strip()
                amount = int(input("Number of posts to like [5]: ").strip() or 5)
                like_hashtag_posts(cl, tag, amount)

            elif choice == "9":
                username = input("Target username: ").strip()
                comment_text = input("Comment text: ").strip()
                amount = int(input("Number of posts to comment on [3]: ").strip() or 3)
                comment_on_posts(cl, username, comment_text, amount)

            elif choice == "10":
                username = input("Recipient username: ").strip()
                message = input("Message: ").strip()
                send_dm(cl, username, message)

            elif choice == "11":
                username = input("Target username: ").strip()
                view_stories(cl, username)

            else:
                print("Invalid option. Try again.")

        except KeyboardInterrupt:
            print("\nOperation cancelled.")
        except Exception as e:
            logger.error(f"Error: {e}")


if __name__ == "__main__":
    main()
