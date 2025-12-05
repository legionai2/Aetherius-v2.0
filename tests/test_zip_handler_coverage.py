"""Comprehensive tests for zip_handler.py - Target 90%+ coverage."""
import pytest
import os
import zipfile
from pathlib import Path
from unittest.mock import patch, MagicMock


class TestScanForThreats:
    """Test malware signature scanning."""
    
    def test_dangerous_extension_exe(self, tmp_path):
        from jarvis.classes.zip_handler import scan_for_threats
        test_file = tmp_path / "malware.exe"
        test_file.write_bytes(b'test content')
        is_safe, reason = scan_for_threats(test_file)
        assert is_safe == False
        assert "extension" in reason.lower()
    
    def test_dangerous_extension_dll(self, tmp_path):
        from jarvis.classes.zip_handler import scan_for_threats
        test_file = tmp_path / "bad.dll"
        test_file.write_bytes(b'test content')
        is_safe, reason = scan_for_threats(test_file)
        assert is_safe == False
    
    def test_dangerous_extension_bat(self, tmp_path):
        from jarvis.classes.zip_handler import scan_for_threats
        test_file = tmp_path / "script.bat"
        test_file.write_bytes(b'test content')
        is_safe, reason = scan_for_threats(test_file)
        assert is_safe == False
    
    def test_suspicious_signature_mz(self, tmp_path):
        from jarvis.classes.zip_handler import scan_for_threats
        test_file = tmp_path / "binary.bin"
        test_file.write_bytes(b'MZ\x90\x00' + b'\x00' * 60)
        is_safe, reason = scan_for_threats(test_file)
        assert is_safe == False
        assert "signature" in reason.lower()
    
    def test_suspicious_signature_shebang(self, tmp_path):
        from jarvis.classes.zip_handler import scan_for_threats
        test_file = tmp_path / "script.txt"
        test_file.write_bytes(b'#!/bin/bash\nrm -rf /')
        is_safe, reason = scan_for_threats(test_file)
        assert is_safe == False
    
    def test_suspicious_signature_script(self, tmp_path):
        from jarvis.classes.zip_handler import scan_for_threats
        test_file = tmp_path / "page.html"
        test_file.write_bytes(b'<script>alert("xss")</script>')
        is_safe, reason = scan_for_threats(test_file)
        assert is_safe == False
    
    def test_safe_file(self, tmp_path):
        from jarvis.classes.zip_handler import scan_for_threats
        test_file = tmp_path / "safe.txt"
        test_file.write_text("This is safe content")
        is_safe, reason = scan_for_threats(test_file)
        assert is_safe == True
        assert reason == "OK"
    
    def test_unreadable_file(self, tmp_path):
        from jarvis.classes.zip_handler import scan_for_threats
        test_file = tmp_path / "nonexistent.txt"
        is_safe, reason = scan_for_threats(test_file)
        assert is_safe == True


class TestExtractZip:
    """Test zip extraction."""
    
    @pytest.fixture
    def sample_zip(self, tmp_path):
        zip_path = tmp_path / "test.zip"
        with zipfile.ZipFile(zip_path, 'w') as zf:
            zf.writestr("file1.txt", "content 1")
            zf.writestr("file2.txt", "content 2")
        return zip_path, tmp_path / "extracted"
    
    def test_extract_simple_zip(self, sample_zip):
        from jarvis.classes.zip_handler import extract_zip
        zip_path, dest = sample_zip
        success, files, warnings = extract_zip(zip_path, dest)
        assert success == True
        assert "file1.txt" in files
        assert "file2.txt" in files
    
    def test_extract_nonexistent_zip(self, tmp_path):
        from jarvis.classes.zip_handler import extract_zip
        success, files, warnings = extract_zip(tmp_path / "missing.zip", tmp_path / "dest")
        assert success == False
        assert "not found" in warnings[0].lower()
    
    def test_extract_with_overwrite_warning(self, sample_zip):
        from jarvis.classes.zip_handler import extract_zip
        zip_path, dest = sample_zip
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "file1.txt").write_text("existing")
        success, files, warnings = extract_zip(zip_path, dest, confirm_overwrite=True)
        assert success == True
        assert any("overwriting" in w.lower() for w in warnings)
    
    def test_extract_with_threat_detection(self, tmp_path):
        from jarvis.classes.zip_handler import extract_zip
        zip_path = tmp_path / "dangerous.zip"
        with zipfile.ZipFile(zip_path, 'w') as zf:
            zf.writestr("safe.txt", "safe content")
            zf.writestr("script.bat", "@echo dangerous")
        dest = tmp_path / "extracted"
        success, files, warnings = extract_zip(zip_path, dest)
        assert success == True
        assert any("threat" in w.lower() or "dangerous" in w.lower() for w in warnings)
    
    def test_extract_encrypted_zip(self, tmp_path):
        from jarvis.classes.zip_handler import extract_zip
        zip_path = tmp_path / "encrypted.zip"
        dest = tmp_path / "extracted"
        
        plain_zip = tmp_path / "plain.zip"
        with zipfile.ZipFile(plain_zip, 'w') as zf:
            zf.writestr("file.txt", "content")
        
        with patch('jarvis.classes.zip_handler.decrypt', return_value=plain_zip.read_bytes()):
            zip_path.write_bytes(b'fake_encrypted_data')
            success, files, warnings = extract_zip(zip_path, dest, encrypted=True)
            assert success == True
    
    def test_extract_with_password(self, tmp_path):
        from jarvis.classes.zip_handler import extract_zip
        zip_path = tmp_path / "test.zip"
        dest = tmp_path / "extracted"
        
        with zipfile.ZipFile(zip_path, 'w') as zf:
            zf.writestr("file.txt", "content")
        
        success, files, warnings = extract_zip(zip_path, dest, password=None)
        assert success == True


