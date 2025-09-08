# 🆓 ClimateGPT FREE Deployment Guide

## Vercel (Frontend) + Render (Backend) - Both Lifetime FREE!

This guide uses **100% free hosting** with no time limits or credit requirements.

## 📋 Prerequisites

- GitHub repository (✅ Already set up)
- Vercel account (free forever)
- Render account (free forever)

## 🎯 Deployment Strategy

### Frontend (React) → Vercel
- **Cost**: FREE FOREVER
- **Limits**: 100GB bandwidth/month (plenty for most apps)
- **Features**: Global CDN, automatic deployments, custom domains

### Backend (FastAPI) → Render
- **Cost**: FREE FOREVER
- **Limits**: 750 hours/month (24/7 coverage), sleeps after 15min inactivity
- **Features**: Auto-deployments, environment variables, logs

## 🚀 Step 1: Deploy Frontend to Vercel

### 1.1 Connect to Vercel
1. Go to [vercel.com](https://vercel.com)
2. Sign up with your GitHub account
3. Click "New Project"
4. Import your `CLIMATEgpt` repository

### 1.2 Configure Vercel
1. **Root Directory**: Set to `climate-gpt-frontend`
2. **Framework Preset**: React
3. **Build Command**: `npm run build`
4. **Output Directory**: `build`

### 1.3 Deploy
- Click "Deploy"
- You'll get a URL like: `https://climate-gpt-frontend.vercel.app`

## 🚀 Step 2: Deploy Backend to Render

### 2.1 Connect to Render
1. Go to [render.com](https://render.com)
2. Sign up with GitHub
3. Click "New" → "Web Service"
4. Connect your `CLIMATEgpt` repository

### 2.2 Configure Render
1. **Name**: `climate-gpt-api`
2. **Environment**: Python 3
3. **Build Command**: `pip install -r requirements.txt`
4. **Start Command**: `python api_server.py`
5. **Plan**: Free

### 2.3 Environment Variables
Add these in Render dashboard:
```
GEMINI_API_KEY=your_gemini_api_key
OPENWEATHER_API_KEY=your_openweather_key
```

### 2.4 Deploy
- Click "Create Web Service"
- Render will automatically deploy your FastAPI backend
- You'll get a URL like: `https://climate-gpt-api.onrender.com`

## 🔗 Step 3: Connect Frontend to Backend

### 3.1 Update Frontend Environment
1. Go to Vercel dashboard
2. Navigate to your project settings
3. Go to "Environment Variables"
4. Add: `REACT_APP_API_URL=https://your-backend-url.onrender.com`

### 3.2 Redeploy Frontend
- Vercel will automatically redeploy with the new environment variable

## ✅ Step 4: Test Your Live App

1. **Frontend URL**: `https://your-app.vercel.app`
2. **Backend URL**: `https://your-backend.onrender.com`
3. **Test API**: Visit `https://your-backend.onrender.com/docs`

## 🔧 Render-Specific Notes

### Sleep Mode
- **Free tier sleeps** after 15 minutes of inactivity
- **Wake-up time**: ~30 seconds when accessed
- **Solution**: Use a service like UptimeRobot to ping your app every 14 minutes

### UptimeRobot Setup (Optional)
1. Go to [uptimerobot.com](https://uptimerobot.com)
2. Add a monitor for your Render URL
3. Set interval to 14 minutes
4. This keeps your app "awake" 24/7

## 💰 Cost Breakdown

### Vercel (Frontend)
- **Free Tier**: 100GB bandwidth/month
- **Cost**: $0 FOREVER
- **Upgrade**: Only if you exceed limits

### Render (Backend)
- **Free Tier**: 750 hours/month (24/7 coverage)
- **Cost**: $0 FOREVER
- **Upgrade**: Only if you need more resources

## 🎉 Success!

Your ClimateGPT app is now live and **100% FREE FOREVER**!

- **Frontend**: Fast, global CDN delivery
- **Backend**: Reliable API hosting (with sleep mode)
- **Total Cost**: $0/month
- **Automatic Deployments**: Push to GitHub → Auto-deploy

## 🔄 Continuous Deployment

Every time you push to GitHub:
1. **Frontend** automatically deploys to Vercel
2. **Backend** automatically deploys to Render
3. **Zero downtime** deployments
4. **Instant updates** for users

## 📊 Monitoring

### Vercel Analytics
- Built-in analytics for frontend performance
- Real-time visitor tracking
- Core Web Vitals monitoring

### Render Logs
- API response logs
- Error tracking
- Performance metrics

## 🆓 Why This Setup is Perfect

1. **Truly Free**: No hidden costs or time limits
2. **Reliable**: Both platforms are industry-standard
3. **Scalable**: Easy to upgrade if needed
4. **Professional**: Production-ready hosting
5. **Global**: Fast worldwide access

---

**Need help?** Check the logs in Vercel/Render dashboards for detailed error messages.

**Sleep Mode Issue?** Use UptimeRobot to keep your backend awake 24/7!
