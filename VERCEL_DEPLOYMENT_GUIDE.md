# 🚀 Vercel Deployment Guide - Telegram Gift Hunter

## Features Integrated

### ✅ Already Configured

1. **Speed Insights** - Page performance monitoring
2. **Web Analytics** - Visitor and pageview tracking  
3. **Vercel Postgres** - Scalable database (replaces SQLite)
4. **Cron Jobs** - Automated cleanup and stats
5. **Edge Config** - Feature flags and dynamic configuration
6. **SEO & Social Previews** - Professional OG tags and Twitter cards

### 🎯 Available in Your Settings

- **Functions**: Optimized for serverless execution
- **Deployment Protection**: Password protect preview deployments
- **Firewall**: Bot protection enabled
- **Cold Start Prevention**: Keep functions warm

---

## Step-by-Step Deployment

### 1. Prerequisites

- GitHub account
- Vercel account (free tier works)
- Telegram bot token and API credentials

### 2. Push to GitHub

```bash
cd /home/zarnikhiaryan78/telegram_gift_bot

# Initialize git if not already
git init
git add .
git commit -m "Initial commit with Vercel integrations"

# Create GitHub repo and push
git remote add origin https://github.com/YOUR_USERNAME/telegram-gift-bot.git
git branch -M main
git push -u origin main
```

### 3. Import to Vercel

1. Go to [vercel.com](https://vercel.com)
2. Click "Add New..." → "Project"
3. Import your GitHub repository
4. Configure:
   - **Framework Preset**: Other
   - **Build Command**: (leave empty)
   - **Output Directory**: (leave empty)

### 4. Add Environment Variables

In Vercel project settings, add these variables:

**Required:**
```
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_API_ID=your_api_id
TELEGRAM_API_HASH=your_api_hash
TELEGRAM_PHONE=your_phone
SECRET_KEY=random-secret-key
```

**Optional (for Cron security):**
```
CRON_SECRET=random-cron-secret
```

### 5. Add Vercel Postgres

1. In your Vercel project, go to **Storage** tab
2. Click **Create Database** → **Postgres**
3. Choose **Neon** (recommended) or another provider
4. Database URL is automatically added as `POSTGRES_URL` environment variable
5. Redeploy your project

### 6. Enable Cron Jobs (Optional)

Cron jobs are already configured in `vercel.json`:

- **Daily cleanup**: Removes claimed gifts older than 30 days
  - Path: `/api/cron/cleanup`
  - Schedule: `0 0 * * *` (midnight UTC)

- **Stats generation**: Logs statistics every 6 hours
  - Path: `/api/cron/stats`  
  - Schedule: `0 */6 * * *`

To secure cron jobs, add `CRON_SECRET` environment variable.

### 7. Add Edge Config (Optional)

For feature flags and dynamic configuration:

1. Go to **Storage** tab → **Edge Config** → **Create**
2. Name it `gift-bot-config`
3. Add keys:
   ```json
   {
     "feature_auto_claim": false,
     "feature_ai_detection": true,
     "max_gifts_per_channel": 100,
     "notification_settings": {
       "enabled": true,
       "min_delay_seconds": 1,
       "max_delay_seconds": 5
     }
   }
   ```
4. Edge Config ID is automatically added as `EDGE_CONFIG` env var

### 8. Optimize Settings

In your Vercel project settings:

**Build Settings:**
- ✅ Enable "Build Multiple Deployments Simultaneously"
- ✅ Upgrade to "Faster Build Machine" (if available)

**Runtime Settings:**
- ✅ Enable "Fluid Compute"
- Function Memory: 1024 MB recommended
- Function Region: Choose closest to your users

**Deployment Protection:**
- Enable for preview deployments to protect with password

**Firewall:**
- ✅ Bot Protection: Enabled
- Add IP allowlist if needed

---

## Monitoring & Analytics

### Speed Insights
View at: `https://vercel.com/[your-team]/[project]/analytics/speed-insights`

Tracks:
- First Contentful Paint (FCP)
- Largest Contentful Paint (LCP)
- Cumulative Layout Shift (CLS)
- First Input Delay (FID)

### Web Analytics  
View at: `https://vercel.com/[your-team]/[project]/analytics`

Tracks:
- Visitors
- Page views
- Top pages
- Referrers

### Function Logs
View at: `https://vercel.com/[your-team]/[project]/logs`

Real-time logs from your Flask app and cron jobs.

---

## Usage

### Dashboard URL
`https://your-project.vercel.app/`

### API Endpoints
- `/api/gifts` - Get all gifts
- `/api/stats` - Get statistics
- `/api/channels` - Get monitored channels
- `/api/cron/cleanup` - Cleanup endpoint (runs automatically)
- `/api/cron/stats` - Stats endpoint (runs automatically)

### Feature Flags (Edge Config)

Toggle features without redeploying:

```python
from edge_config import is_feature_enabled, get_max_gifts_per_channel

if is_feature_enabled('ai_detection'):
    # Use AI-powered detection
    pass

max_gifts = get_max_gifts_per_channel()  # Dynamically configured
```

---

## Troubleshooting

### Postgres Connection Issues
- Ensure `POSTGRES_URL` is set correctly
- Check if database is in same region as functions
- Verify connection pooling is enabled

### Cron Jobs Not Running
- Check function logs for errors
- Verify cron schedule in `vercel.json`
- Ensure endpoints return 200 status

### Edge Config Not Working
- Verify `EDGE_CONFIG` environment variable
- Check Edge Config has correct keys
- Use fallback values in code

---

## Cost Optimization

**Free Tier Includes:**
- 100 GB bandwidth
- 100 GB-hours function execution
- 1 GB Postgres storage (Neon)
- Unlimited deployments
- Web Analytics (10k events)
- Speed Insights

**Tips:**
- Use Edge Config to reduce database queries
- Enable caching for static assets
- Monitor function execution time
- Set appropriate function memory limits

---

## Next Steps

1. ✅ Deploy to Vercel
2. ✅ Add Postgres database
3. ✅ Configure environment variables
4. 📊 Monitor analytics dashboards
5. 🎛️ Configure feature flags via Edge Config
6. 🔒 Enable Deployment Protection
7. 🚀 Share your dashboard URL!

---

## Support

- [Vercel Documentation](https://vercel.com/docs)
- [Vercel Postgres Docs](https://vercel.com/docs/storage/vercel-postgres)
- [Edge Config Docs](https://vercel.com/docs/storage/edge-config)
- [Cron Jobs Docs](https://vercel.com/docs/cron-jobs)
