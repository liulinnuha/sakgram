import os
from instagrapi import Client
from instagrapi.exceptions import LoginRequired, BadPassword, TwoFactorRequired
from utils.logger import setup_logger

logger = setup_logger(__name__)


def login(username: str, password: str, session_file: str = "session.json") -> Client:
    """
    Log in with username/password.
    Handles 2FA and Instagram Bloks challenge (email/SMS verification).
    Saves session to disk after successful login.
    """
    if not username or not password:
        raise ValueError("IG_USERNAME and IG_PASSWORD must be set in .env")

    cl = Client()

    proxy = os.getenv("IG_PROXY")
    if proxy:
        cl.set_proxy(proxy)
        logger.info(f"Using proxy: {proxy}")

    # Use a stable mobile device fingerprint to reduce challenge triggers
    cl.set_device({
        "app_version": "269.0.0.18.75",
        "android_version": 26,
        "android_release": "8.0.0",
        "dpi": "480dpi",
        "resolution": "1080x1920",
        "manufacturer": "OnePlus",
        "device": "devitron",
        "model": "6T Dev",
        "cpu": "qcom",
        "version_code": "314665256",
    })
    cl.set_user_agent()

    def challenge_code_handler(username_: str, choice) -> str:
        """Called automatically by instagrapi when a challenge code is needed."""
        method = "email" if "EMAIL" in str(choice).upper() else "SMS"
        print(f"\n⚠️  Instagram sent a verification code via {method}.")
        return input(f"Enter the {method} code for @{username_}: ").strip()

    cl.challenge_code_handler = challenge_code_handler

    try:
        cl.login(username, password)
        logger.info(f"Logged in as @{username}")

    except TwoFactorRequired:
        code = input("\n🔐 Enter 2FA code from your authenticator app: ").strip()
        cl.login(username, password, verification_code=code)
        logger.info(f"2FA login successful as @{username}")

    except BadPassword:
        raise ValueError("Wrong password. Check IG_PASSWORD in .env")

    except LoginRequired:
        raise ValueError("Instagram requires re-login — account may be temporarily blocked.")

    except Exception as e:
        error_str = str(e)
        # Bloks challenge fallback — Instagram's newer security flow
        if "ChallengeResolve" in error_str or "STEP_NAME" in error_str or "bloks" in error_str.lower():
            logger.warning("Instagram Bloks challenge detected — starting manual resolution...")
            cl = _resolve_bloks_challenge(cl, username, password)
        else:
            raise

    cl.dump_settings(session_file)
    logger.info(f"Session saved to {session_file}")
    return cl


def _resolve_bloks_challenge(cl: Client, username: str, password: str) -> Client:
    """
    Manual fallback for Instagram's Bloks-based security challenge.
    Guides the user through email/SMS verification step by step.
    """
    print("\n" + "═" * 55)
    print("  Instagram Security Challenge Detected")
    print("═" * 55)
    print("  Instagram doesn't trust this device/IP yet.")
    print("  Check your email or phone for a verification code.")
    print("═" * 55)

    # Re-create client to get a fresh challenge state
    cl2 = Client()
    proxy = os.getenv("IG_PROXY")
    if proxy:
        cl2.set_proxy(proxy)

    cl2.set_device({
        "app_version": "269.0.0.18.75",
        "android_version": 26,
        "android_release": "8.0.0",
        "dpi": "480dpi",
        "resolution": "1080x1920",
        "manufacturer": "Samsung",
        "device": "SM-G991B",
        "model": "Galaxy S21",
        "cpu": "exynos2100",
        "version_code": "314665256",
    })
    cl2.set_user_agent()

    def challenge_code_handler(username_: str, choice) -> str:
        method = "email" if "EMAIL" in str(choice).upper() else "SMS"
        print(f"\nInstagram is sending a code via {method} to @{username_}")
        return input(f"Enter the code: ").strip()

    cl2.challenge_code_handler = challenge_code_handler

    try:
        cl2.login(username, password)
        logger.info(f"Challenge resolved — logged in as @{username}")
        return cl2
    except Exception as e2:
        logger.error(f"Challenge resolution failed: {e2}")
        print("\n Could not resolve the challenge automatically.")
        print("\n Try these steps manually:")
        print("  1. Open Instagram on your phone and approve the login")
        print("  2. Or go to instagram.com in a browser and log in there first")
        print("  3. Then re-run this script — the session should be trusted")
        raise ValueError("Instagram challenge could not be resolved.") from e2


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
