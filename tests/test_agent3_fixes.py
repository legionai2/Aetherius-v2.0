"""
Tests for Agent 3 fixes: Dynamic user addressing, persistent memory, and language tweaks.
"""

import os
import pytest
import tempfile
import shutil
from unittest.mock import patch, MagicMock


class TestDynamicUserAddressing:
    """Tests for Step 1: Dynamic user addressing."""
    
    def test_username_from_env(self):
        """Username should come from AETHERIUS_USERNAME env var."""
        with patch.dict(os.environ, {"AETHERIUS_USERNAME": "Legion"}):
            from jarvis.utils import AETHERIUS_USERNAME
            # Re-import to get fresh value
            import importlib
            import jarvis.utils as utils_module
            importlib.reload(utils_module)
            assert utils_module.AETHERIUS_USERNAME == "Legion"
    
    def test_load_memory_uses_env_username(self):
        """load_memory should use AETHERIUS_USERNAME for new users."""
        with patch.dict(os.environ, {"AETHERIUS_USERNAME": "TestUser", "AETHERIUS_LOCATION": "TestLocation"}):
            import importlib
            import jarvis.utils as utils_module
            importlib.reload(utils_module)
            
            # Mock that memory file doesn't exist
            with patch('os.path.exists', return_value=False):
                memory = utils_module.load_memory()
                assert memory["profile"]["name"] == "TestUser"
                assert memory["profile"]["location"] == "TestLocation"
    
    def test_fallback_to_user_when_no_env(self):
        """Should fallback to 'User' when AETHERIUS_USERNAME not set."""
        # Clear both old and new env vars
        env_clear = {"AETHERIUS_USERNAME": "", "AETHERIUS_LOCATION": "", "JARVIS_USERNAME": "", "JARVIS_LOCATION": ""}
        with patch.dict(os.environ, env_clear, clear=False):
            import importlib
            import jarvis.utils as utils_module
            importlib.reload(utils_module)
            
            with patch('os.path.exists', return_value=False):
                memory = utils_module.load_memory()
                assert memory["profile"]["name"] == "User"
                assert memory["profile"]["location"] == "Unknown"
    
    def test_briefing_uses_dynamic_username(self):
        """DailyBriefing should use dynamic username."""
        with patch.dict(os.environ, {"AETHERIUS_USERNAME": "Commander"}):
            from jarvis.classes.briefing import get_username
            # The function should return env var value
            assert get_username() == "Commander"


class TestPersistentMemory:
    """Tests for Step 2: Persistent memory with AURA."""
    
    @pytest.fixture
    def temp_db(self):
        """Create a temporary database for testing."""
        temp_dir = tempfile.mkdtemp()
        db_path = os.path.join(temp_dir, "test.db")
        yield db_path
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_storage_manager_preference_set_get(self, temp_db):
        """StorageManager should persist and retrieve preferences."""
        from jarvis.classes.storage import StorageManager
        
        storage = StorageManager(db_path=temp_db, pool_size=2)
        
        # Set preference
        result = storage.set_preference("username", "TestName")
        assert result is True
        
        # Get preference
        value = storage.get_preference("username")
        assert value == "TestName"
        
        storage.close()
    
    def test_storage_manager_preference_update(self, temp_db):
        """StorageManager should update existing preferences."""
        from jarvis.classes.storage import StorageManager
        
        storage = StorageManager(db_path=temp_db, pool_size=2)
        
        storage.set_preference("formality", "casual")
        storage.set_preference("formality", "formal")
        
        value = storage.get_preference("formality")
        assert value == "formal"
        
        storage.close()
    
    def test_storage_manager_get_all_preferences(self, temp_db):
        """StorageManager should return all preferences."""
        from jarvis.classes.storage import StorageManager
        
        storage = StorageManager(db_path=temp_db, pool_size=2)
        
        storage.set_preference("key1", "value1")
        storage.set_preference("key2", "value2")
        
        prefs = storage.get_all_preferences()
        assert prefs["key1"] == "value1"
        assert prefs["key2"] == "value2"
        
        storage.close()
    
    def test_storage_manager_preference_default(self, temp_db):
        """StorageManager should return default for missing preference."""
        from jarvis.classes.storage import StorageManager
        
        storage = StorageManager(db_path=temp_db, pool_size=2)
        
        value = storage.get_preference("nonexistent", "default_value")
        assert value == "default_value"
        
        storage.close()
    
    def test_aura_set_username(self):
        """AURA should set and persist username."""
        from jarvis.classes.aura import AURA
        
        aura = AURA(persist=False)  # Disable persistence for isolated test
        result = aura.set_username("Legion")
        
        assert "Legion" in result
        assert aura.get_username() == "Legion"
    
    def test_aura_set_formality(self):
        """AURA should set formality level."""
        from jarvis.classes.aura import AURA
        
        aura = AURA(persist=False)
        
        result = aura.set_formality("casual")
        assert "casual" in result.lower()
        assert aura.user_preferences['formality'] == 'casual'
        
        result = aura.set_formality("formal")
        assert "formal" in result.lower()
        assert aura.user_preferences['formality'] == 'formal'
    
    def test_aura_invalid_formality(self):
        """AURA should reject invalid formality levels."""
        from jarvis.classes.aura import AURA
        
        aura = AURA(persist=False)
        result = aura.set_formality("super_formal")
        
        assert "Choose from" in result
    
    def test_aura_loads_env_defaults(self):
        """AURA should load defaults from environment variables."""
        with patch.dict(os.environ, {
            "AETHERIUS_USERNAME": "EnvUser",
            "AETHERIUS_FORMALITY": "formal"
        }):
            from jarvis.classes.aura import AURA
            aura = AURA(persist=False)
            
            assert aura.user_preferences['username'] == "EnvUser"
            assert aura.user_preferences['formality'] == "formal"


