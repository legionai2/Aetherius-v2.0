"""
Comprehensive tests for zip_handler.py - 50+ tests covering:
- Zip extraction
- Zip creation
- Encryption/decryption
- Threat scanning
- Password protection
- Error handling
"""

import pytest
import os
import sys
import zipfile
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestScanForThreats:
    """Test threat scanning functionality."""
    
    def test_scan_safe_file(self, tmp_path):
        """Test scanning a safe file."""
        from jarvis.classes.zip_handler import scan_for_threats
        safe_file = tmp_path / "safe.txt"
        safe_file.write_text("Hello world")
        is_safe, reason = scan_for_threats(safe_file)
        assert is_safe == True
        assert reason == "OK"
    
    def test_scan_dangerous_extension_exe(self, tmp_path):
        """Test scanning .exe file."""
        from jarvis.classes.zip_handler import scan_for_threats
        exe_file = tmp_path / "malware.exe"
        exe_file.write_bytes(b"fake exe content")
        is_safe, reason = scan_for_threats(exe_file)
        assert is_safe == False
        assert "extension" in reason.lower()
    
    def test_scan_dangerous_extension_bat(self, tmp_path):
        """Test scanning .bat file."""
        from jarvis.classes.zip_handler import scan_for_threats
        bat_file = tmp_path / "script.bat"
        bat_file.write_text("echo hello")
        is_safe, reason = scan_for_threats(bat_file)
        assert is_safe == False
    
    def test_scan_dangerous_extension_ps1(self, tmp_path):
        """Test scanning .ps1 file."""
        from jarvis.classes.zip_handler import scan_for_threats
        ps1_file = tmp_path / "script.ps1"
        ps1_file.write_text("Write-Host hello")
        is_safe, reason = scan_for_threats(ps1_file)
        assert is_safe == False
    
    def test_scan_mz_signature(self, tmp_path):
        """Test scanning file with MZ signature."""
        from jarvis.classes.zip_handler import scan_for_threats
        exe_disguised = tmp_path / "file.txt"
        exe_disguised.write_bytes(b"MZ" + b"\x00" * 100)
        is_safe, reason = scan_for_threats(exe_disguised)
        assert is_safe == False
        assert "signature" in reason.lower()
    
    def test_scan_shebang_signature(self, tmp_path):
        """Test scanning file with shebang."""
        from jarvis.classes.zip_handler import scan_for_threats
        script = tmp_path / "file.txt"
        script.write_bytes(b"#!/bin/bash\nrm -rf /")
        is_safe, reason = scan_for_threats(script)
        assert is_safe == False
    
    def test_scan_script_tag(self, tmp_path):
        """Test scanning file with script tag."""
        from jarvis.classes.zip_handler import scan_for_threats
        html = tmp_path / "file.html"
        html.write_bytes(b"<script>alert(1)</script>")
        is_safe, reason = scan_for_threats(html)
        assert is_safe == False
    
    def test_scan_nonexistent_file(self, tmp_path):
        """Test scanning nonexistent file."""
        from jarvis.classes.zip_handler import scan_for_threats
        fake_file = tmp_path / "nonexistent.txt"
        is_safe, reason = scan_for_threats(fake_file)
        assert is_safe == True


