#!/usr/bin/env python3
"""
Test suite for auto_backup.py
TDD approach: Tests written before implementation
"""

import json
import os
import shutil
import sys
import tarfile
import tempfile
import unittest
from datetime import datetime, timedelta

# Add scripts directory to path
sys.path.insert(0, '/Volumes/Model/Workspace/SharedBrain/10-support/01-scripts')


class TestBackupConfiguration(unittest.TestCase):
    """Test backup configuration and paths"""

    def test_backup_dir_configuration(self):
        """Test that backup directory is correctly configured"""
        from auto_backup import BACKUP_DIR, BACKUP_RETENTION_DAYS
        self.assertEqual(BACKUP_DIR, os.path.expanduser('~/SharedBrain-Backup'))
        self.assertEqual(BACKUP_RETENTION_DAYS, 7)

    def test_source_paths_configuration(self):
        """Test that source paths are correctly configured"""
        from auto_backup import SHARED_BRAIN_ROOT, SOURCE_PATHS
        self.assertTrue(os.path.exists(SHARED_BRAIN_ROOT))
        self.assertIn('event_log_db', SOURCE_PATHS)
        self.assertIn('sqlite_dir', SOURCE_PATHS)
        self.assertIn('context_dir', SOURCE_PATHS)


class TestBackupFileNaming(unittest.TestCase):
    """Test backup file naming conventions"""

    def test_backup_filename_format(self):
        """Test that backup filename follows timestamp format"""
        from auto_backup import generate_backup_filename
        filename = generate_backup_filename()
        # Should match pattern: sharedbrain_backup_YYYYMMDD_HHMMSS.tar.gz
        self.assertRegex(filename, r'^sharedbrain_backup_\d{8}_\d{6}\.tar\.gz$')

    def test_backup_filename_uniqueness(self):
        """Test that consecutive filenames are unique"""
        import time

        from auto_backup import generate_backup_filename
        filename1 = generate_backup_filename()
        time.sleep(1.1)  # Wait more than 1 second
        filename2 = generate_backup_filename()
        self.assertNotEqual(filename1, filename2)


class TestBackupCreation(unittest.TestCase):
    """Test backup creation functionality"""

    def setUp(self):
        """Set up test environment"""
        self.test_dir = tempfile.mkdtemp()
        self.backup_dir = os.path.join(self.test_dir, 'backups')
        self.source_dir = os.path.join(self.test_dir, 'source')
        os.makedirs(self.backup_dir)
        os.makedirs(self.source_dir)

        # Create test files
        os.makedirs(os.path.join(self.source_dir, 'subdir'))
        with open(os.path.join(self.source_dir, 'test.db'), 'w') as f:
            f.write('test database content')
        with open(os.path.join(self.source_dir, 'subdir', 'test2.db'), 'w') as f:
            f.write('test database content 2')

    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.test_dir)

    def test_create_backup_creates_tarball(self):
        """Test that create_backup creates a valid tar.gz file"""
        from auto_backup import create_backup
        backup_path = create_backup(
            source_paths=[self.source_dir],
            backup_dir=self.backup_dir,
            dry_run=False
        )
        self.assertTrue(os.path.exists(backup_path))
        self.assertTrue(tarfile.is_tarfile(backup_path))

    def test_create_backup_contains_expected_files(self):
        """Test that backup contains all expected files"""
        from auto_backup import create_backup
        backup_path = create_backup(
            source_paths=[self.source_dir],
            backup_dir=self.backup_dir,
            dry_run=False
        )

        with tarfile.open(backup_path, 'r:gz') as tar:
            names = tar.getnames()
            # Check that files are in the archive
            self.assertTrue(any('test.db' in name for name in names))
            self.assertTrue(any('test2.db' in name for name in names))

    def test_create_backup_dry_run(self):
        """Test that dry run doesn't create actual backup"""
        from auto_backup import create_backup
        backup_path = create_backup(
            source_paths=[self.source_dir],
            backup_dir=self.backup_dir,
            dry_run=True
        )
        self.assertIsNone(backup_path)
        # Verify no backup was created
        self.assertEqual(len(os.listdir(self.backup_dir)), 0)


