# AI-Based Documentation Bot

An intelligent bot that automatically generates and updates documentation whenever a pull request is merged in your GitHub repository.

## Features

- 🤖 **AI-Powered Documentation**: Uses AI to analyze PR changes and generate comprehensive documentation
- 🔄 **Automatic Updates**: Automatically documents merged pull requests via GitHub webhooks
- 📝 **Multiple Formats**: Generates individual PR docs, changelog entries, and an index
- 🔒 **Secure**: Webhook signature verification for security
- 🎯 **Multi-Provider Support**: Works with OpenAI, Anthropic Claude, Groq, and more
- 📊 **Rich Context**: Analyzes file changes, commits, and PR descriptions

## Architecture

```
┌─────────────┐
│   GitHub    │
│  Repository │
└──────┬──────┘
       │ Webhook Event
       ▼
┌─────────────┐
│   Flask     │
│   Server    │
└──────┬──────┘
       │
       ├──► GitHub API (Get PR details)
       │
       ├──► AI Service (Generate docs)
       │
       └──► Doc Generator (Save files)
```

## Setup

### 1. Prerequisites

- Python 3.8+
- GitHub Personal Access Token
- AI API Key (OpenAI, Anthropic, or Groq)

### 2. Installation

```bash
# Navigate to the doc_bot directory
cd ai-projects-repo/doc_bot

# Install dependencies
pip install -r requirements.txt

# Install AI provider library (choose one)
pip install openai          # For OpenAI
# OR
pip install anthropic      # For Anthropic Claude
# OR
pip install groq           # For Groq
```

### 3. Configuration

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your credentials:
```env
GITHUB_TOKEN=ghp_your_github_token_here
WEBHOOK_SECRET=your_webhook_secret_here
AI_API_KEY=your_ai_api_key_here
AI_MODEL=gpt-4
AI_PROVIDER=openai
PORT=5000
DOCS_PATH=./docs
```

### 4. Get GitHub Token

1. Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate a new token with `repo` scope
3. Copy the token to your `.env` file

### 5. Set Up Webhook

1. Go to your GitHub repository
2. Navigate to Settings → Webhooks → Add webhook
3. Configure:
   - **Payload URL**: `https://your-domain.com/webhook` (or use ngrok for local testing)
   - **Content type**: `application/json`
   - **Secret**: Same value as `WEBHOOK_SECRET` in your `.env`
   - **Events**: Select "Pull requests"
   - **Active**: ✓

### 6. Local Testing with ngrok

For local development, use ngrok to expose your local server:

```bash
# Install ngrok: https://ngrok.com/download

# Start the bot
python app.py

# In another terminal, expose port 5000
ngrok http 5000

# Use the ngrok URL in your GitHub webhook configuration
```

## Usage

### Start the Server

```bash
python app.py
```

The server will start on `http://0.0.0.0:5000` (or your configured PORT).

### Test the Setup

1. **Health Check**:
```bash
curl http://localhost:5000/health
```

2. **Create a test PR** in your repository and merge it
3. The bot will automatically:
   - Receive the webhook
   - Fetch PR details
   - Generate documentation using AI
   - Save to `./docs/prs/PR-{number}-{title}.md`
   - Update `./docs/changelog/CHANGELOG.md`
   - Update `./docs/INDEX.md`

## Documentation Structure

```
docs/
├── INDEX.md                    # Main index of all documented PRs
├── changelog/
│   └── CHANGELOG.md           # Chronological changelog
└── prs/
    ├── PR-1-feature-name.md   # Individual PR documentation
    ├── PR-2-bug-fix.md
    └── ...
```

## AI Providers

### OpenAI

```env
AI_PROVIDER=openai
AI_MODEL=gpt-4
AI_API_KEY=sk-...
```

### Anthropic Claude

```env
AI_PROVIDER=anthropic
AI_MODEL=claude-3-opus-20240229
AI_API_KEY=sk-ant-...
```

### Groq

```env
AI_PROVIDER=groq
AI_MODEL=llama-3-70b-8192
AI_API_KEY=gsk_...
```

## API Endpoints

- `GET /` - Service information
- `GET /health` - Health check
- `POST /webhook` - GitHub webhook endpoint

## Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `GITHUB_TOKEN` | GitHub personal access token | Yes | - |
| `WEBHOOK_SECRET` | Webhook secret for verification | Recommended | - |
| `AI_API_KEY` | AI service API key | Yes | - |
| `AI_MODEL` | AI model to use | No | `gpt-4` |
| `AI_PROVIDER` | AI provider (`openai`, `anthropic`, `groq`) | No | `openai` |
| `PORT` | Server port | No | `5000` |
| `DEBUG` | Enable debug mode | No | `False` |
| `DOCS_PATH` | Path to store documentation | No | `./docs` |

## Deployment

### Option 1: Cloud Platform (Heroku, Railway, Render)

1. Set environment variables in your platform's dashboard
2. Deploy the application
3. Update webhook URL to your deployed URL

### Option 2: VPS/Server

1. Use a process manager like `systemd` or `supervisor`
2. Set up reverse proxy with nginx
3. Use SSL certificate (Let's Encrypt)

### Option 3: Docker

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "app.py"]
```

## Troubleshooting

### Webhook not receiving events

- Check webhook URL is accessible
- Verify webhook secret matches
- Check server logs for errors
- Ensure webhook is configured for "Pull requests" events

### AI not generating docs

- Verify API key is correct
- Check API quota/limits
- Review logs for API errors
- Ensure correct provider library is installed

### Documentation not saving

- Check `DOCS_PATH` permissions
- Verify disk space
- Review file system logs

## Security Considerations

- ✅ Webhook signature verification
- ✅ Environment variables for secrets
- ✅ HTTPS recommended for production
- ⚠️ Keep API keys secure
- ⚠️ Use strong webhook secrets

## Contributing

Feel free to submit issues and enhancement requests!

## License

MIT License - feel free to use this in your projects.

