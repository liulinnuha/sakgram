# SakGram | Instagram Automation & Scraper

A complete Python 3 toolkit for Instagram automation and data scraping, built on top of [instagrapi](https://github.com/adw0rd/instagrapi).

---

## Features

### Scraping
| Feature | Description |
|---|---|
| Profile Info | Username, bio, follower/following count, verification status |
| Hashtag Posts | Scrape recent posts from any hashtag |
| Followers / Following | Export full user lists to JSON & CSV |
| User Posts | Scrape all media from a specific account |

### Automation
| Feature | Description |
|---|---|
| Follow | Follow a list of users with human-like delays |
| Unfollow Non-Followers | Detect and unfollow users who don't follow back |
| Like Posts | Like posts from a user or by hashtag |
| Comment | Post comments on multiple posts |
| Direct Messages | Send DMs to one or many users |
| View Stories | Automatically view user stories |

### Safety Features
- Session persistence (avoids repeated logins)
- Random human-like delays between all actions
- Rotating file logger (`logs/bot.log`)
- Proxy support (HTTP/SOCKS5)
- 2FA support

---

## Quick Setup

### 1. Clone the repository
```bash
git clone https://github.com/your-username/instagram-automation.git
cd instagram-automation
```

### 2. Create and activate a virtual environment
```bash
# Linux / macOS
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
```

Open `.env` and fill in your credentials:
```env
IG_USERNAME=your_username
IG_PASSWORD=your_password
SESSION_FILE=session.json
LOG_LEVEL=INFO
# IG_PROXY=http://user:pass@host:port  # optional
```

### 5. Run the tool
```bash
python main.py
```

---

## Project Structure

```
instagram-automation/
│
├── main.py                  # Interactive CLI menu (entry point)
│
├── scrapers/
│   ├── profile.py           # Profile info scraper
│   ├── hashtag.py           # Hashtag posts scraper
│   ├── followers.py         # Followers/following scraper
│   └── posts.py             # User posts scraper
│
├── automation/
│   ├── follow.py            # Follow / unfollow logic
│   ├── like.py              # Like posts
│   ├── comment.py           # Comment on posts
│   ├── dm.py                # Direct messages
│   └── story.py             # Story viewing & reactions
│
├── utils/
│   ├── auth.py              # Login & session management
│   ├── helpers.py           # Delays, CSV/JSON export
│   └── logger.py            # Logging setup
│
├── output/                  # All scraped data (auto-created)
├── logs/                    # Bot logs (auto-created)
│
├── .env.example             # Environment variable template
├── .env                     # Your credentials (NOT committed)
├── requirements.txt         # Python dependencies
└── .gitignore
```

---

## Usage Examples

### Scrape a profile
```
Enter option: 1
Target username: cristiano
```
Output saved to `output/profile_cristiano_<timestamp>.json` and `.csv`.

### Scrape posts from a hashtag
```
Enter option: 2
Hashtag (without #): photography
Number of posts to scrape [20]: 50
```

### Unfollow non-followers
```
Enter option: 6
Max users to unfollow [50]: 100
```

### Send a DM
```
Enter option: 10
Recipient username: someuser
Message: Hey! Love your content 🙌
```

---

## 🔧 Advanced Configuration

### Proxy Support
```env
IG_PROXY=http://username:password@proxy-host:8080
# or SOCKS5:
IG_PROXY=socks5://proxy-host:1080
```

### Two-Factor Authentication (2FA)
The tool will automatically prompt for your 2FA code when needed — no extra configuration required.

### Session Reuse
After the first login, a `session.json` file is saved. Subsequent runs load this file to avoid triggering Instagram's login detection. Delete `session.json` to force a fresh login.

### Randomised Comments
Use pipe `|` to separate multiple comment variants — the tool picks one at random:
```
Comment text: Great shot! 🔥 | Love this! ❤️ | Amazing work 👏 | So cool! 🤩
```
Type **y** when prompted for randomize mode (or modify `comment_on_posts(randomize=True)` in code).

---

## Disclaimer

This tool is provided for **educational purposes only**.

- Use of automation tools may violate [Instagram's Terms of Service](https://help.instagram.com/581066165581870).
- Excessive automation can result in temporary or permanent account bans.
- Always use reasonable delays and limits.
- The authors take **no responsibility** for any account actions taken by Instagram.
- **Do not** use this tool to spam, harass, or harm others.

---

## Dependencies

| Package | Purpose |
|---|---|
| `instagrapi` | Instagram Private API wrapper |
| `python-dotenv` | Load `.env` credentials |
| `httpx` | HTTP client (used by instagrapi) |
| `pydantic` | Data validation |
| `Pillow` | Image processing |

---

## Contributing

Pull requests are welcome! Please open an issue first to discuss major changes.

1. Fork the project
2. Create your branch: `git checkout -b feature/my-feature`
3. Commit changes: `git commit -m 'Add my feature'`
4. Push: `git push origin feature/my-feature`
5. Open a Pull Request

---

## License

MIT License — see [LICENSE](LICENSE) for details.