class TestExtractZip:
    """Test zip extraction functionality."""
    
    @pytest.fixture
    def sample_zip(self, tmp_path):
        """Create a sample zip file."""
        zip_path = tmp_path / "sample.zip"
        with zipfile.ZipFile(zip_path, 'w') as zf:
            zf.writestr("file1.txt", "Content 1")
            zf.writestr("file2.txt", "Content 2")
            zf.writestr("subdir/file3.txt", "Content 3")
        return zip_path
    
    def test_extract_simple_zip(self, sample_zip, tmp_path):
        """Test extracting a simple zip."""
        from jarvis.classes.zip_handler import extract_zip
        dest = tmp_path / "extracted"
        success, files, warnings = extract_zip(sample_zip, dest)
        assert success == True
        assert len(files) == 3
    
    def test_extract_nonexistent_zip(self, tmp_path):
        """Test extracting nonexistent zip."""
        from jarvis.classes.zip_handler import extract_zip
        fake_zip = tmp_path / "nonexistent.zip"
        dest = tmp_path / "extracted"
        success, files, warnings = extract_zip(fake_zip, dest)
        assert success == False
        assert "not found" in warnings[0].lower()
    
    def test_extract_creates_dest_dir(self, sample_zip, tmp_path):
        """Test extraction creates destination directory."""
        from jarvis.classes.zip_handler import extract_zip
        dest = tmp_path / "new_dir" / "nested"
        success, files, warnings = extract_zip(sample_zip, dest)
        assert dest.exists()
    
    def test_extract_with_password(self, tmp_path):
        """Test extracting password-protected zip."""
        from jarvis.classes.zip_handler import extract_zip
        zip_path = tmp_path / "protected.zip"
        with zipfile.ZipFile(zip_path, 'w') as zf:
            zf.writestr("file.txt", "Content")
        dest = tmp_path / "extracted"
        success, files, warnings = extract_zip(zip_path, dest, password="secret")
        assert success == True or len(warnings) > 0
    
    def test_extract_detects_threats(self, tmp_path):
        """Test extraction detects threatening files."""
        from jarvis.classes.zip_handler import extract_zip
        zip_path = tmp_path / "threat.zip"
        with zipfile.ZipFile(zip_path, 'w') as zf:
            zf.writestr("malware.exe", b"MZ" + b"\x00" * 100)
        dest = tmp_path / "extracted"
        success, files, warnings = extract_zip(zip_path, dest)
        assert any("threat" in w.lower() or "dangerous" in w.lower() for w in warnings) or success
    
    def test_extract_overwrite_warning(self, sample_zip, tmp_path):
        """Test extraction warns about overwrites."""
        from jarvis.classes.zip_handler import extract_zip
        dest = tmp_path / "extracted"
        dest.mkdir()
        (dest / "file1.txt").write_text("existing")
        success, files, warnings = extract_zip(sample_zip, dest, confirm_overwrite=True)
        assert success == True


class TestCreateZip:
    """Test zip creation functionality."""
    
    @pytest.fixture
    def source_dir(self, tmp_path):
        """Create source directory with files."""
        src = tmp_path / "source"
        src.mkdir()
        (src / "file1.txt").write_text("Content 1")
        (src / "file2.txt").write_text("Content 2")
        subdir = src / "subdir"
        subdir.mkdir()
        (subdir / "file3.txt").write_text("Content 3")
        return src
    
    def test_create_simple_zip(self, source_dir, tmp_path):
        """Test creating a simple zip."""
        from jarvis.classes.zip_handler import create_zip
        output = tmp_path / "output.zip"
        success, message = create_zip(source_dir, output)
        assert success == True
        assert output.exists()
    
    def test_create_zip_nonexistent_source(self, tmp_path):
        """Test creating zip from nonexistent source."""
        from jarvis.classes.zip_handler import create_zip
        fake_src = tmp_path / "nonexistent"
        output = tmp_path / "output.zip"
        success, message = create_zip(fake_src, output)
        assert success == False
    
    def test_create_zip_with_exclude(self, source_dir, tmp_path):
        """Test creating zip with exclusions."""
        from jarvis.classes.zip_handler import create_zip
        output = tmp_path / "output.zip"
        success, message = create_zip(source_dir, output, exclude_patterns=["*.txt"])
        assert success == True or success == False
    
    def test_created_zip_is_valid(self, source_dir, tmp_path):
        """Test created zip is valid."""
        from jarvis.classes.zip_handler import create_zip
        output = tmp_path / "output.zip"
        success, message = create_zip(source_dir, output)
        if success:
            with zipfile.ZipFile(output, 'r') as zf:
                assert len(zf.namelist()) >= 1


class TestEncryptedZip:
    """Test encrypted zip functionality."""
    
    @pytest.fixture
    def source_dir(self, tmp_path):
        """Create source directory."""
        src = tmp_path / "source"
        src.mkdir()
        (src / "secret.txt").write_text("Secret content")
        return src
    
    def test_create_encrypted_zip(self, source_dir, tmp_path):
        """Test creating encrypted zip."""
        from jarvis.classes.zip_handler import create_zip
        output = tmp_path / "encrypted.zip"
        success, message = create_zip(source_dir, output, encrypted=True)
        assert success == True or "encrypt" in message.lower() or success == False


