"""
Comprehensive tests for jarvis/classes/github.py
Targets: GitHubManager
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestGitHubImport:
    """Test github module imports."""
    
    def test_github_import(self):
        from jarvis.classes import github
        assert github is not None
    
    def test_github_manager_import(self):
        from jarvis.classes.github import GitHubManager
        assert GitHubManager is not None


class TestGitHubManagerInit:
    """Test GitHubManager initialization."""
    
    def test_init_default(self):
        from jarvis.classes.github import GitHubManager
        gm = GitHubManager()
        assert gm.offline_mode is False
        assert gm.api_base == "https://api.github.com"
    
    def test_init_offline(self):
        from jarvis.classes.github import GitHubManager
        gm = GitHubManager(offline_mode=True)
        assert gm.offline_mode is True


class TestGetStatus:
    """Test get_status method."""
    
    def test_get_status_offline(self):
        from jarvis.classes.github import GitHubManager
        gm = GitHubManager(offline_mode=True)
        result = gm.get_status()
        assert "Offline" in result
    
    def test_get_status_no_token(self):
        from jarvis.classes.github import GitHubManager
        gm = GitHubManager()
        gm.token = None
        gm.username = None
        result = gm.get_status()
        assert isinstance(result, str)


class TestGetPullRequests:
    """Test get_pull_requests method."""
    
    def test_get_prs_offline(self):
        from jarvis.classes.github import GitHubManager
        gm = GitHubManager(offline_mode=True)
        result = gm.get_pull_requests()
        assert "Offline" in result


class TestGetIssues:
    """Test get_issues method if exists."""
    
    def test_github_manager_exists(self):
        from jarvis.classes.github import GitHubManager
        gm = GitHubManager()
        assert gm is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
