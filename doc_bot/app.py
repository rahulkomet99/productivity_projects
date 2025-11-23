"""
AI-Based Documentation Bot
Automatically generates and updates documentation when pull requests are merged.
"""

import os
import json
import hmac
import hashlib
from flask import Flask, request, jsonify
from github import Github
from ai_service import AIDocumentationService
from doc_generator import DocumentationGenerator
from config import Config
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
GITHUB_TOKEN = Config.GITHUB_TOKEN or ''
WEBHOOK_SECRET = Config.WEBHOOK_SECRET or ''
DOCS_PATH = Config.DOCS_PATH
AI_API_KEY = Config.AI_API_KEY or ''
AI_MODEL = Config.AI_MODEL

# Initialize services
github_client = Github(GITHUB_TOKEN) if GITHUB_TOKEN else None
ai_service = AIDocumentationService(
    api_key=AI_API_KEY,
    model=AI_MODEL,
    provider=Config.AI_PROVIDER
)
doc_generator = DocumentationGenerator(docs_path=DOCS_PATH)


def verify_webhook_signature(payload_body, signature_header):
    """Verify GitHub webhook signature for security."""
    if not WEBHOOK_SECRET:
        logger.warning("WEBHOOK_SECRET not set, skipping signature verification")
        return True
    
    hash_object = hmac.new(
        WEBHOOK_SECRET.encode('utf-8'),
        msg=payload_body,
        digestmod=hashlib.sha256
    )
    expected_signature = "sha256=" + hash_object.hexdigest()
    
    return hmac.compare_digest(expected_signature, signature_header)


@app.route('/webhook', methods=['POST'])
def handle_webhook():
    """Handle GitHub webhook events."""
    try:
        # Verify signature
        signature = request.headers.get('X-Hub-Signature-256', '')
        if not verify_webhook_signature(request.data, signature):
            logger.error("Invalid webhook signature")
            return jsonify({'error': 'Invalid signature'}), 401
        
        # Parse event
        event_type = request.headers.get('X-GitHub-Event', '')
        payload = request.get_json()
        
        logger.info(f"Received event: {event_type}")
        
        # Handle pull request events
        if event_type == 'pull_request':
            action = payload.get('action', '')
            
            # Only process when PR is merged
            if action == 'closed' and payload.get('pull_request', {}).get('merged', False):
                logger.info("Processing merged pull request")
                process_merged_pr(payload)
            else:
                logger.info(f"Ignoring PR action: {action}")
        
        return jsonify({'status': 'success'}), 200
    
    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500


def process_merged_pr(payload):
    """Process a merged pull request and generate documentation."""
    try:
        pr_data = payload.get('pull_request', {})
        repo_name = payload.get('repository', {}).get('full_name', '')
        pr_number = pr_data.get('number', 0)
        pr_title = pr_data.get('title', '')
        pr_body = pr_data.get('body', '')
        base_branch = pr_data.get('base', {}).get('ref', 'main')
        head_branch = pr_data.get('head', {}).get('ref', '')
        merge_commit_sha = pr_data.get('merge_commit_sha', '')
        
        logger.info(f"Processing PR #{pr_number}: {pr_title} in {repo_name}")
        
        # Get PR details from GitHub API
        if github_client:
            repo = github_client.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            
            # Get changed files
            files_changed = []
            for file in pr.get_files():
                files_changed.append({
                    'filename': file.filename,
                    'status': file.status,
                    'additions': file.additions,
                    'deletions': file.deletions,
                    'patch': file.patch if file.patch else ''
                })
            
            # Get commit messages
            commits = [commit.commit.message for commit in pr.get_commits()]
            
        else:
            # Fallback to webhook payload data
            files_changed = []
            commits = []
            logger.warning("GitHub token not set, using limited data from webhook")
        
        # Generate documentation using AI
        documentation = ai_service.generate_documentation(
            pr_title=pr_title,
            pr_body=pr_body,
            files_changed=files_changed,
            commits=commits,
            base_branch=base_branch,
            head_branch=head_branch
        )
        
        # Save documentation
        doc_generator.save_documentation(
            pr_number=pr_number,
            pr_title=pr_title,
            documentation=documentation,
            repo_name=repo_name,
            merge_commit_sha=merge_commit_sha
        )
        
        logger.info(f"Successfully generated documentation for PR #{pr_number}")
        
    except Exception as e:
        logger.error(f"Error processing merged PR: {str(e)}", exc_info=True)
        raise


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'github_configured': github_client is not None,
        'ai_configured': ai_service.is_configured(),
        'docs_path': DOCS_PATH
    }), 200


@app.route('/', methods=['GET'])
def index():
    """Root endpoint with information."""
    return jsonify({
        'service': 'AI Documentation Bot',
        'version': '1.0.0',
        'endpoints': {
            '/webhook': 'POST - GitHub webhook endpoint',
            '/health': 'GET - Health check',
            '/': 'GET - This endpoint'
        }
    }), 200


if __name__ == '__main__':
    # Validate configuration
    is_valid, errors = Config.validate()
    if not is_valid:
        logger.error("Configuration errors:")
        for error in errors:
            logger.error(f"  - {error}")
        logger.warning("Continuing anyway, but some features may not work...")
    
    logger.info(f"Starting AI Documentation Bot on port {Config.PORT}")
    app.run(host='0.0.0.0', port=Config.PORT, debug=Config.DEBUG)

