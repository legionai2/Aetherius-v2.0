"""Tests for jarvis/classes/zip_handler.py - Zip extraction and creation."""

import os
import pytest
import tempfile
import zipfile
from pathlib import Path


class TestScanForThreats:
    """Tests for malware signature scanning."""
    
    def test_dangerous_extension_detected(self):
        from jarvis.classes.zip_handler import scan_for_threats
        with tempfile.TemporaryDirectory() as tmpdir:
            exe_file = Path(tmpdir) / "malware.exe"
            exe_file.write_bytes(b"test")
            is_safe, reason = scan_for_threats(exe_file)
            assert not is_safe
            assert "Dangerous extension" in reason
    
    def test_safe_file_passes(self):
        from jarvis.classes.zip_handler import scan_for_threats
        with tempfile.TemporaryDirectory() as tmpdir:
            txt_file = Path(tmpdir) / "safe.txt"
            txt_file.write_text("Hello world")
            is_safe, reason = scan_for_threats(txt_file)
            assert is_safe
            assert reason == "OK"


class TestExtractZip:
    """Tests for zip extraction."""
    
    def test_extract_basic_zip(self):
        from jarvis.classes.zip_handler import extract_zip
        with tempfile.TemporaryDirectory() as tmpdir:
            zip_path = Path(tmpdir) / "test.zip"
            dest_dir = Path(tmpdir) / "extracted"
            with zipfile.ZipFile(zip_path, 'w') as zf:
                zf.writestr("file.txt", "content")
            
            success, files, warnings = extract_zip(str(zip_path), str(dest_dir))
            assert success
            assert "file.txt" in files
            assert (dest_dir / "file.txt").read_text() == "content"
    
    def test_extract_nonexistent_fails(self):
        from jarvis.classes.zip_handler import extract_zip
        success, files, warnings = extract_zip("/nonexistent.zip", "/tmp/out")
        assert not success
        assert "not found" in warnings[0].lower()
    
    def test_extract_encrypted_zip(self):
        from jarvis.classes.zip_handler import extract_zip, create_zip
        from jarvis.encryption_lib import refresh_key
        refresh_key()
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "source"
            src_dir.mkdir()
            (src_dir / "data.txt").write_text("secret data")
            
            zip_path = Path(tmpdir) / "encrypted.zip.enc"
            create_zip(str(src_dir), str(zip_path), encrypted=True)
            
            dest_dir = Path(tmpdir) / "decrypted"
            success, files, warnings = extract_zip(str(zip_path), str(dest_dir), encrypted=True)
            assert success
            assert (dest_dir / "data.txt").read_text() == "secret data"


class TestCreateZip:
    """Tests for zip creation."""
    
    def test_create_basic_zip(self):
        from jarvis.classes.zip_handler import create_zip
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "source"
            src_dir.mkdir()
            (src_dir / "file.txt").write_text("hello")
            
            zip_path = Path(tmpdir) / "output.zip"
            success, msg = create_zip(str(src_dir), str(zip_path))
            assert success
            assert zip_path.exists()
    
    def test_create_with_exclusions(self):
        from jarvis.classes.zip_handler import create_zip
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "source"
            src_dir.mkdir()
            (src_dir / "keep.txt").write_text("keep")
            (src_dir / "skip.pyc").write_text("skip")
            
            zip_path = Path(tmpdir) / "output.zip"
            success, msg = create_zip(str(src_dir), str(zip_path), exclude_patterns=['*.pyc'])
            assert success
            
            with zipfile.ZipFile(zip_path, 'r') as zf:
                names = zf.namelist()
                assert "keep.txt" in names
                assert "skip.pyc" not in names
    
    def test_create_encrypted_zip(self):
        from jarvis.classes.zip_handler import create_zip
        from jarvis.encryption_lib import decrypt, refresh_key
        refresh_key()
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = Path(tmpdir) / "source"
            src_dir.mkdir()
            (src_dir / "secret.txt").write_text("classified")
            
            zip_path = Path(tmpdir) / "encrypted.zip.enc"
            success, msg = create_zip(str(src_dir), str(zip_path), encrypted=True)
            assert success
            
            enc_data = zip_path.read_bytes()
            dec_data = decrypt(enc_data)
            assert dec_data[:2] == b'PK'
    
    def test_create_nonexistent_source_fails(self):
        from jarvis.classes.zip_handler import create_zip
        success, msg = create_zip("/nonexistent/dir", "/tmp/out.zip")
        assert not success
        assert "not found" in msg.lower()
