# 🚀 ClimateGPT Deployment Guide

## Vercel + GitHub Deployment

This guide will help you deploy your ClimateGPT project live using Vercel for the frontend and Railway for the backend.

## 📋 Prerequisites

- GitHub repository (✅ Already set up)
- Vercel account (free)
- Railway account (free tier available)

## 🎯 Deployment Strategy

### Frontend (React) → Vercel
- **Perfect for React apps**
- **Automatic deployments** from GitHub
- **Global CDN** for fast loading
- **Free tier** with generous limits

### Backend (FastAPI) → Railway
- **Great for Python APIs**
- **Automatic deployments** from GitHub
- **Built-in database support**
- **Free tier** available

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

### 1.3 Environment Variables
Add these in Vercel dashboard:
```
REACT_APP_API_URL=https://your-backend-url.railway.app
```

### 1.4 Deploy
- Click "Deploy"
- Vercel will automatically build and deploy your React app
- You'll get a URL like: `https://climate-gpt-frontend.vercel.app`

## 🚀 Step 2: Deploy Backend to Railway

### 2.1 Prepare Backend for Railway
1. Create `requirements.txt` in root directory
2. Create `Procfile` for Railway
3. Add `railway.json` configuration

### 2.2 Connect to Railway
1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your `CLIMATEgpt` repository

### 2.3 Configure Railway
1. **Root Directory**: Leave empty (uses root)
2. **Build Command**: `pip install -r requirements.txt`
3. **Start Command**: `python api_server.py`

### 2.4 Environment Variables
Add these in Railway dashboard:
```
GEMINI_API_KEY=your_gemini_api_key
OPENWEATHER_API_KEY=your_openweather_key
```

### 2.5 Deploy
- Railway will automatically deploy your FastAPI backend
- You'll get a URL like: `https://climate-gpt-backend.railway.app`

## 🔗 Step 3: Connect Frontend to Backend

### 3.1 Update Frontend Environment
1. Go to Vercel dashboard
2. Navigate to your project settings
3. Go to "Environment Variables"
4. Update `REACT_APP_API_URL` with your Railway backend URL

### 3.2 Redeploy Frontend
- Vercel will automatically redeploy with the new environment variable

## ✅ Step 4: Test Your Live App

1. **Frontend URL**: `https://your-app.vercel.app`
2. **Backend URL**: `https://your-backend.railway.app`
3. **Test API**: Visit `https://your-backend.railway.app/docs` for API docs

## 🔧 Troubleshooting

### Common Issues:

1. **CORS Errors**
   - Add your Vercel domain to CORS origins in `api_server.py`

2. **Environment Variables Not Working**
   - Check variable names match exactly
   - Redeploy after adding variables

3. **Build Failures**
   - Check build logs in Vercel/Railway dashboard
   - Ensure all dependencies are in `package.json`/`requirements.txt`

## 📊 Monitoring

### Vercel Analytics
- Built-in analytics for frontend performance
- Real-time visitor tracking
- Core Web Vitals monitoring

### Railway Metrics
- API response times
- Memory usage
- Request logs

## 💰 Cost Breakdown

### Vercel (Frontend)
- **Free Tier**: 100GB bandwidth/month
- **Pro**: $20/month for unlimited bandwidth

### Railway (Backend)
- **Free Tier**: $5 credit/month
- **Pro**: Pay-as-you-use

## 🎉 Success!

Your ClimateGPT app is now live and accessible worldwide!

- **Frontend**: Fast, global CDN delivery
- **Backend**: Reliable API hosting
- **Automatic Deployments**: Push to GitHub → Auto-deploy
- **Custom Domain**: Add your own domain in Vercel settings

## 🔄 Continuous Deployment

Every time you push to GitHub:
1. **Frontend** automatically deploys to Vercel
2. **Backend** automatically deploys to Railway
3. **Zero downtime** deployments
4. **Instant updates** for users

---

**Need help?** Check the logs in Vercel/Railway dashboards for detailed error messages.
