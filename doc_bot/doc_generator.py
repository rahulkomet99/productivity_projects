"""
Documentation Generator
Handles saving and organizing generated documentation.
"""

import os
import json
from datetime import datetime
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class DocumentationGenerator:
    """Generates and manages documentation files."""
    
    def __init__(self, docs_path: str = './docs'):
        """
        Initialize documentation generator.
        
        Args:
            docs_path: Base path for storing documentation
        """
        self.docs_path = docs_path
        self._ensure_docs_directory()
    
    def _ensure_docs_directory(self):
        """Ensure the documentation directory exists."""
        os.makedirs(self.docs_path, exist_ok=True)
        os.makedirs(os.path.join(self.docs_path, 'prs'), exist_ok=True)
        os.makedirs(os.path.join(self.docs_path, 'changelog'), exist_ok=True)
    
    def save_documentation(
        self,
        pr_number: int,
        pr_title: str,
        documentation: str,
        repo_name: str,
        merge_commit_sha: Optional[str] = None
    ):
        """
        Save generated documentation.
        
        Args:
            pr_number: Pull request number
            pr_title: Pull request title
            documentation: Generated documentation content
            repo_name: Repository name (e.g., 'owner/repo')
            merge_commit_sha: SHA of the merge commit
        """
        try:
            # Sanitize PR title for filename
            safe_title = self._sanitize_filename(pr_title)
            filename = f"PR-{pr_number}-{safe_title}.md"
            filepath = os.path.join(self.docs_path, 'prs', filename)
            
            # Add metadata header
            full_doc = self._add_metadata_header(
                documentation, pr_number, pr_title, repo_name, merge_commit_sha
            )
            
            # Save individual PR documentation
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(full_doc)
            
            logger.info(f"Saved documentation to {filepath}")
            
            # Update changelog
            self._update_changelog(pr_number, pr_title, documentation, repo_name, merge_commit_sha)
            
            # Update main documentation index
            self._update_index(pr_number, pr_title, repo_name, filename)
            
        except Exception as e:
            logger.error(f"Error saving documentation: {str(e)}", exc_info=True)
            raise
    
    def _sanitize_filename(self, filename: str, max_length: int = 50) -> str:
        """Sanitize filename by removing invalid characters."""
        # Remove invalid characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '-')
        
        # Remove extra spaces and limit length
        filename = '-'.join(filename.split())
        if len(filename) > max_length:
            filename = filename[:max_length]
        
        return filename
    
    def _add_metadata_header(
        self,
        documentation: str,
        pr_number: int,
        pr_title: str,
        repo_name: str,
        merge_commit_sha: Optional[str]
    ) -> str:
        """Add metadata header to documentation."""
        timestamp = datetime.now().isoformat()
        
        header = f"""---
pr_number: {pr_number}
pr_title: {pr_title}
repo: {repo_name}
merged_at: {timestamp}
merge_commit: {merge_commit_sha or 'N/A'}
---

"""
        return header + documentation
    
    def _update_changelog(
        self,
        pr_number: int,
        pr_title: str,
        documentation: str,
        repo_name: str,
        merge_commit_sha: Optional[str]
    ):
        """Update the changelog with new PR entry."""
        changelog_path = os.path.join(self.docs_path, 'changelog', 'CHANGELOG.md')
        
        timestamp = datetime.now().strftime('%Y-%m-%d')
        entry = f"""
## [{pr_number}] - {timestamp}

### {pr_title}

{documentation[:500]}...

**Repository:** {repo_name}  
**Merge Commit:** {merge_commit_sha or 'N/A'}

---
"""
        
        # Read existing changelog or create new
        if os.path.exists(changelog_path):
            with open(changelog_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Insert at the beginning (after title if exists)
            if content.startswith('# Changelog'):
                content = content.replace('# Changelog', '# Changelog' + entry, 1)
            else:
                content = '# Changelog\n' + entry + content
        else:
            content = '# Changelog\n' + entry
        
        with open(changelog_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"Updated changelog: {changelog_path}")
    
    def _update_index(self, pr_number: int, pr_title: str, repo_name: str, filename: str):
        """Update the main documentation index."""
        index_path = os.path.join(self.docs_path, 'INDEX.md')
        
        timestamp = datetime.now().strftime('%Y-%m-%d')
        entry = f"- [{pr_number}] {pr_title} - [{repo_name}](./prs/{filename}) - {timestamp}\n"
        
        # Read existing index or create new
        if os.path.exists(index_path):
            with open(index_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Insert at the beginning (after title if exists)
            if content.startswith('# Documentation Index'):
                lines = content.split('\n')
                # Find first list item or add after title
                insert_pos = 1
                for i, line in enumerate(lines[1:], 1):
                    if line.strip().startswith('-'):
                        insert_pos = i
                        break
                lines.insert(insert_pos, entry)
                content = '\n'.join(lines)
            else:
                content = '# Documentation Index\n\n' + entry + content
        else:
            content = '# Documentation Index\n\n' + entry
        
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"Updated index: {index_path}")

