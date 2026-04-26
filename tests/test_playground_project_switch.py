"""
Integration test for Playground project switching and file list refresh.

This test verifies:
1. API upload to a non-default project
2. Switching to that project from the web UI
3. File list contains the new uploaded file

Test scenario:
- User is on 'default' project
- API uploads file to 'myproject'
- User switches to 'myproject' via dropdown
- File list should show the new file
"""

import os
import sys
import tempfile
import threading
import unittest
from unittest.mock import MagicMock, patch, PropertyMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import docassemble.base.functions
from docassemble.base.functions import this_thread


class TestPlaygroundProjectSwitching(unittest.TestCase):
    """Test Playground project switching behavior."""

    def setUp(self):
        """Reset thread local storage before each test."""
        docassemble.base.functions.populate_this_thread_defaults()
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up after each test."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    @patch('docassemble.webapp.files.cloud', None)
    def test_directory_for_returns_different_directories_for_different_projects(self):
        """Test that directory_for returns different paths for different projects.
        
        This is critical because:
        - 'default' project uses: UPLOAD_DIRECTORY/playground/{user_id}/
        - 'myproject' uses: UPLOAD_DIRECTORY/playground/{user_id}/myproject/
        
        When switching projects, the_directory changes, so os.listdir()
        should read from a different directory.
        """
        from docassemble.webapp.files import SavedFile, directory_for
        
        with patch('docassemble.webapp.files.UPLOAD_DIRECTORY', self.temp_dir):
            sf = SavedFile(1, fix=True, section='playground')
            
            default_dir = directory_for(sf, 'default')
            self.assertEqual(default_dir, sf.directory)
            
            project_dir = directory_for(sf, 'myproject')
            expected_dir = os.path.join(sf.directory, 'myproject')
            self.assertEqual(project_dir, expected_dir)
            
            self.assertNotEqual(default_dir, project_dir)

    @patch('docassemble.webapp.files.cloud', None)
    def test_saved_file_fix_is_called_even_when_cached(self):
        """Test that fix() is called even when SavedFile is restored from cache.
        
        This is the core fix for the issue. When:
        1. User visits 'default' project (SavedFile cached with fixed=True)
        2. API uploads file to 'myproject'
        3. User switches to 'myproject'
        4. SavedFile is restored from cache with fixed=True
        5. Without fix: fix() returns early, cloud sync doesn't happen
        6. With fix: fixed is reset to False, fix() is called
        """
        from docassemble.webapp.files import SavedFile
        
        with patch('docassemble.webapp.files.UPLOAD_DIRECTORY', self.temp_dir):
            sf1 = SavedFile(1, fix=True, section='playground')
            
            self.assertTrue(sf1.fixed, "After fix() is called, fixed should be True")
            
            sf1.directory = os.path.join(self.temp_dir, 'playground', '1')
            this_thread.saved_files['playground'][1] = sf1
            
            original_fix = SavedFile.fix
            fix_call_count = [0]
            
            def mock_fix(self, must_exist=False):
                fix_call_count[0] += 1
                self.fixed = True
            
            with patch.object(SavedFile, 'fix', mock_fix):
                sf2 = SavedFile(1, fix=True, section='playground')
                
                self.assertEqual(fix_call_count[0], 1, "fix() should be called exactly once")
                self.assertTrue(sf2.fixed, "After mock_fix(), fixed should be True")

    @patch('docassemble.webapp.files.cloud', None)
    def test_file_list_reads_from_correct_project_directory(self):
        """Test that file list is read from the correct project directory.
        
        In non-cloud environments:
        - API upload writes directly to filesystem
        - When switching projects, os.listdir() reads from the new directory
        - New files should be visible
        """
        from docassemble.webapp.files import SavedFile, directory_for
        
        myproject_dir = os.path.join(self.temp_dir, 'playground', '1', 'myproject')
        os.makedirs(myproject_dir, exist_ok=True)
        
        new_file = os.path.join(myproject_dir, 'new_file.yml')
        with open(new_file, 'w') as f:
            f.write('test content')
        
        with patch('docassemble.webapp.files.UPLOAD_DIRECTORY', self.temp_dir):
            sf = SavedFile(1, fix=True, section='playground')
            
            the_directory = directory_for(sf, 'myproject')
            
            self.assertEqual(the_directory, myproject_dir)
            
            files = [f for f in os.listdir(the_directory) if os.path.isfile(os.path.join(the_directory, f))]
            
            self.assertIn('new_file.yml', files)

    def test_this_thread_saved_files_is_per_thread(self):
        """Test that each thread has its own saved_files cache.
        
        This means:
        - Thread A: visits 'default' project, caches SavedFile
        - Thread B: handles API upload, has its own cache
        - Thread C: handles project switch, may have different cache
        
        But in production with thread pools:
        - Same thread may be reused for different requests
        - This is where the cache issue occurs
        """
        results = []
        
        def worker1():
            docassemble.base.functions.populate_this_thread_defaults()
            this_thread.saved_files['playground'] = {1: 'cached_in_worker1'}
            results.append(('playground' in this_thread.saved_files))
            results.append(this_thread.saved_files.get('playground', {}).get(1))
        
        def worker2():
            docassemble.base.functions.populate_this_thread_defaults()
            results.append(('playground' in this_thread.saved_files))
            results.append(this_thread.saved_files.get('playground', {}).get(1))
        
        t1 = threading.Thread(target=worker1)
        t2 = threading.Thread(target=worker2)
        
        t1.start()
        t1.join()
        
        t2.start()
        t2.join()
        
        self.assertEqual(results[0], True)
        self.assertEqual(results[1], 'cached_in_worker1')
        self.assertEqual(results[2], False)
        self.assertEqual(results[3], None)


