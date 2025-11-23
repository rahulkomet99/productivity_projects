"""
AI Service for generating documentation from pull request data.
Supports multiple AI providers (OpenAI, Anthropic, etc.)
"""

import os
import json
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class AIDocumentationService:
    """Service for generating documentation using AI."""
    
    def __init__(self, api_key: str = None, model: str = 'gpt-4', provider: str = 'openai'):
        """
        Initialize AI service.
        
        Args:
            api_key: API key for the AI service
            model: Model name to use
            provider: AI provider ('openai', 'anthropic', 'groq', etc.)
        """
        self.api_key = api_key or os.getenv('AI_API_KEY', '')
        self.model = model or os.getenv('AI_MODEL', 'gpt-4')
        self.provider = provider.lower() or os.getenv('AI_PROVIDER', 'openai').lower()
        
        # Initialize provider-specific client
        self.client = self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the appropriate AI client based on provider."""
        if not self.api_key:
            logger.warning("No API key provided, AI service will use mock responses")
            return None
        
        try:
            if self.provider == 'openai':
                try:
                    import openai
                    openai.api_key = self.api_key
                    return openai
                except ImportError:
                    logger.error("OpenAI library not installed. Install with: pip install openai")
                    return None
            
            elif self.provider == 'anthropic':
                try:
                    import anthropic
                    return anthropic.Anthropic(api_key=self.api_key)
                except ImportError:
                    logger.error("Anthropic library not installed. Install with: pip install anthropic")
                    return None
            
            elif self.provider == 'groq':
                try:
                    from groq import Groq
                    return Groq(api_key=self.api_key)
                except ImportError:
                    logger.error("Groq library not installed. Install with: pip install groq")
                    return None
            
            else:
                logger.warning(f"Unknown provider: {self.provider}, using mock responses")
                return None
        
        except Exception as e:
            logger.error(f"Error initializing AI client: {str(e)}")
            return None
    
    def is_configured(self) -> bool:
        """Check if AI service is properly configured."""
        return self.client is not None and self.api_key is not None
    
    def generate_documentation(
        self,
        pr_title: str,
        pr_body: str,
        files_changed: List[Dict],
        commits: List[str],
        base_branch: str = 'main',
        head_branch: str = ''
    ) -> str:
        """
        Generate documentation from PR data.
        
        Args:
            pr_title: Title of the pull request
            pr_body: Body/description of the pull request
            files_changed: List of changed files with their details
            commits: List of commit messages
            base_branch: Base branch name
            head_branch: Head branch name
        
        Returns:
            Generated documentation as markdown string
        """
        # Prepare context for AI
        context = self._prepare_context(
            pr_title, pr_body, files_changed, commits, base_branch, head_branch
        )
        
        # Generate documentation using AI
        if self.client:
            return self._generate_with_ai(context)
        else:
            return self._generate_mock_documentation(context)
    
    def _prepare_context(
        self,
        pr_title: str,
        pr_body: str,
        files_changed: List[Dict],
        commits: List[str],
        base_branch: str,
        head_branch: str
    ) -> Dict:
        """Prepare context for AI generation."""
        # Summarize file changes
        file_summary = []
        for file in files_changed[:20]:  # Limit to first 20 files
            file_summary.append({
                'filename': file.get('filename', ''),
                'status': file.get('status', ''),
                'additions': file.get('additions', 0),
                'deletions': file.get('deletions', 0),
                'has_patch': bool(file.get('patch', ''))
            })
        
        return {
            'pr_title': pr_title,
            'pr_body': pr_body or 'No description provided',
            'files_changed': file_summary,
            'total_files': len(files_changed),
            'commits': commits[:10],  # Limit to first 10 commits
            'base_branch': base_branch,
            'head_branch': head_branch
        }
    
    def _generate_with_ai(self, context: Dict) -> str:
        """Generate documentation using AI service."""
        prompt = self._build_prompt(context)
        
        try:
            if self.provider == 'openai':
                return self._generate_openai(prompt)
            elif self.provider == 'anthropic':
                return self._generate_anthropic(prompt)
            elif self.provider == 'groq':
                return self._generate_groq(prompt)
            else:
                return self._generate_mock_documentation(context)
        
        except Exception as e:
            logger.error(f"Error generating documentation with AI: {str(e)}")
            return self._generate_mock_documentation(context)
    
    def _build_prompt(self, context: Dict) -> str:
        """Build the prompt for AI generation."""
        prompt = f"""You are a technical documentation expert. Generate comprehensive documentation for a merged pull request.

Pull Request Title: {context['pr_title']}

Description:
{context['pr_body']}

Files Changed ({context['total_files']} files):
"""
        for file in context['files_changed']:
            prompt += f"- {file['filename']} ({file['status']}, +{file['additions']}/-{file['deletions']})\n"
        
        if context['commits']:
            prompt += f"\nCommits:\n"
            for commit in context['commits']:
                prompt += f"- {commit[:100]}\n"
        
        prompt += """
Please generate documentation that includes:
1. Overview: A clear summary of what was changed and why
2. Changes: Detailed description of the changes made
3. Impact: What parts of the system are affected
4. Usage: If applicable, how to use new features or changes
5. Technical Details: Important technical notes for developers

Format the output as clean markdown with proper headings and structure.
"""
        return prompt
    
    def _generate_openai(self, prompt: str) -> str:
        """Generate using OpenAI API."""
        try:
            # Try new OpenAI SDK first
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a technical documentation expert. Generate clear, comprehensive documentation in markdown format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except ImportError:
            # Fallback to old OpenAI API
            import openai
            openai.api_key = self.api_key
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a technical documentation expert. Generate clear, comprehensive documentation in markdown format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            return response.choices[0].message.content
    
    def _generate_anthropic(self, prompt: str) -> str:
        """Generate using Anthropic Claude API."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=2000,
            temperature=0.3,
            system="You are a technical documentation expert. Generate clear, comprehensive documentation in markdown format.",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return response.content[0].text
    
    def _generate_groq(self, prompt: str) -> str:
        """Generate using Groq API."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a technical documentation expert. Generate clear, comprehensive documentation in markdown format."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=2000
        )
        return response.choices[0].message.content
    
    def _generate_mock_documentation(self, context: Dict) -> str:
        """Generate mock documentation when AI is not available."""
        doc = f"""# {context['pr_title']}

## Overview

This pull request was merged from `{context['head_branch']}` into `{context['base_branch']}`.

## Description

{context['pr_body'] or 'No description provided.'}

## Changes

This PR modified {context['total_files']} file(s):

"""
        for file in context['files_changed']:
            doc += f"- **{file['filename']}** ({file['status']}, +{file['additions']}/-{file['deletions']})\n"
        
        if context['commits']:
            doc += "\n## Commits\n\n"
            for commit in context['commits']:
                doc += f"- {commit}\n"
        
        doc += "\n---\n*Note: This documentation was auto-generated. For detailed changes, please review the pull request.*\n"
        
        return doc

