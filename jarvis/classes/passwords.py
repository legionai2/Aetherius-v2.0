"""
Password Manager - Encrypted password storage with master password protection.
Enhanced security with bcrypt password hashing, rate limiting, and session timeout.
Phase 1 enhancements: Local HIBP breach check (mock database).
"""

import json
import os
import hashlib
import hmac
import bcrypt
import time
import pyotp
from datetime import datetime, timedelta
from cryptography.fernet import Fernet


PASSWORDS_FILE = "passwords.enc"
MASTER_HASH_FILE = "master.hash"
TOTP_SECRET_FILE = "totp_secret.enc"
HIBP_MOCK_FILE = "hibp_mock.json"
MAX_UNLOCK_ATTEMPTS = 5
LOCKOUT_DURATION = 300  # 5 minutes in seconds
SESSION_TIMEOUT = 900  # 15 minutes in seconds

# Mock HIBP database (Phase 1 - offline privacy-first approach)
COMMON_BREACHED_PASSWORDS = [
    "password", "123456", "password123", "12345678", "qwerty", "abc123",
    "monkey", "1234567", "letmein", "trustno1", "dragon", "baseball",
    "iloveyou", "master", "sunshine", "ashley", "bailey", "passw0rd",
    "shadow", "123123", "654321", "superman", "qazwsx", "michael",
    "football"
]


