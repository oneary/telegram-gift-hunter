# 🎁 Telegram Gift Hunter Bot

A full-stack Telegram bot that automatically detects and collects Telegram gift codes from channels and groups. Features a beautiful web dashboard to view and manage collected gifts.

## ✨ Features

- 🤖 **Automatic Gift Detection**: Monitors channels/groups for gift codes
- 🎯 **Smart Pattern Matching**: Detects various gift link formats (t.me/giftcode, premium links, etc.)
- 💾 **Database Storage**: SQLite database for storing all found gifts
- 🌐 **Web Dashboard**: Beautiful real-time dashboard to view and manage gifts
- 📊 **Statistics**: Track total gifts, claimed/unclaimed status, and channel performance
- 🔍 **Search & Filter**: Easily find specific gifts with search and filters
- 🌍 **Multi-language**: Supports English, Russian, and Persian keywords
- 📺 **Channel Management**: Monitor multiple channels simultaneously

## 🚀 Quick Start

### 1. Installation

```bash
cd telegram_gift_bot
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file (copy from `.env.example`):

```bash
cp .env.example .env
```

Edit `.env` and add your bot token:

```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
DATABASE_URL=sqlite:///gifts.db
WEB_HOST=0.0.0.0
WEB_PORT=5000
SECRET_KEY=your_secret_key_here
```

**IMPORTANT**: Never commit your `.env` file or share your bot token publicly!

### 3. Run the Bot

Start the Telegram bot:

```bash
python bot/main.py
```

In a separate terminal, start the web dashboard:

```bash
python web/dashboard.py
```

Access the dashboard at: `http://localhost:5000`

## 📖 Bot Commands

- `/start` - Show welcome message and commands
- `/monitor` - Start monitoring current chat for gifts
- `/stop_monitor` - Stop monitoring current chat
- `/list_gifts` - Show recently found gifts
- `/stats` - Display bot statistics
- `/channels` - List all monitored channels

## 🎯 How It Works

1. **Add bot to channels**: Add your bot to Telegram channels that post giveaways
2. **Monitor automatically**: Bot detects gift codes using smart pattern matching
3. **Store in database**: All found gifts are saved with metadata
4. **View in dashboard**: Access the web interface to see all collected gifts
5. **Track status**: Mark gifts as claimed/unclaimed to keep organized

## 🔍 Detected Gift Types

The bot recognizes multiple gift link formats:

- `t.me/giftcode/XXXXXX`
- `https://t.me/premium_gift/XXXXXX`
- `tg://gift/XXXXXX`
- Raw gift codes with keywords

## 🎨 Web Dashboard Features

- **Real-time Statistics**: Total gifts, claimed/unclaimed counts, active channels
- **Gift Management**: View all gifts with source, timestamp, and claim status
- **Search & Filter**: Find specific gifts by code, source, or type
- **Channel Overview**: See all monitored channels and their performance
- **One-click Actions**: Mark gifts as claimed/unclaimed instantly

## 🛡️ Security Notes

1. **Never share your bot token** - It's like a password for your bot
2. **Use environment variables** - Don't hardcode sensitive data
3. **Secure your .env file** - Add it to .gitignore
4. **Consider admin authentication** - Add user ID checks for sensitive commands

## 📁 Project Structure

```
telegram_gift_bot/
├── bot/
│   ├── main.py              # Main bot logic
│   └── gift_detector.py     # Gift detection patterns
├── web/
│   └── dashboard.py         # Flask web dashboard
├── database/
│   └── models.py            # SQLAlchemy database models
├── templates/
│   └── dashboard.html       # Web interface template
├── .env.example             # Environment variables template
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🔧 Advanced Configuration

### Using PostgreSQL Instead of SQLite

Change `DATABASE_URL` in `.env`:

```env
DATABASE_URL=postgresql://user:password@localhost/giftbot
```

### Adding Admin Authentication

Edit `bot/main.py` and add user ID checks:

```python
ADMIN_USER_IDS = os.getenv('ADMIN_USER_IDS', '').split(',')

async def stats(update, context):
    if str(update.effective_user.id) not in ADMIN_USER_IDS:
        return
    # ... rest of function
```

## 🐛 Troubleshooting

### Bot not detecting gifts

- Check if the channel is in the monitored list (`/channels`)
- Use `/monitor` in the channel to start monitoring
- Verify gift links match recognized patterns

### Database errors

- Delete `gifts.db` and restart to recreate database
- Check file permissions for database file

### Web dashboard not loading

- Ensure Flask is installed: `pip install flask flask-cors`
- Check if port 5000 is available
- Look for errors in terminal output

## 📝 License

This project is open source and available for personal use. Do not use for malicious purposes or spam.

## 🤝 Contributing

Feel free to fork, modify, and improve! Suggestions and pull requests welcome.

## ⚠️ Disclaimer

This bot is for educational purposes. Respect Telegram's Terms of Service and don't spam channels. The bot should only be added to channels where you have permission.

---

**Made with ❤️ for the Telegram community**
