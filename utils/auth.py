import os
from instagrapi import Client
from instagrapi.exceptions import LoginRequired, BadPassword, TwoFactorRequired
from utils.logger import setup_logger

logger = setup_logger(__name__)


def login(username: str, password: str, session_file: str = "session.json") -> Client:
    if not username or not password:
        raise ValueError("IG_USERNAME and IG_PASSWORD must be set in .env")

    cl = Client()

    proxy = os.getenv("IG_PROXY")
    if proxy:
        cl.set_proxy(proxy)
        logger.info(f"Using proxy: {proxy}")

    def challenge_code_handler(username_: str, choice) -> str:
        method = "email" if "EMAIL" in str(choice).upper() else "SMS"
        print(f"\n Instagram sent a verification code via {method}.")
        return input(f"Enter the {method} code for @{username_}: ").strip()

    cl.challenge_code_handler = challenge_code_handler

    try:
        cl.login(username, password)
        logger.info(f"Logged in as @{username}")

    except TwoFactorRequired:
        code = input("\n Enter 2FA code from your authenticator app: ").strip()
        cl.login(username, password, verification_code=code)
        logger.info(f"2FA login successful as @{username}")

    except BadPassword as e:
        # instagrapi raises BadPassword for several reasons beyond wrong password.
        # Print the raw error so the user can see what Instagram actually said.
        print(f"\n[RAW ERROR] {e}\n")
        print("Instagram returned a BadPassword error. This can mean:")
        print("  - Wrong password (double-check IG_PASSWORD in .env)")
        print("  - Account temporarily blocked / rate-limited")
        print("  - Instagram flagged this IP — try again in 1 hour")
        print("  - Account requires email/phone verification first")
        print("\nTip: Try logging in at instagram.com in a browser to check account status.")
        raise ValueError(f"BadPassword from Instagram: {e}") from e

    except LoginRequired as e:
        print(f"\n[RAW ERROR] {e}\n")
        raise ValueError("Instagram requires re-login — account may be temporarily blocked.") from e

    except Exception as e:
        error_str = str(e)
        print(f"\n[RAW ERROR] {e}\n")
        if "ChallengeResolve" in error_str or "STEP_NAME" in error_str or "bloks" in error_str.lower():
            _print_bloks_instructions(username)
            raise ValueError("Instagram Bloks challenge — see instructions above.") from e
        raise

    cl.dump_settings(session_file)
    logger.info(f"Session saved to {session_file}")
    return cl


def _print_bloks_instructions(username: str):
    print("\n" + "=" * 58)
    print("  Instagram Security Challenge (Bloks)")
    print("=" * 58)
    print(f"  Instagram doesn't trust this device/IP for @{username}.")
    print()
    print("  Fix — do ONE of these, then re-run the script:")
    print("  1. Open Instagram on your PHONE, tap 'Approve login'")
    print("     Then re-run: python main.py")
    print("  2. Approve via the email linked to your account.")
    print("  3. Log in at instagram.com in a browser on this machine.")
    print("=" * 58 + "\n")


def load_session(session_file: str = "session.json") -> Client | None:
    if not os.path.exists(session_file):
        return None

    cl = Client()

    proxy = os.getenv("IG_PROXY")
    if proxy:
        cl.set_proxy(proxy)

    try:
        cl.load_settings(session_file)
        cl.login(os.getenv("IG_USERNAME"), os.getenv("IG_PASSWORD"))
        cl.get_timeline_feed()
        logger.info("Session loaded and verified.")
        return cl
    except Exception as e:
        logger.warning(f"Session stale or invalid ({e}). Will log in fresh.")
        return None
