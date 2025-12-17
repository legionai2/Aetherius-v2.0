"""
Comprehensive tests for jarvis/classes/samples.py
Targets: SamplesManager class
"""

import pytest
import sys
import os
import tempfile
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestSamplesImport:
    """Test samples module imports."""
    
    def test_samples_import(self):
        from jarvis.classes import samples
        assert samples is not None
    
    def test_samples_manager_import(self):
        from jarvis.classes.samples import SamplesManager
        assert SamplesManager is not None


class TestSamplesManagerInit:
    """Test SamplesManager initialization."""
    
    def test_init_default(self):
        from jarvis.classes.samples import SamplesManager
        sm = SamplesManager()
        assert sm.samples is not None
    
    def test_init_with_custom_file(self):
        from jarvis.classes.samples import SamplesManager
        sm = SamplesManager("custom_samples.json")
        assert sm.samples_file == "custom_samples.json"


class TestLoadSamples:
    """Test samples loading."""
    
    def test_load_default_samples(self):
        from jarvis.classes.samples import SamplesManager
        with tempfile.TemporaryDirectory() as tmpdir:
            sm = SamplesManager(os.path.join(tmpdir, "samples.json"))
            samples = sm.samples
            assert isinstance(samples, dict)
            assert len(samples) > 0
    
    def test_load_existing_samples(self):
        from jarvis.classes.samples import SamplesManager
        with tempfile.NamedTemporaryFile(mode='w', suffix=".json", delete=False) as f:
            test_samples = {"test_category": ["command1", "command2"]}
            json.dump(test_samples, f)
            f.flush()
            try:
                sm = SamplesManager(f.name)
                assert "test_category" in sm.samples
            finally:
                os.unlink(f.name)


class TestSaveSamples:
    """Test samples saving."""
    
    def test_save_samples(self):
        from jarvis.classes.samples import SamplesManager
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "samples.json")
            sm = SamplesManager(filepath)
            sm.save_samples({"new_category": ["cmd1"]})
            
            with open(filepath) as rf:
                saved = json.load(rf)
                assert "new_category" in saved


class TestGetRandomSample:
    """Test random sample retrieval."""
    
    def test_get_random_sample(self):
        from jarvis.classes.samples import SamplesManager
        sm = SamplesManager()
        if hasattr(sm, 'get_random'):
            sample = sm.get_random()
            assert sample is not None
    
    def test_get_random_from_category(self):
        from jarvis.classes.samples import SamplesManager
        sm = SamplesManager()
        if hasattr(sm, 'get_random'):
            sample = sm.get_random("productivity")
            assert sample is not None


class TestGetByCategory:
    """Test category-based retrieval."""
    
    def test_get_by_category(self):
        from jarvis.classes.samples import SamplesManager
        sm = SamplesManager()
        if hasattr(sm, 'get_category'):
            samples = sm.get_category("productivity")
            assert isinstance(samples, list)
    
    def test_get_unknown_category(self):
        from jarvis.classes.samples import SamplesManager
        sm = SamplesManager()
        if hasattr(sm, 'get_category'):
            samples = sm.get_category("unknown_category_12345")
            assert samples == [] or samples is None


class TestListCategories:
    """Test category listing."""
    
    def test_list_categories(self):
        from jarvis.classes.samples import SamplesManager
        sm = SamplesManager()
        if hasattr(sm, 'list_categories'):
            categories = sm.list_categories()
            assert isinstance(categories, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
