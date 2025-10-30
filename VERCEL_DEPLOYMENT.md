# 🚀 Vercel Deployment Guide

## ⚠️ Important Limitations

**Vercel is serverless** - this means:

### ✅ What Works on Vercel:
- Webhook-based bot (responds to commands)
- Web dashboard API
- Gift detection and saving
- Database queries
- `/start`, `/list`, `/stats` commands

### ❌ What Does NOT Work on Vercel:
- **24/7 continuous monitoring** (serverless functions timeout)
- **Auto-channel discovery** (requires background tasks)
- **Multi-account claiming** (requires persistent connections)
- **Real-time monitoring** (functions sleep between requests)
- **Health checks** (no cron jobs on free tier)

### 🔄 How It Works Instead:
1. Bot runs in **webhook mode**
2. Only processes messages **sent directly to it**
3. Cannot monitor channels **in background**
4. You must **manually forward** gift messages to the bot
5. Bot will **detect and save** them to database

---

## 🎯 Deployment Status

Your bot is deployed on Vercel as a **webhook handler**!

### Endpoints:
- **Bot Webhook:** `https://your-app.vercel.app/webhook`
- **Dashboard API:** `https://your-app.vercel.app/api/dashboard`
- **Health Check:** `https://your-app.vercel.app/api/bot_webhook`

---

## 📋 Setup Steps

### 1. Set Environment Variables on Vercel

Go to your Vercel dashboard and add:

```bash
TELEGRAM_BOT_TOKEN=8497412637:AAEOtfEWqItnRgrgoUSf0JZsPcWPgAi5siA
DATABASE_URL=postgresql://your_db_url  # Use external DB
```

**Important:** SQLite won't persist on Vercel! Use:
- PostgreSQL (Supabase free tier)
- MongoDB (MongoDB Atlas free tier)
- PlanetScale (MySQL free tier)

### 2. Set Webhook URL

Tell Telegram to send updates to your Vercel function:

```bash
curl "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook?url=https://your-app.vercel.app/webhook"
```

Replace:
- `<YOUR_BOT_TOKEN>` with your actual token
- `your-app.vercel.app` with your Vercel URL

### 3. Test the Bot

1. Open Telegram
2. Send `/start` to your bot
3. Forward a gift message to the bot
4. Send `/list` to see saved gifts

---

## 🔄 Workflow Comparison

### Vercel (Webhook Mode):
```
User sends message → Telegram → Vercel webhook → Process → Response
                     (instant)     (on demand)
```

**Pros:**
- ✅ Free hosting
- ✅ Auto-scaling
- ✅ Fast responses
- ✅ Easy deployment

**Cons:**
- ❌ Not monitoring channels 24/7
- ❌ No background tasks
- ❌ Must forward messages manually
- ❌ No auto-claiming

### Local/VPS (Polling Mode):
```
Bot runs 24/7 → Monitors all channels → Auto-detects → Auto-claims
   (always on)      (background)          (instant)
```

**Pros:**
- ✅ True 24/7 operation
- ✅ Auto-discovery
- ✅ Background monitoring
- ✅ Multi-account claiming

**Cons:**
- ❌ Needs server (VPS/local machine)
- ❌ Must keep running
- ❌ Setup complexity

---

## 💡 Recommended Hybrid Approach

**Best of both worlds:**

1. **Deploy to Vercel:**
   - Web dashboard (view gifts)
   - API endpoints
   - Webhook handler (backup)

2. **Run locally/VPS:**
   - Main bot (24/7 monitoring)
   - Auto-discovery
   - Multi-account claiming

3. **Share Database:**
   - Both connect to same PostgreSQL
   - Vercel reads, Local writes
   - Sync automatically

---

## 📊 Expected Performance

### On Vercel:
- **Response Time:** <1 second (webhook is fast)
- **Gift Detection:** Only when you forward messages
- **Claiming:** Manual (you must claim)
- **Uptime:** 100% (Vercel handles it)
- **Cost:** $0 (free tier)

### Limitations:
- Won't find gifts on its own
- No auto-claiming
- No channel monitoring
- Manual forwarding required

---

## 🛠️ Commands Available

With webhook mode, these work:

```
/start   - Show welcome message ✅
/list    - Show saved gifts ✅
/stats   - Show statistics ✅
/help    - Get help info ✅
```

These DON'T work (need background tasks):

```
/discover    - Auto-find channels ❌
/monitor     - Monitor channel 24/7 ❌
/accounts    - Multi-account status ❌
/top_channels - AI ranking ❌
```

---

## 🎯 How to Use

### Method 1: Forward Messages
1. Find a gift in a channel
2. Forward the message to your bot
3. Bot detects and saves it
4. Send `/list` to see all gifts

### Method 2: Send Directly
1. Copy a gift link
2. Send it to your bot
3. Bot detects and saves
4. View in dashboard

### Method 3: Dashboard
1. Open dashboard URL
2. View all detected gifts
3. Filter by status
4. Manual claiming

---

## 🔧 Troubleshooting

### Bot not responding?
- Check webhook is set: `/getWebhookInfo`
- Verify environment variables on Vercel
- Check Vercel function logs

### Gifts not saving?
- Database connection issue
- Use external PostgreSQL, not SQLite
- Check database credentials

### Webhook errors?
- Check Vercel deployment logs
- Verify bot token is correct
- Test with `/start` command

---

## 💰 Cost Analysis

### Vercel Free Tier:
- **Bandwidth:** 100 GB/month
- **Functions:** 100 GB-hours
- **Builds:** 100 hours/month
- **Cost:** $0

**Should handle:**
- Thousands of messages/day
- Millions of requests/month
- Perfect for personal use

### If You Need More:
Use Railway.app or AWS Lambda (also free tiers available)

---

## 🚀 Alternative: Full Automation

For true 24/7 gift hunting, deploy on:

1. **Railway.app** (Recommended)
   - $5/month credit free
   - Long-running processes
   - Easy deployment
   ```bash
   railway up
   ```

2. **AWS EC2 Free Tier**
   - t2.micro instance
   - 750 hours/month free
   - Full control

3. **Google Cloud Free Tier**
   - e2-micro instance
   - Always free (within limits)
   
4. **Your Computer**
   ```bash
   nohup bash start_advanced.sh &
   ```

---

## 📝 Summary

**Vercel Deployment:**
- ✅ Successfully deployed webhook handler
- ✅ Dashboard API working
- ✅ Commands functional
- ⚠️ Limited to on-demand processing
- ⚠️ No 24/7 background monitoring
- ⚠️ Manual gift forwarding required

**For Full Features:**
- Deploy to Railway/VPS/Local
- Get 24/7 monitoring
- Auto-discovery
- Multi-account claiming
- True autonomous operation

---

Your bot is live on Vercel but in limited webhook mode!
For full power, run locally or on Railway.app 🚀