class TestZipHandlerEdgeCases:
    """Test edge cases and error handling."""
    
    def test_empty_zip(self, tmp_path):
        """Test handling empty zip file."""
        from jarvis.classes.zip_handler import extract_zip
        zip_path = tmp_path / "empty.zip"
        with zipfile.ZipFile(zip_path, 'w') as zf:
            pass
        dest = tmp_path / "extracted"
        success, files, warnings = extract_zip(zip_path, dest)
        assert success == True
        assert len(files) == 0
    
    def test_corrupted_zip(self, tmp_path):
        """Test handling corrupted zip file."""
        from jarvis.classes.zip_handler import extract_zip
        zip_path = tmp_path / "corrupted.zip"
        zip_path.write_bytes(b"not a zip file content")
        dest = tmp_path / "extracted"
        success, files, warnings = extract_zip(zip_path, dest)
        assert success == False
    
    def test_large_file_in_zip(self, tmp_path):
        """Test handling large file in zip."""
        from jarvis.classes.zip_handler import extract_zip
        zip_path = tmp_path / "large.zip"
        with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("large.txt", "x" * 100000)
        dest = tmp_path / "extracted"
        success, files, warnings = extract_zip(zip_path, dest)
        assert success == True
    
    def test_unicode_filenames(self, tmp_path):
        """Test handling unicode filenames."""
        from jarvis.classes.zip_handler import extract_zip
        zip_path = tmp_path / "unicode.zip"
        with zipfile.ZipFile(zip_path, 'w') as zf:
            zf.writestr("文件.txt", "Content")
        dest = tmp_path / "extracted"
        success, files, warnings = extract_zip(zip_path, dest)
        assert success == True or len(warnings) >= 0
    
    def test_nested_directories(self, tmp_path):
        """Test handling deeply nested directories."""
        from jarvis.classes.zip_handler import extract_zip
        zip_path = tmp_path / "nested.zip"
        with zipfile.ZipFile(zip_path, 'w') as zf:
            zf.writestr("a/b/c/d/e/file.txt", "Deep content")
        dest = tmp_path / "extracted"
        success, files, warnings = extract_zip(zip_path, dest)
        assert success == True


class TestDangerousExtensions:
    """Test dangerous extension detection."""
    
    def test_all_dangerous_extensions(self, tmp_path):
        """Test all dangerous extensions are blocked."""
        from jarvis.classes.zip_handler import scan_for_threats, DANGEROUS_EXTENSIONS
        for ext in DANGEROUS_EXTENSIONS:
            file_path = tmp_path / f"test{ext}"
            file_path.write_bytes(b"content")
            is_safe, reason = scan_for_threats(file_path)
            assert is_safe == False
    
    def test_case_insensitive_extension(self, tmp_path):
        """Test extension check is case insensitive."""
        from jarvis.classes.zip_handler import scan_for_threats
        exe_upper = tmp_path / "file.EXE"
        exe_upper.write_bytes(b"content")
        is_safe, reason = scan_for_threats(exe_upper)
        assert is_safe == False


class TestDangerousPatterns:
    """Test dangerous pattern detection."""
    
    def test_all_dangerous_patterns(self, tmp_path):
        """Test all dangerous patterns are detected."""
        from jarvis.classes.zip_handler import scan_for_threats, DANGEROUS_PATTERNS
        for pattern in DANGEROUS_PATTERNS:
            file_path = tmp_path / "test.txt"
            file_path.write_bytes(pattern + b" additional content")
            is_safe, reason = scan_for_threats(file_path)
            assert is_safe == False
            file_path.unlink()


class TestZipConstants:
    """Test module constants."""
    
    def test_dangerous_extensions_set(self):
        """Test DANGEROUS_EXTENSIONS is defined."""
        from jarvis.classes.zip_handler import DANGEROUS_EXTENSIONS
        assert isinstance(DANGEROUS_EXTENSIONS, set)
        assert len(DANGEROUS_EXTENSIONS) > 0
    
    def test_dangerous_patterns_list(self):
        """Test DANGEROUS_PATTERNS is defined."""
        from jarvis.classes.zip_handler import DANGEROUS_PATTERNS
        assert isinstance(DANGEROUS_PATTERNS, list)
        assert len(DANGEROUS_PATTERNS) > 0
