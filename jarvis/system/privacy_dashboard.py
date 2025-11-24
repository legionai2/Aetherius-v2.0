"""
Privacy Dashboard - Audit privacy and security settings.
Phase 3: Comprehensive privacy checks and recommendations.
"""

import os
import stat
from datetime import datetime, timedelta
from typing import Dict, List, Any


class PrivacyDashboard:
    """
    Privacy and security audit dashboard.
    Checks file permissions, key rotation, audit logs, etc.
    """
    
    def __init__(self, cipher=None):
        """
        Initialize privacy dashboard.
        
        Args:
            cipher: Optional Fernet cipher for key checks
        """
        self.cipher = cipher
        self.checks = []
    
    def run_audit(self) -> Dict[str, Any]:
        """
        Run comprehensive privacy audit (Phase 3).
        
        Returns:
            dict: Audit results with checks and recommendations
        """
        results = {
            "timestamp": datetime.now().isoformat(),
            "checks": [],
            "score": 0,
            "max_score": 0,
            "recommendations": []
        }
        
        # Check file permissions
        results["checks"].append(self._check_file_permissions())
        
        # Check encryption status
        results["checks"].append(self._check_encryption())
        
        # Check gitignore coverage
        results["checks"].append(self._check_gitignore())
        
        # Check for sensitive data exposure
        results["checks"].append(self._check_sensitive_files())
        
        # Check key rotation
        results["checks"].append(self._check_key_rotation())
        
        # Calculate score
        for check in results["checks"]:
            results["max_score"] += 1
            if check["status"] == "pass":
                results["score"] += 1
        
        # Generate recommendations
        results["recommendations"] = self._generate_recommendations(results["checks"])
        
        return results
    
    def _check_file_permissions(self) -> Dict[str, Any]:
        """Check encrypted file permissions (should be 600)."""
        encrypted_files = [
            "tasks.enc", "notes.enc", "passwords.enc", "clipboard.enc",
            "habits.enc", "sync_queue.enc", "memory.enc"
        ]
        
        issues = []
        secure_count = 0
        
        for filename in encrypted_files:
            if os.path.exists(filename):
                file_stat = os.stat(filename)
                perms = stat.filemode(file_stat.st_mode)
                
                # Check if permissions are 600 (rw-------)
                if perms == "-rw-------":
                    secure_count += 1
                else:
                    issues.append(f"{filename}: {perms} (should be -rw-------)")
        
        status = "pass" if len(issues) == 0 else "warn"
        
        return {
            "name": "File Permissions",
            "status": status,
            "details": f"{secure_count}/{len([f for f in encrypted_files if os.path.exists(f)])} encrypted files secure",
            "issues": issues
        }
    
    def _check_encryption(self) -> Dict[str, Any]:
        """Check if sensitive data is encrypted."""
        encrypted_files = [
            "tasks.enc", "notes.enc", "passwords.enc", "clipboard.enc"
        ]
        
        plaintext_equivalents = [
            "tasks.json", "notes.json", "passwords.json", "clipboard.json"
        ]
        
        issues = []
        for plaintext in plaintext_equivalents:
            if os.path.exists(plaintext):
                issues.append(f"Plaintext file exists: {plaintext}")
        
        encrypted_count = sum(1 for f in encrypted_files if os.path.exists(f))
        
        status = "pass" if len(issues) == 0 else "fail"
        
        return {
            "name": "Data Encryption",
            "status": status,
            "details": f"{encrypted_count} encrypted data files found",
            "issues": issues
        }
    
    def _check_gitignore(self) -> Dict[str, Any]:
        """Check if sensitive files are in .gitignore."""
        required_ignores = [
            "*.enc", "*.key", ".env", "*.log",
            "passwords.enc", "sync_queue.enc", "memory.enc"
        ]
        
        issues = []
        
        if os.path.exists(".gitignore"):
            with open(".gitignore", "r") as f:
                gitignore_content = f.read()
            
            for pattern in required_ignores:
                if pattern not in gitignore_content:
                    issues.append(f"Pattern not in .gitignore: {pattern}")
        else:
            issues.append("No .gitignore file found")
        
        status = "pass" if len(issues) == 0 else "warn"
        
        return {
            "name": "Git Privacy",
            "status": status,
            "details": f"{len(required_ignores) - len(issues)}/{len(required_ignores)} patterns covered",
            "issues": issues
        }
    
    def _check_sensitive_files(self) -> Dict[str, Any]:
        """Check for accidentally exposed sensitive files."""
        sensitive_patterns = [".key", ".pem", ".env", "secret", "token", "password"]
        
        issues = []
        
        for root, dirs, files in os.walk("."):
            # Skip hidden and common excludes
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['node_modules', '__pycache__', 'venv']]
            
            for file in files:
                file_lower = file.lower()
                for pattern in sensitive_patterns:
                    if pattern in file_lower and not file.endswith(".enc"):
                        full_path = os.path.join(root, file)
                        # Check if in gitignore
                        issues.append(f"Potential sensitive file: {full_path}")
                        break
        
        status = "pass" if len(issues) == 0 else "warn"
        
        return {
            "name": "Sensitive File Detection",
            "status": status,
            "details": f"{len(issues)} potential exposure(s) detected",
            "issues": issues[:10]  # Limit to first 10
        }
    
    def _check_key_rotation(self) -> Dict[str, Any]:
        """Check key rotation status (mock for Phase 3)."""
        # In production, check actual key age from metadata
        key_file = "encryption.key"
        
        if os.path.exists(key_file):
            file_stat = os.stat(key_file)
            age_days = (datetime.now() - datetime.fromtimestamp(file_stat.st_mtime)).days
            
            status = "pass" if age_days < 90 else "warn"
            
            return {
                "name": "Key Rotation",
                "status": status,
                "details": f"Encryption key age: {age_days} days (rotate every 90 days)",
                "issues": [] if age_days < 90 else ["Key older than 90 days"]
            }
        else:
            return {
                "name": "Key Rotation",
                "status": "warn",
                "details": "No encryption key file found",
                "issues": ["Cannot verify key age"]
            }
    
    def _generate_recommendations(self, checks: List[Dict[str, Any]]) -> List[str]:
        """Generate privacy recommendations based on checks."""
        recommendations = []
        
        for check in checks:
            if check["status"] in ["warn", "fail"] and check["issues"]:
                recommendations.append(f"🔒 {check['name']}: {check['issues'][0]}")
        
        if not recommendations:
            recommendations.append("✅ All privacy checks passed! Keep up the good security practices.")
        
        return recommendations
    
    def format_audit(self, results: Dict[str, Any]) -> str:
        """
        Format audit results for display.
        
        Args:
            results: Audit results from run_audit()
            
        Returns:
            str: Formatted audit report
        """
        score_pct = (results["score"] / results["max_score"] * 100) if results["max_score"] > 0 else 0
        
        output = f"""🔒 **Privacy & Security Audit**
{'=' * 60}
Overall Score: {results['score']}/{results['max_score']} ({score_pct:.0f}%)
Timestamp: {results['timestamp']}

**Checks:**
"""
        
        for check in results["checks"]:
            status_emoji = "✅" if check["status"] == "pass" else "⚠️" if check["status"] == "warn" else "❌"
            output += f"\n{status_emoji} {check['name']}: {check['details']}\n"
            
            if check["issues"]:
                for issue in check["issues"][:3]:
                    output += f"   • {issue}\n"
        
        output += f"\n**Recommendations:**\n"
        for rec in results["recommendations"][:5]:
            output += f"  {rec}\n"
        
        output += "\n" + "=" * 60
        return output
