import os
from instagrapi import Client
from instagrapi.exceptions import LoginRequired, BadPassword, TwoFactorRequired
from utils.logger import setup_logger

logger = setup_logger(__name__)


def login(username: str, password: str, session_file: str = "session.json") -> Client:
    """
    Log in with username/password.
    Handles 2FA prompt if required.
    Saves session to disk after successful login.
    """
    if not username or not password:
        raise ValueError("IG_USERNAME and IG_PASSWORD must be set in .env")

    cl = Client()

    # Optionally set a custom device fingerprint from .env
    device_id = os.getenv("IG_DEVICE_ID")
    if device_id:
        cl.set_device({"device_id": device_id})

    proxy = os.getenv("IG_PROXY")
    if proxy:
        cl.set_proxy(proxy)
        logger.info(f"Using proxy: {proxy}")

    try:
        cl.login(username, password)
        logger.info(f"Logged in as @{username}")
    except TwoFactorRequired:
        code = input("Enter 2FA code from your authenticator app: ").strip()
        cl.login(username, password, verification_code=code)
        logger.info(f"2FA login successful as @{username}")
    except BadPassword:
        raise ValueError("Wrong password. Check IG_PASSWORD in .env")
    except LoginRequired:
        raise ValueError("Instagram requires login — account may be blocked temporarily.")

    cl.dump_settings(session_file)
    logger.info(f"Session saved to {session_file}")
    return cl


def load_session(session_file: str = "session.json") -> Client | None:
    """
    Load a previously saved session.
    Returns None if file doesn't exist or session is stale.
    """
    if not os.path.exists(session_file):
        return None

    cl = Client()

    proxy = os.getenv("IG_PROXY")
    if proxy:
        cl.set_proxy(proxy)

    try:
        cl.load_settings(session_file)
        cl.login(os.getenv("IG_USERNAME"), os.getenv("IG_PASSWORD"))
        cl.get_timeline_feed()   # quick ping to verify session is alive
        logger.info("Session loaded and verified.")
        return cl
    except Exception as e:
        logger.warning(f"Session stale or invalid ({e}). Will log in fresh.")
        return None