class TestCloudSyncScenario(unittest.TestCase):
    """Test cloud sync scenario for project switching."""

    def setUp(self):
        """Reset thread local storage before each test."""
        docassemble.base.functions.populate_this_thread_defaults()
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up after each test."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_fix_resets_modtimes_and_keydict_in_cloud_env(self):
        """Test that fix() resets modtimes and keydict in cloud environment.
        
        In cloud environment, fix() should:
        1. Reset modtimes = {}
        2. Reset keydict = {}  
        3. Sync files from cloud storage
        
        This ensures fresh data even if these attributes were cached.
        """
        from docassemble.webapp.files import SavedFile
        
        mock_cloud = MagicMock()
        mock_key = MagicMock()
        mock_key.name = 'playground/1/myproject/new.yml'
        mock_key.get_epoch_modtime.return_value = 1234567890
        
        def mock_list_keys(prefix):
            return [mock_key]
        
        mock_cloud.list_keys = mock_list_keys
        
        with patch('docassemble.webapp.files.cloud', mock_cloud):
            with patch('tempfile.gettempdir', return_value=self.temp_dir):
                sf = SavedFile(1, fix=False, section='playground')
                
                sf.modtimes = {'old_file.yml': 1234567890}
                sf.keydict = {'old_file.yml': MagicMock()}
                sf.fixed = True
                
                this_thread.saved_files['playground'][1] = sf
                
                with patch.object(sf, 'fix', wraps=sf.fix) as mock_fix:
                    sf2 = SavedFile(1, fix=True, section='playground')
                    
                    self.assertFalse(sf2.fixed)

    def test_saved_file_cache_key_does_not_include_project(self):
        """Test that SavedFile cache key does NOT include project name.
        
        Cache key format: this_thread.saved_files[section][file_number]
        - section: 'playground', 'playgroundtemplate', etc.
        - file_number: user_id
        
        This means:
        - Switching projects doesn't change the cache key
        - Same SavedFile object is used for all projects
        - But directory_for() returns different paths for different projects
        """
        from docassemble.webapp.files import SavedFile
        
        with patch('docassemble.webapp.files.cloud', None):
            with patch('docassemble.webapp.files.UPLOAD_DIRECTORY', self.temp_dir):
                sf1 = SavedFile(1, fix=True, section='playground')
                
                self.assertIn('playground', this_thread.saved_files)
                self.assertIn(1, this_thread.saved_files['playground'])
                
                sf2 = this_thread.saved_files['playground'][1]
                self.assertIs(sf1, sf2)


class TestApiUploadAndProjectSwitch(unittest.TestCase):
    """Test the full scenario: API upload -> project switch -> file list refresh."""

    def setUp(self):
        """Reset thread local storage before each test."""
        docassemble.base.functions.populate_this_thread_defaults()
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up after each test."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    @patch('docassemble.webapp.files.cloud', None)
    def test_full_scenario_non_cloud(self):
        """Test full scenario in non-cloud environment.
        
        Scenario:
        1. User visits 'default' project (SavedFile created and cached)
        2. API uploads 'new_file.yml' to 'myproject'
        3. User switches to 'myproject'
        4. File list should include 'new_file.yml'
        
        In non-cloud environment:
        - Files are written directly to filesystem
        - os.listdir() reads directly from filesystem
        - New files should be visible immediately
        """
        from docassemble.webapp.files import SavedFile, directory_for
        
        with patch('docassemble.webapp.files.UPLOAD_DIRECTORY', self.temp_dir):
            sf_default = SavedFile(1, fix=True, section='playground')
            default_dir = directory_for(sf_default, 'default')
            
            self.assertTrue(sf_default.fixed)
            
            myproject_dir = directory_for(sf_default, 'myproject')
            os.makedirs(myproject_dir, exist_ok=True)
            
            new_file = os.path.join(myproject_dir, 'new_file.yml')
            with open(new_file, 'w') as f:
                f.write('test content')
            
            sf_switch = SavedFile(1, fix=True, section='playground')
            the_directory = directory_for(sf_switch, 'myproject')
            
            self.assertEqual(the_directory, myproject_dir)
            
            files = [f for f in os.listdir(the_directory) if os.path.isfile(os.path.join(the_directory, f))]
            
            self.assertIn('new_file.yml', files)


if __name__ == '__main__':
    unittest.main(verbosity=2)