class TestLanguageTweaks:
    """Tests for Step 3: Concise butler tone and formality config."""
    
    def test_formality_styles_defined(self):
        """Formality styles should be defined in ask_grok context."""
        from jarvis.utils import AETHERIUS_FORMALITY
        
        assert AETHERIUS_FORMALITY in ['casual', 'balanced', 'formal', '']
    
    def test_casual_tone_example(self):
        """Casual formality should use contractions."""
        from jarvis.classes.aura import AURA
        
        aura = AURA(persist=False)
        response = aura.set_formality("casual")
        
        # Casual response should be informal
        assert "!" in response or "Alright" in response
    
    def test_formal_tone_example(self):
        """Formal formality should use complete sentences."""
        from jarvis.classes.aura import AURA
        
        aura = AURA(persist=False)
        response = aura.set_formality("formal")
        
        # Formal response should be elegant
        assert "Very well" in response or "shall" in response
    
    def test_balanced_tone_example(self):
        """Balanced formality should be neutral."""
        from jarvis.classes.aura import AURA
        
        aura = AURA(persist=False)
        response = aura.set_formality("balanced")
        
        # Balanced response
        assert "Understood" in response or "Balanced" in response


class TestNoHardcodedAlec:
    """Verify no hard-coded 'Alec' references remain in critical paths."""
    
    def test_main_py_no_hardcoded_alec(self):
        """main.py should not have hard-coded 'Alec' in ONLINE message."""
        with open("main.py", "r") as f:
            content = f.read()
        
        # The print statement should use dynamic username
        assert "AETHERIUS ONLINE for Alec" not in content
        assert "load_memory" in content  # Should use dynamic loading
    
    def test_utils_no_hardcoded_alec_in_defaults(self):
        """utils.py load_memory should not default to 'Alec'."""
        with open("jarvis/utils.py", "r") as f:
            content = f.read()
        
        # Default should be dynamic
        assert '"name": "Alec"' not in content
        assert "AETHERIUS_USERNAME" in content
    
    def test_briefing_no_hardcoded_alec(self):
        """briefing.py should not have hard-coded 'Alec'."""
        with open("jarvis/classes/briefing.py", "r") as f:
            content = f.read()
        
        assert "Alec" not in content
        assert "get_username()" in content


class TestIntegration:
    """Integration tests for the complete flow."""
    
    @pytest.fixture
    def temp_db(self):
        """Create a temporary database for testing."""
        temp_dir = tempfile.mkdtemp()
        db_path = os.path.join(temp_dir, "test.db")
        yield db_path
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_preference_persists_across_aura_instances(self, temp_db):
        """Preferences should persist across AURA instances."""
        from jarvis.classes.storage import StorageManager
        
        # First instance sets preference
        storage1 = StorageManager(db_path=temp_db, pool_size=2)
        storage1.set_preference("username", "PersistentUser")
        storage1.close()
        
        # Second instance reads preference
        storage2 = StorageManager(db_path=temp_db, pool_size=2)
        value = storage2.get_preference("username")
        assert value == "PersistentUser"
        storage2.close()
    
    def test_username_greeting_flow(self):
        """Full flow: set username -> briefing uses it."""
        with patch.dict(os.environ, {"AETHERIUS_USERNAME": "Commander"}):
            from jarvis.classes.briefing import get_username
            
            username = get_username()
            assert username == "Commander"
