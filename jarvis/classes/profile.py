"""
Profile Sync - User profile management and synchronization.
"""

import json
from datetime import datetime


PROFILE_FILE = "atherius_profile.json"


class ProfileSync:
    """
    Manage user profile data with sync capabilities.
    """
    
    def __init__(self, profile_file=PROFILE_FILE):
        """
        Initialize profile sync.
        
        Args:
            profile_file (str): Profile storage file path
        """
        self.profile_file = profile_file
        self.profile = self._load_profile()
    
    def _load_profile(self):
        """Load profile from file or create default."""
        try:
            with open(self.profile_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {
                'name': 'User',
                'email': '',
                'bio': '',
                'location': '',
                'preferences': {
                    'theme': 'dark',
                    'notifications': True,
                    'voice_enabled': False
                },
                'banner_url': '',
                'signature': '',
                'created_at': datetime.now().isoformat(),
                'last_updated': datetime.now().isoformat()
            }
    
    def sync(self):
        """
        Sync profile to storage.
        
        Returns:
            str: Sync status message
        """
        self.profile['last_updated'] = datetime.now().isoformat()
        with open(self.profile_file, 'w') as f:
            json.dump(self.profile, f, indent=2)
        return "Profile synced successfully"
    
    def update_field(self, field, value):
        """
        Update a profile field.
        
        Args:
            field (str): Field name
            value: New value
            
        Returns:
            str: Confirmation message
        """
        if field in self.profile:
            self.profile[field] = value
            self.sync()
            return f"Updated {field} to: {value}"
        return f"Unknown field: {field}"
    
    def update_preference(self, preference, value):
        """
        Update a preference setting.
        
        Args:
            preference (str): Preference name
            value: New value
            
        Returns:
            str: Confirmation message
        """
        self.profile['preferences'][preference] = value
        self.sync()
        return f"Preference '{preference}' updated"
    
    def get_profile(self):
        """
        Get full profile data.
        
        Returns:
            dict: Profile data
        """
        return self.profile
    
    def set_banner(self, banner_url):
        """
        Set profile banner URL.
        
        Args:
            banner_url (str): Banner image URL
            
        Returns:
            str: Confirmation message
        """
        return self.update_field('banner_url', banner_url)
    
    def set_signature(self, signature):
        """
        Set profile signature.
        
        Args:
            signature (str): Signature text
            
        Returns:
            str: Confirmation message
        """
        return self.update_field('signature', signature)
