# Quick Start Guide

Get your AI documentation bot up and running in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
pip install openai  # or anthropic, or groq
```

## Step 2: Set Up Environment

1. Copy the example env file:
```bash
cp env.example .env
```

2. Edit `.env` and add your credentials:
   - Get GitHub token: https://github.com/settings/tokens (needs `repo` scope)
   - Get AI API key from your provider (OpenAI, Anthropic, etc.)

## Step 3: Test Locally

1. Start the bot:
```bash
python app.py
```

2. In another terminal, test it:
```bash
python test_webhook.py
```

3. Check the generated docs:
```bash
ls docs/prs/
cat docs/INDEX.md
```

## Step 4: Deploy Webhook

### Option A: Using ngrok (for local testing)

1. Install ngrok: https://ngrok.com/download
2. Start ngrok: `ngrok http 5000`
3. Copy the ngrok URL (e.g., `https://abc123.ngrok.io`)
4. In GitHub: Settings → Webhooks → Add webhook
   - Payload URL: `https://abc123.ngrok.io/webhook`
   - Secret: Same as `WEBHOOK_SECRET` in your `.env`
   - Events: Select "Pull requests"

### Option B: Deploy to Cloud

Deploy to Heroku, Railway, Render, or any cloud platform:
1. Set environment variables in the platform
2. Deploy the code
3. Use the deployed URL in GitHub webhook settings

## Step 5: Test with Real PR

1. Create a test PR in your repository
2. Merge it
3. Check `docs/` folder for auto-generated documentation!

## Troubleshooting

**Bot not receiving webhooks?**
- Check webhook URL is accessible
- Verify webhook secret matches
- Check server logs: `python app.py`

**AI not working?**
- Verify API key is correct
- Check API quota/limits
- Ensure provider library is installed

**Need help?** Check the main [README.md](README.md) for detailed documentation.