class TestCreateZip:
    """Test zip creation."""
    
    @pytest.fixture
    def source_dir(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        (src / "file1.txt").write_text("content 1")
        (src / "file2.txt").write_text("content 2")
        subdir = src / "subdir"
        subdir.mkdir()
        (subdir / "nested.txt").write_text("nested content")
        return src
    
    def test_create_simple_zip(self, source_dir, tmp_path):
        from jarvis.classes.zip_handler import create_zip
        output = tmp_path / "output.zip"
        success, msg = create_zip(source_dir, output)
        assert success == True
        assert output.exists()
        with zipfile.ZipFile(output, 'r') as zf:
            assert len(zf.namelist()) >= 2
    
    def test_create_zip_nonexistent_source(self, tmp_path):
        from jarvis.classes.zip_handler import create_zip
        success, msg = create_zip(tmp_path / "missing", tmp_path / "out.zip")
        assert success == False
        assert "not found" in msg.lower()
    
    def test_create_zip_with_exclude(self, source_dir, tmp_path):
        from jarvis.classes.zip_handler import create_zip
        (source_dir / "test.pyc").write_bytes(b'compiled')
        output = tmp_path / "output.zip"
        success, msg = create_zip(source_dir, output, exclude_patterns=["*.pyc"])
        assert success == True
        with zipfile.ZipFile(output, 'r') as zf:
            assert not any(".pyc" in name for name in zf.namelist())
    
    def test_create_zip_exclude_directory(self, source_dir, tmp_path):
        from jarvis.classes.zip_handler import create_zip
        cache_dir = source_dir / "__pycache__"
        cache_dir.mkdir()
        (cache_dir / "file.pyc").write_bytes(b'cached')
        output = tmp_path / "output.zip"
        success, msg = create_zip(source_dir, output, exclude_patterns=["__pycache__"])
        assert success == True
        with zipfile.ZipFile(output, 'r') as zf:
            assert not any("__pycache__" in name for name in zf.namelist())
    
    def test_create_encrypted_zip(self, source_dir, tmp_path):
        from jarvis.classes.zip_handler import create_zip
        output = tmp_path / "encrypted.zip"
        
        with patch('jarvis.classes.zip_handler.encrypt', return_value=b'encrypted_data'):
            success, msg = create_zip(source_dir, output, encrypted=True)
            assert success == True
            assert output.read_bytes() == b'encrypted_data'
    
    def test_create_zip_creates_parent_dirs(self, source_dir, tmp_path):
        from jarvis.classes.zip_handler import create_zip
        output = tmp_path / "nested" / "dirs" / "output.zip"
        success, msg = create_zip(source_dir, output)
        assert success == True
        assert output.exists()


class TestDangerousPatterns:
    """Test dangerous pattern constants."""
    
    def test_dangerous_extensions_defined(self):
        from jarvis.classes.zip_handler import DANGEROUS_EXTENSIONS
        assert '.exe' in DANGEROUS_EXTENSIONS
        assert '.dll' in DANGEROUS_EXTENSIONS
        assert '.bat' in DANGEROUS_EXTENSIONS
    
    def test_dangerous_patterns_defined(self):
        from jarvis.classes.zip_handler import DANGEROUS_PATTERNS
        assert b'MZ' in DANGEROUS_PATTERNS
        assert b'#!/' in DANGEROUS_PATTERNS