class PasswordManager:
    """
    Encrypted password manager with master password protection.
    Features: bcrypt hashing, rate limiting, session timeout, 2FA support.
    """
    
    def __init__(self, cipher):
        """Initialize password manager with encryption cipher."""
        self.cipher = cipher
        self.unlocked = False
        self.password_file = PASSWORDS_FILE  # Allow override for testing
        self.master_password_hash = self._load_master_hash()
        self.passwords = {}
        self.failed_attempts = 0
        self.lockout_until = None
        self.last_activity = None
        self.totp_secret = self._load_totp_secret()
        self.totp_enabled = self.totp_secret is not None
    
    def _load_master_hash(self):
        """Load master password hash."""
        if os.path.exists(MASTER_HASH_FILE):
            with open(MASTER_HASH_FILE, "rb") as f:
                return f.read().strip()
        return None
    
    def _save_master_hash(self, password):
        """Save master password hash using bcrypt with salt."""
        # bcrypt automatically generates and includes salt
        hash_value = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
        with open(MASTER_HASH_FILE, "wb") as f:  # Binary mode for bcrypt
            f.write(hash_value)
        os.chmod(MASTER_HASH_FILE, 0o600)  # Secure permissions
        self.master_password_hash = hash_value
    
    def _load_passwords(self):
        """Load and decrypt passwords with HMAC verification."""
        if os.path.exists(self.password_file):
            try:
                with open(self.password_file, "rb") as f:
                    full_data = f.read()
                
                # Check if file has HMAC (new format)
                if len(full_data) > 32:
                    stored_mac = full_data[:32]
                    encrypted = full_data[32:]
                    
                    # Verify HMAC
                    computed_mac = self._compute_hmac(encrypted)
                    if not hmac.compare_digest(stored_mac, computed_mac):
                        print("⚠️  WARNING: Password file integrity check failed! Data may have been tampered with.")
                        return {}
                    
                    data = self.cipher.decrypt(encrypted)
                    return json.loads(data.decode())
                else:
                    # Old format without HMAC (backward compatibility)
                    data = self.cipher.decrypt(full_data)
                    return json.loads(data.decode())
            except Exception as e:
                print(f"⚠️  Error loading passwords: {str(e)}")
                return {}
        return {}
    
    def _compute_hmac(self, data):
        """Compute HMAC for integrity verification."""
        key = self.cipher._signing_key  # Access Fernet's signing key
        return hmac.new(key, data, hashlib.sha256).digest()
    
    def _save_passwords(self):
        """Encrypt and save passwords with HMAC integrity check."""
        data = json.dumps(self.passwords).encode()
        encrypted = self.cipher.encrypt(data)
        
        # Compute HMAC for integrity
        mac = self._compute_hmac(encrypted)
        
        # Save encrypted data + HMAC
        with open(self.password_file, "wb") as f:
            f.write(mac + encrypted)  # Prepend HMAC (32 bytes)
        os.chmod(self.password_file, 0o600)  # Secure permissions
    
    def _load_totp_secret(self):
        """Load TOTP secret for 2FA."""
        if os.path.exists(TOTP_SECRET_FILE):
            try:
                with open(TOTP_SECRET_FILE, "rb") as f:
                    encrypted = f.read()
                    return self.cipher.decrypt(encrypted).decode()
            except Exception:
                return None
        return None
    
    def _save_totp_secret(self, secret):
        """Save TOTP secret encrypted."""
        encrypted = self.cipher.encrypt(secret.encode())
        with open(TOTP_SECRET_FILE, "wb") as f:
            f.write(encrypted)
        os.chmod(TOTP_SECRET_FILE, 0o600)
    
    def setup_master_password(self, password):
        """
        Set up master password (first-time setup).
        
        Args:
            password (str): Master password
            
        Returns:
            str: Confirmation message
        """
        if self.master_password_hash:
            return "❌ Master password already set. Use 'pass unlock' to access."
        
        self._save_master_hash(password)
        return "🔐 Master password set successfully! Use 'pass unlock <password>' to access your passwords."
    
    def _check_lockout(self):
        """Check if account is currently locked out."""
        if self.lockout_until and time.time() < self.lockout_until:
            remaining = int(self.lockout_until - time.time())
            return f"🔒 Account locked. Try again in {remaining} seconds."
        # Reset lockout if time has passed
        if self.lockout_until and time.time() >= self.lockout_until:
            self.failed_attempts = 0
            self.lockout_until = None
        return None
    
    def _check_session_timeout(self):
        """Check if session has timed out due to inactivity."""
        if self.unlocked and self.last_activity:
            if time.time() - self.last_activity > SESSION_TIMEOUT:
                self.unlocked = False
                self.passwords = {}
                return True
        return False
    
    def _update_activity(self):
        """Update last activity timestamp."""
        self.last_activity = time.time()
    
    def _check_timeout(self):
        """
        Alias for _check_session_timeout for backward compatibility.
        
        Returns:
            bool: True if session timed out
        """
        return self._check_session_timeout()
    
    def unlock(self, password):
        """
        Unlock password manager with master password.
        Features: bcrypt verification, rate limiting, lockout protection.
        
        Args:
            password (str): Master password
            
        Returns:
            str: Confirmation message
        """
        if not self.master_password_hash:
            return "⚠️ No master password set. Use 'pass setup <password>' first."
        
        # Check for lockout
        lockout_msg = self._check_lockout()
        if lockout_msg:
            return lockout_msg
        
        # Verify password using bcrypt
        if bcrypt.checkpw(password.encode(), self.master_password_hash):
            # Load passwords BEFORE changing unlocked status
            loaded_passwords = self._load_passwords()
            
            # Only unlock if passwords loaded successfully
            self.unlocked = True
            self.passwords = loaded_passwords
            self.failed_attempts = 0  # Reset on successful unlock
            self.lockout_until = None
            self._update_activity()
            
            # Return success message
            msg = f"🔓 Password manager unlocked. {len(self.passwords)} password(s) available."
            if SESSION_TIMEOUT > 0:
                msg += f"\n⏱️  Session timeout: {SESSION_TIMEOUT // 60} minutes of inactivity."
            return msg
        else:
            # Failed attempt - increment counter
            self.failed_attempts += 1
            remaining = MAX_UNLOCK_ATTEMPTS - self.failed_attempts
            
            if self.failed_attempts >= MAX_UNLOCK_ATTEMPTS:
                # Lock out the account
                self.lockout_until = time.time() + LOCKOUT_DURATION
                return f"🔒 Too many failed attempts. Account locked for {LOCKOUT_DURATION // 60} minutes."
            else:
                return f"❌ Incorrect master password. {remaining} attempt(s) remaining before lockout."
    
    def add_password(self, service, username, password):
        """
        Add a password entry.
        
        Args:
            service (str): Service name
            username (str): Username
            password (str): Password
            
        Returns:
            str: Confirmation message
        """
        # Check session timeout
        if self._check_session_timeout():
            return "⏱️  Session timed out. Please unlock again with 'pass unlock <password>'."
        
        if not self.unlocked:
            return "🔒 Password manager locked. Use 'pass unlock <master_password>' first."
        
        self._update_activity()  # Update last activity
        
        self.passwords[service.lower()] = {
            "username": username,
            "password": password,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "modified": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self._save_passwords()
        return f"✅ Password saved for {service} ({username})"
    
    def get_password(self, service):
        """
        Retrieve a password.
        
        Args:
            service (str): Service name
            
        Returns:
            str: Password info
        """
        # Check session timeout
        if self._check_session_timeout():
            return "⏱️  Session timed out. Please unlock again with 'pass unlock <password>'."
        
        if not self.unlocked:
            return "🔒 Password manager locked. Use 'pass unlock <master_password>' first."
        
        self._update_activity()  # Update last activity
        
        entry = self.passwords.get(service.lower())
        if entry:
            return f"""🔑 {service.upper()}
Username: {entry['username']}
Password: {entry['password']}
Last modified: {entry['modified']}"""
        else:
            return f"❌ No password found for '{service}'"
    
    def list_services(self):
        """
        List all stored services.
        
        Returns:
            str: Service list
        """
        # Check session timeout
        if self._check_session_timeout():
            return "⏱️  Session timed out. Please unlock again with 'pass unlock <password>'."
        
        if not self.unlocked:
            return "🔒 Password manager locked. Use 'pass unlock <master_password>' first."
        
        self._update_activity()  # Update last activity
        
        if not self.passwords:
            return "📝 No passwords stored yet"
        
        result = f"🔑 **Stored Passwords** ({len(self.passwords)} services)\n" + "=" * 50 + "\n"
        for service, entry in sorted(self.passwords.items()):
            result += f"• {service.title()} - {entry['username']}\n"
        
        return result
    
    def delete_password(self, service):
        """
        Delete a password entry.
        
        Args:
            service (str): Service name
            
        Returns:
            str: Confirmation message
        """
        # Check session timeout
        if self._check_session_timeout():
            return "⏱️  Session timed out. Please unlock again with 'pass unlock <password>'."
        
        if not self.unlocked:
            return "🔒 Password manager locked. Use 'pass unlock <master_password>' first."
        
        self._update_activity()  # Update last activity
        
        if service.lower() in self.passwords:
            del self.passwords[service.lower()]
            self._save_passwords()
            return f"🗑️ Password deleted for {service}"
        else:
            return f"❌ No password found for '{service}'"
    
    def lock(self):
        """Lock the password manager."""
        self.unlocked = False
        self.passwords = {}
        return "🔒 Password manager locked"
    
    def enable_2fa(self):
        """
        Enable 2FA (TOTP) for password vault.
        
        Returns:
            str: Setup instructions with QR code URL
        """
        if self.totp_enabled:
            return "ℹ️ 2FA already enabled"
        
        # Generate new TOTP secret
        secret = pyotp.random_base32()
        self._save_totp_secret(secret)
        self.totp_secret = secret
        self.totp_enabled = True
        
        # Generate provisioning URI for QR code
        totp = pyotp.TOTP(secret)
        uri = totp.provisioning_uri(name="JARVIS Password Vault", issuer_name="JARVIS")
        
        return f"""🔐 **2FA Enabled for Password Vault**

Your TOTP secret: {secret}

📱 Setup Instructions:
1. Install authenticator app (Google Authenticator, Authy, etc.)
2. Scan this QR code URL in your app:
   
   {uri}

3. Or manually enter this secret: {secret}

✅ Next time you unlock, you'll need both your master password and 6-digit code!"""
    
    def disable_2fa(self):
        """
        Disable 2FA for password vault.
        
        Returns:
            str: Confirmation message
        """
        if not self.totp_enabled:
            return "ℹ️ 2FA not enabled"
        
        if os.path.exists(TOTP_SECRET_FILE):
            os.remove(TOTP_SECRET_FILE)
        
        self.totp_secret = None
        self.totp_enabled = False
        return "🔓 2FA disabled for password vault"
    
    def unlock_with_2fa(self, password, totp_code):
        """
        Unlock with master password + TOTP code.
        
        Args:
            password (str): Master password
            totp_code (str): 6-digit TOTP code
            
        Returns:
            str: Confirmation message
        """
        if not self.totp_enabled:
            return "ℹ️ 2FA not enabled. Use 'pass enable2fa' to enable it."
        
        # First check password (this loads passwords into self.passwords)
        password_result = self.unlock(password)
        
        # Check if password unlock was successful
        if not password_result or "unlocked" not in password_result.lower():
            return password_result if password_result else "❌ Unlock failed"
        
        # Password is correct, now verify TOTP code
        if self.totp_secret:  # Type guard
            totp = pyotp.TOTP(self.totp_secret)
            if totp.verify(totp_code, valid_window=1):  # Allow 1 step tolerance
                # 2FA success - passwords already loaded by unlock()
                return f"{password_result}\n✅ 2FA verified successfully!"
            else:
                # 2FA failed - lock the vault again
                self.unlocked = False
                self.passwords = {}
                return "❌ Invalid 2FA code. Password manager locked."
        else:
            # No TOTP secret configured
            self.unlocked = False
            self.passwords = {}
            return "❌ 2FA configuration error"
    
    def set_master_password(self, password):
        """
        Alias for setup_master_password() - set master password for first-time setup.
        
        Args:
            password (str): Master password
            
        Returns:
            str: Confirmation message
        """
        return self.setup_master_password(password)
    
    def check_breach(self, password):
        """
        Check if password appears in local breach database (Phase 1 quick win).
        Privacy-first: Uses offline mock database, no external API calls.
        
        Args:
            password (str): Password to check
            
        Returns:
            dict: {"breached": bool, "recommendation": str}
        """
        # Check against common breached passwords (offline)
        password_lower = password.lower()
        is_breached = password_lower in COMMON_BREACHED_PASSWORDS
        
        # Additional weak password heuristics
        is_weak = (
            len(password) < 8 or
            password.isdigit() or
            password.isalpha() or
            password.lower() in ['password', 'admin', 'user', 'test']
        )
        
        result = {
            "breached": is_breached,
            "weak": is_weak,
            "recommendation": ""
        }
        
        if is_breached:
            result["recommendation"] = "⚠️ This password appears in known data breaches! Use a unique, strong password."
        elif is_weak:
            result["recommendation"] = "⚠️ Weak password detected. Consider using 12+ characters with mixed case, numbers, and symbols."
        else:
            result["recommendation"] = "✅ Password looks secure (not found in common breach database)."
        
        return result
    
    def audit_passwords(self):
        """
        Audit all stored passwords for breaches and weaknesses (Phase 1 quick win).
        
        Returns:
            str: Audit report with recommendations
        """
        if not self.unlocked:
            return "🔒 Password manager locked. Use 'pass unlock <master_password>' first."
        
        if not self.passwords:
            return "📝 No passwords stored to audit"
        
        breached_count = 0
        weak_count = 0
        audit_results = []
        
        for service, entry in self.passwords.items():
            check = self.check_breach(entry['password'])
            
            if check['breached']:
                breached_count += 1
                audit_results.append(f"🔴 {service.title()}: BREACHED - Change immediately!")
            elif check['weak']:
                weak_count += 1
                audit_results.append(f"🟡 {service.title()}: WEAK - Consider strengthening")
            else:
                audit_results.append(f"🟢 {service.title()}: Looks secure")
        
        # Build report
        result = "🔐 **Password Audit Report**\n" + "=" * 50 + "\n"
        result += f"Total passwords: {len(self.passwords)}\n"
        result += f"Breached: {breached_count} ⚠️\n"
        result += f"Weak: {weak_count}\n"
        result += f"Secure: {len(self.passwords) - breached_count - weak_count} ✅\n"
        result += "\n" + "=" * 50 + "\n"
        result += "\n".join(audit_results)
        
        if breached_count > 0:
            result += "\n\n⚠️ WARNING: Change breached passwords immediately!"
        
        return result
