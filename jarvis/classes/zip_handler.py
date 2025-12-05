"""
Zip Handler for Aetherius v2.0 - Encrypted archive import/export.
Supports password-protected zips and Fernet encryption for secure builds.
"""

import os
import zipfile
from pathlib import Path
from typing import Optional, Tuple, List
from ..encryption_lib import encrypt, decrypt, EncryptionManager, generate_key

DANGEROUS_EXTENSIONS = {'.exe', '.dll', '.bat', '.cmd', '.ps1', '.vbs', '.js', '.scr'}
DANGEROUS_PATTERNS = [b'MZ', b'#!/', b'<script']


def scan_for_threats(file_path: Path) -> Tuple[bool, str]:
    """Basic malware signature check. Returns (is_safe, reason)."""
    if file_path.suffix.lower() in DANGEROUS_EXTENSIONS:
        return False, f"Dangerous extension: {file_path.suffix}"
    try:
        with open(file_path, 'rb') as f:
            header = f.read(64)
            for pattern in DANGEROUS_PATTERNS:
                if pattern in header:
                    return False, f"Suspicious signature detected"
    except Exception:
        pass
    return True, "OK"


def extract_zip(
    zip_path,
    dest_dir,
    password: Optional[str] = None,
    encrypted: bool = False,
    confirm_overwrite: bool = True
) -> Tuple[bool, List[str], List[str]]:
    """
    Extract zip archive with optional decryption.
    
    Args:
        zip_path: Path to zip file
        dest_dir: Destination directory
        password: Optional zip password
        encrypted: If True, decrypt with Fernet before extraction
        confirm_overwrite: Check for existing files
    
    Returns:
        (success, extracted_files, warnings)
    """
    zip_path = Path(zip_path)
    dest_dir = Path(dest_dir)
    extracted = []
    warnings = []
    
    if not zip_path.exists():
        return False, [], [f"File not found: {zip_path}"]
    
    dest_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        if encrypted:
            enc_data = zip_path.read_bytes()
            dec_data = decrypt(enc_data)
            temp_zip = dest_dir / ".temp_extract.zip"
            temp_zip.write_bytes(dec_data)
            zip_path = temp_zip
        
        pwd = password.encode() if password else None
        
        with zipfile.ZipFile(zip_path, 'r') as zf:
            for member in zf.namelist():
                target = dest_dir / member
                if confirm_overwrite and target.exists():
                    warnings.append(f"Overwriting: {member}")
                
                zf.extract(member, dest_dir, pwd=pwd)
                extracted.append(member)
                
                if target.is_file():
                    is_safe, reason = scan_for_threats(target)
                    if not is_safe:
                        warnings.append(f"Threat in {member}: {reason}")
        
        if encrypted and (dest_dir / ".temp_extract.zip").exists():
            (dest_dir / ".temp_extract.zip").unlink()
        
        return True, extracted, warnings
    
    except Exception as e:
        return False, extracted, [str(e)]


def create_zip(
    source_dir,
    output_path,
    password: Optional[str] = None,
    encrypted: bool = False,
    exclude_patterns: Optional[List[str]] = None
) -> Tuple[bool, str]:
    """
    Create zip archive with optional Fernet encryption.
    
    Args:
        source_dir: Directory to archive
        output_path: Output zip file path
        password: Optional zip password (note: standard zip encryption is weak)
        encrypted: If True, encrypt output with Fernet
        exclude_patterns: Patterns to exclude (e.g., ['*.pyc', '__pycache__'])
    
    Returns:
        (success, message)
    """
    source_dir = Path(source_dir)
    output_path = Path(output_path)
    exclude = exclude_patterns or []
    
    if not source_dir.exists():
        return False, f"Source not found: {source_dir}"
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    def should_exclude(path: Path) -> bool:
        name = path.name
        for pattern in exclude:
            if pattern.startswith('*'):
                if name.endswith(pattern[1:]):
                    return True
            elif pattern in str(path):
                return True
        return False
    
    try:
        temp_path = output_path.with_suffix('.tmp.zip') if encrypted else output_path
        
        with zipfile.ZipFile(temp_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for root, dirs, files in os.walk(source_dir):
                dirs[:] = [d for d in dirs if not should_exclude(Path(root) / d)]
                for file in files:
                    file_path = Path(root) / file
                    if should_exclude(file_path):
                        continue
                    arcname = file_path.relative_to(source_dir)
                    zf.write(file_path, arcname)
        
        if encrypted:
            plain_data = temp_path.read_bytes()
            enc_data = encrypt(plain_data)
            output_path.write_bytes(enc_data)
            temp_path.unlink()
        
        return True, f"Created: {output_path}"
    
    except Exception as e:
        return False, str(e)
