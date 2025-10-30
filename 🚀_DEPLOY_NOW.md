# 🚀 DEPLOY TO RAILWAY NOW - SIMPLE GUIDE

## ✅ Railway CLI is Already Installed!

Just run these commands one by one:

---

## 📋 STEP-BY-STEP COMMANDS

### Step 1: Login to Railway
```bash
cd /home/zarnikhiaryan78/telegram_gift_bot
railway login
```
**What happens:** Browser opens, sign in with GitHub

---

### Step 2: Initialize Project
```bash
railway init
```
**Choose:**
- "Create a new project"
- Name: `telegram-gift-hunter`

---

### Step 3: Add PostgreSQL (Recommended)
```bash
railway add -d postgres
```
**What happens:** Free database is created and connected

---

### Step 4: Set Environment Variables

**Required - Bot Token:**
```bash
railway variables set TELEGRAM_BOT_TOKEN="8497412637:AAEOtfEWqItnRgrgoUSf0JZsPcWPgAi5siA"
```

**Required - API Credentials (get from https://my.telegram.org):**
```bash
railway variables set TELEGRAM_API_ID="YOUR_API_ID_HERE"
railway variables set TELEGRAM_API_HASH="YOUR_API_HASH_HERE"
```

**Optional - Your User ID (get from @userinfobot):**
```bash
railway variables set ADMIN_USER_IDS="YOUR_USER_ID_HERE"
```

---

### Step 5: Deploy!
```bash
railway up
```
**What happens:** Bot uploads and starts running 24/7!

---

### Step 6: Watch Logs
```bash
railway logs --follow
```
**What to look for:**
- "Bot started successfully"
- "Connected to Telegram"
- "Monitoring channels..."

---

## 🎯 QUICK COPY-PASTE (All at Once)

After you have your API credentials, run:

```bash
cd /home/zarnikhiaryan78/telegram_gift_bot
railway login
railway init
railway add -d postgres
railway variables set TELEGRAM_BOT_TOKEN="8497412637:AAEOtfEWqItnRgrgoUSf0JZsPcWPgAi5siA"
railway variables set TELEGRAM_API_ID="PUT_YOUR_API_ID"
railway variables set TELEGRAM_API_HASH="PUT_YOUR_API_HASH"
railway variables set ADMIN_USER_IDS="PUT_YOUR_USER_ID"
railway up
railway logs --follow
```

---

## ⚡ ALTERNATIVE: Manual Deployment

If CLI gives errors, deploy via web:

1. Go to https://railway.app/new
2. Click "Deploy from GitHub repo"
3. Connect your GitHub account
4. Push code to GitHub first:
   ```bash
   cd /home/zarnikhiaryan78/telegram_gift_bot
   git init
   git add .
   git commit -m "Initial commit"
   gh repo create telegram-gift-hunter --private --source=. --push
   ```
5. Select the repo on Railway
6. Add environment variables in Railway dashboard
7. Deploy!

---

## 🔧 TROUBLESHOOTING

### Error: "undefined is not an object"
**Solution:** Update Railway CLI:
```bash
npm uninstall -g @railway/cli
npm install -g @railway/cli@latest
railway --version
```

### Error: "Not logged in"
**Solution:** Login again:
```bash
railway logout
railway login
```

### Error: "No project found"
**Solution:** Initialize project:
```bash
railway init
```

---

## 💡 EASIEST METHOD: Use Railway Web UI

1. **Push to GitHub:**
   ```bash
   cd /home/zarnikhiaryan78/telegram_gift_bot
   git init
   git add .
   git commit -m "Deploy bot"
   git branch -M main
   gh repo create telegram-gift-bot --private --source=. --push
   ```

2. **Deploy on Railway:**
   - Go to https://railway.app/new
   - Click "Deploy from GitHub"
   - Select `telegram-gift-bot` repo
   - Railway auto-detects Python
   - Add environment variables:
     - `TELEGRAM_BOT_TOKEN`
     - `TELEGRAM_API_ID`
     - `TELEGRAM_API_HASH`
     - `ADMIN_USER_IDS`
   - Click "Deploy"

3. **Done!** Bot runs 24/7

---

## ✅ VERIFY DEPLOYMENT

After deployment:

```bash
# Check status
railway status

# Watch logs
railway logs

# Open dashboard
railway open
```

In logs you should see:
```
✅ Bot started successfully
✅ Connected to Telegram
✅ Monitoring channels...
✅ All systems operational
```

---

## 🎁 THAT'S IT!

Your bot is now:
- ✅ Running 24/7 on Railway
- ✅ Monitoring channels automatically
- ✅ Claiming gifts instantly
- ✅ 100% functionality working

Test it: Send `/start` to your bot on Telegram!

---

**Having issues? Try the web deployment method above - it's foolproof!** 🚀
