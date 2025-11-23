"""
GitHub Manager - Repository tracking, PR status, and issue monitoring.
"""

import os
import requests


class GitHubManager:
    """
    GitHub integration for repo status, PRs, and issues (via GitHub API).
    """
    
    def __init__(self, offline_mode=False):
        """Initialize GitHub manager."""
        self.offline_mode = offline_mode
        self.token = os.getenv('GITHUB_TOKEN')
        self.username = os.getenv('GITHUB_USERNAME')
        self.api_base = "https://api.github.com"
    
    def get_status(self):
        """
        Get GitHub account status.
        
        Returns:
            str: Account and repo status
        """
        if self.offline_mode:
            return "🐙 Offline Mode: GitHub unavailable"
        
        if not self.token or not self.username:
            return self._get_setup_instructions()
        
        try:
            headers = {
                "Authorization": f"token {self.token}",
                "Accept": "application/vnd.github.v3+json"
            }
            
            # Get user info
            user_response = requests.get(f"{self.api_base}/user", headers=headers, timeout=10)
            if user_response.status_code != 200:
                return f"❌ GitHub API error: {user_response.status_code}"
            
            user_data = user_response.json()
            
            # Get repos
            repos_response = requests.get(f"{self.api_base}/user/repos?sort=updated&per_page=5", 
                                         headers=headers, timeout=10)
            repos = repos_response.json() if repos_response.status_code == 200 else []
            
            result = f"""🐙 **GitHub Status for {user_data['login']}**
{'=' * 50}
Public Repos: {user_data['public_repos']}
Followers: {user_data['followers']}
Following: {user_data['following']}

📂 **Recent Repositories:**"""
            
            for repo in repos[:5]:
                result += f"\n• {repo['name']} - {repo['description'] or 'No description'}"
                if repo.get('updated_at'):
                    result += f"\n  Updated: {repo['updated_at'][:10]}"
            
            return result
            
        except requests.exceptions.Timeout:
            return "⏱️ GitHub API timeout. Please try again."
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def get_pull_requests(self, repo_name=None):
        """
        Get open pull requests.
        
        Args:
            repo_name (str): Specific repo or None for all
            
        Returns:
            str: PR list
        """
        if self.offline_mode:
            return "🐙 Offline Mode: GitHub unavailable"
        
        if not self.token or not self.username:
            return self._get_setup_instructions()
        
        try:
            headers = {
                "Authorization": f"token {self.token}",
                "Accept": "application/vnd.github.v3+json"
            }
            
            # Search for user's PRs
            query = f"author:{self.username} is:pr is:open"
            search_url = f"{self.api_base}/search/issues?q={query}&per_page=10"
            
            response = requests.get(search_url, headers=headers, timeout=10)
            if response.status_code != 200:
                return f"❌ GitHub API error: {response.status_code}"
            
            data = response.json()
            prs = data.get('items', [])
            
            if not prs:
                return "✨ No open pull requests found"
            
            result = f"🔀 **Open Pull Requests** ({len(prs)} found)\n" + "=" * 50 + "\n"
            
            for pr in prs[:10]:
                repo = pr['repository_url'].split('/')[-1]
                result += f"\n• #{pr['number']}: {pr['title']}"
                result += f"\n  Repo: {repo}"
                result += f"\n  Status: {pr['state']} | Created: {pr['created_at'][:10]}\n"
            
            return result
            
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def get_issues(self, repo_name=None):
        """
        Get open issues.
        
        Args:
            repo_name (str): Specific repo or None for all
            
        Returns:
            str: Issue list
        """
        if self.offline_mode:
            return "🐙 Offline Mode: GitHub unavailable"
        
        if not self.token or not self.username:
            return self._get_setup_instructions()
        
        try:
            headers = {
                "Authorization": f"token {self.token}",
                "Accept": "application/vnd.github.v3+json"
            }
            
            # Search for user's issues
            query = f"author:{self.username} is:issue is:open"
            search_url = f"{self.api_base}/search/issues?q={query}&per_page=10"
            
            response = requests.get(search_url, headers=headers, timeout=10)
            if response.status_code != 200:
                return f"❌ GitHub API error: {response.status_code}"
            
            data = response.json()
            issues = data.get('items', [])
            
            if not issues:
                return "✨ No open issues found"
            
            result = f"🐛 **Open Issues** ({len(issues)} found)\n" + "=" * 50 + "\n"
            
            for issue in issues[:10]:
                repo = issue['repository_url'].split('/')[-1]
                result += f"\n• #{issue['number']}: {issue['title']}"
                result += f"\n  Repo: {repo}"
                result += f"\n  Created: {issue['created_at'][:10]}\n"
            
            return result
            
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def _get_setup_instructions(self):
        """Get GitHub setup instructions."""
        return """🐙 **GitHub Integration Setup:**

**Steps:**
1. Create a GitHub Personal Access Token:
   - Go to github.com/settings/tokens
   - Click "Generate new token (classic)"
   - Select scopes: repo, user, read:org
   - Copy the token

2. Set environment variables:
   - GITHUB_TOKEN: Your personal access token
   - GITHUB_USERNAME: Your GitHub username

**Current Status:**
- Token configured: {'Yes' if self.token else 'No'}
- Username configured: {'Yes' if self.username else 'No'}

💡 Once configured, use 'github status', 'github prs', 'github issues'"""