class TestBackupCleanup(unittest.TestCase):
    """Test old backup cleanup functionality"""

    def setUp(self):
        """Set up test environment with old and new backups"""
        self.test_dir = tempfile.mkdtemp()
        self.backup_dir = os.path.join(self.test_dir, 'backups')
        os.makedirs(self.backup_dir)

        # Create old backups (more than 7 days)
        for i in range(3):
            old_date = datetime.now() - timedelta(days=10 + i)
            filename = f"sharedbrain_backup_{old_date.strftime('%Y%m%d_%H%M%S')}.tar.gz"
            filepath = os.path.join(self.backup_dir, filename)
            with open(filepath, 'w') as f:
                f.write('old backup')
            # Set old modification time
            old_timestamp = old_date.timestamp()
            os.utime(filepath, (old_timestamp, old_timestamp))

        # Create recent backups (less than 7 days)
        for i in range(3):
            recent_date = datetime.now() - timedelta(days=i)
            filename = f"sharedbrain_backup_{recent_date.strftime('%Y%m%d_%H%M%S')}.tar.gz"
            filepath = os.path.join(self.backup_dir, filename)
            with open(filepath, 'w') as f:
                f.write('recent backup')

    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.test_dir)

    def test_cleanup_removes_old_backups(self):
        """Test that cleanup removes backups older than retention period"""
        from auto_backup import cleanup_old_backups
        deleted = cleanup_old_backups(self.backup_dir, retention_days=7)
        self.assertEqual(deleted, 3)  # 3 old backups should be deleted

        # Verify old backups are gone
        remaining = os.listdir(self.backup_dir)
        self.assertEqual(len(remaining), 3)  # 3 recent backups remain

    def test_cleanup_keeps_recent_backups(self):
        """Test that cleanup preserves recent backups"""
        from auto_backup import cleanup_old_backups
        cleanup_old_backups(self.backup_dir, retention_days=7)

        remaining = os.listdir(self.backup_dir)
        for backup in remaining:
            # All remaining backups should be recent
            self.assertRegex(backup, r'^sharedbrain_backup_\d{8}_\d{6}\.tar\.gz$')


class TestBackupManifest(unittest.TestCase):
    """Test backup manifest generation"""

    def test_manifest_contains_required_fields(self):
        """Test that manifest contains all required fields"""
        from auto_backup import generate_manifest
        manifest = generate_manifest(
            backup_file='test.tar.gz',
            source_paths=['/path1', '/path2'],
            file_count=42,
            total_size=1024
        )

        required_fields = ['backup_file', 'created_at', 'version', 'source_paths',
                          'file_count', 'total_size_bytes', 'hostname', 'username']
        for field in required_fields:
            self.assertIn(field, manifest)

    def test_manifest_valid_json(self):
        """Test that manifest can be serialized to JSON"""
        from auto_backup import generate_manifest
        manifest = generate_manifest(
            backup_file='test.tar.gz',
            source_paths=['/path1'],
            file_count=1,
            total_size=100
        )
        # Should not raise exception
        json_str = json.dumps(manifest)
        self.assertIsNotNone(json_str)


class TestRestoreFunctionality(unittest.TestCase):
    """Test restore functionality"""

    def setUp(self):
        """Set up test environment"""
        self.test_dir = tempfile.mkdtemp()
        self.backup_dir = os.path.join(self.test_dir, 'backups')
        self.restore_dir = os.path.join(self.test_dir, 'restore')
        os.makedirs(self.backup_dir)
        os.makedirs(self.restore_dir)

        # Create a test backup
        self.source_dir = os.path.join(self.test_dir, 'source')
        os.makedirs(os.path.join(self.source_dir, 'subdir'))
        with open(os.path.join(self.source_dir, 'test.db'), 'w') as f:
            f.write('test content')

        self.backup_name = 'sharedbrain_backup_20260101_000000.tar.gz'
        self.backup_path = os.path.join(self.backup_dir, self.backup_name)
        with tarfile.open(self.backup_path, 'w:gz') as tar:
            tar.add(self.source_dir, arcname='source')

    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.test_dir)

    def test_list_backups(self):
        """Test listing available backups"""
        from restore_backup import list_available_backups
        backups = list_available_backups(self.backup_dir)
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0]['filename'], self.backup_name)

    def test_restore_backup(self):
        """Test restoring from backup"""
        from restore_backup import restore_backup
        success = restore_backup(
            backup_path=self.backup_path,
            target_dir=self.restore_dir,
            dry_run=False
        )
        self.assertTrue(success)
        # Verify restored content
        restored_file = os.path.join(self.restore_dir, 'source', 'test.db')
        self.assertTrue(os.path.exists(restored_file))


class TestLogging(unittest.TestCase):
    """Test logging functionality"""

    def test_logger_configuration(self):
        """Test that logger is properly configured"""
        from auto_backup import setup_logging
        logger = setup_logging()
        self.assertIsNotNone(logger)


if __name__ == '__main__':
    unittest.main(verbosity=2)
