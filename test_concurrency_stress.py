#!/usr/bin/env python3
"""
Concurrency stress test for database lock timeout fixes.
Tests WAL mode with 100+ concurrent writes to verify no lock timeouts occur.
"""

import os
import sqlite3
import threading
import time
from datetime import datetime

def test_concurrent_writes_without_wal():
    """Test concurrent writes WITHOUT WAL mode (baseline)."""
    db_path = "test_no_wal.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    
    # Create database without WAL mode
    conn = sqlite3.connect(db_path, timeout=5.0)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS test_table (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            thread_id INTEGER,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()
    
    errors = []
    successful_writes = [0]
    lock = threading.Lock()
    
    def writer(thread_id):
        try:
            conn = sqlite3.connect(db_path, timeout=5.0)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO test_table (thread_id, timestamp) VALUES (?, ?)",
                (thread_id, datetime.now().isoformat())
            )
            conn.commit()
            conn.close()
            
            with lock:
                successful_writes[0] += 1
        except sqlite3.OperationalError as e:
            with lock:
                errors.append(f"Thread {thread_id}: {str(e)}")
    
    # Spawn 100 concurrent writers
    threads = []
    for i in range(100):
        t = threading.Thread(target=writer, args=(i,))
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
    
    os.remove(db_path)
    
    return {
        "mode": "WITHOUT WAL",
        "successful": successful_writes[0],
        "failed": len(errors),
        "error_rate": (len(errors) / 100) * 100
    }


def test_concurrent_writes_with_wal():
    """Test concurrent writes WITH WAL mode (optimized)."""
    db_path = "test_with_wal.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    
    # Create database with WAL mode enabled
    conn = sqlite3.connect(db_path, timeout=30.0, isolation_level=None)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA cache_size=-64000")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS test_table (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            thread_id INTEGER,
            timestamp TEXT
        )
    """)
    conn.close()
    
    errors = []
    successful_writes = [0]
    lock = threading.Lock()
    
    def writer(thread_id):
        try:
            conn = sqlite3.connect(
                db_path,
                timeout=30.0,
                check_same_thread=False,
                isolation_level=None
            )
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO test_table (thread_id, timestamp) VALUES (?, ?)",
                (thread_id, datetime.now().isoformat())
            )
            conn.close()
            
            with lock:
                successful_writes[0] += 1
        except sqlite3.OperationalError as e:
            with lock:
                errors.append(f"Thread {thread_id}: {str(e)}")
    
    # Spawn 100 concurrent writers
    threads = []
    for i in range(100):
        t = threading.Thread(target=writer, args=(i,))
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
    
    # Cleanup
    for ext in ['', '-shm', '-wal']:
        path = db_path + ext
        if os.path.exists(path):
            os.remove(path)
    
    return {
        "mode": "WITH WAL",
        "successful": successful_writes[0],
        "failed": len(errors),
        "error_rate": (len(errors) / 100) * 100
    }


if __name__ == "__main__":
    print("=" * 60)
    print("DATABASE CONCURRENCY STRESS TEST")
    print("=" * 60)
    print("\n🔬 Testing 100 concurrent write operations...\n")
    
    # Test without WAL
    print("Test 1: WITHOUT WAL mode (baseline)")
    result_no_wal = test_concurrent_writes_without_wal()
    print(f"  Successful writes: {result_no_wal['successful']}/100")
    print(f"  Failed writes:     {result_no_wal['failed']}/100")
    print(f"  Error rate:        {result_no_wal['error_rate']:.1f}%")
    
    if result_no_wal['failed'] > 0:
        print("  ❌ Database lock timeouts detected")
    else:
        print("  ✅ No lock timeouts")
    
    print()
    
    # Test with WAL
    print("Test 2: WITH WAL mode (optimized)")
    result_wal = test_concurrent_writes_with_wal()
    print(f"  Successful writes: {result_wal['successful']}/100")
    print(f"  Failed writes:     {result_wal['failed']}/100")
    print(f"  Error rate:        {result_wal['error_rate']:.1f}%")
    
    if result_wal['failed'] > 0:
        print("  ❌ Database lock timeouts detected")
    else:
        print("  ✅ No lock timeouts")
    
    print()
    print("=" * 60)
    print("RESULTS SUMMARY")
    print("=" * 60)
    
    improvement = result_no_wal['failed'] - result_wal['failed']
    if improvement > 0:
        print(f"✅ WAL mode eliminated {improvement} lock timeouts")
        print(f"✅ Error rate reduced: {result_no_wal['error_rate']:.1f}% → {result_wal['error_rate']:.1f}%")
    elif result_wal['failed'] == 0 and result_no_wal['failed'] == 0:
        print("✅ Both modes handled 100 concurrent writes successfully")
    else:
        print("⚠️  WAL mode did not improve concurrency")
    
    print("=" * 60)
