import pytest
import sys
import os


class TestInfrastructureValidation:
    """Validation tests to ensure the testing infrastructure is properly configured."""
    
    def test_pytest_is_installed(self):
        """Test that pytest is available."""
        assert 'pytest' in sys.modules or pytest.__version__
    
    def test_project_structure_exists(self):
        """Test that the basic project structure exists."""
        assert os.path.exists('/workspace/app')
        assert os.path.exists('/workspace/tests')
        assert os.path.exists('/workspace/tests/unit')
        assert os.path.exists('/workspace/tests/integration')
        assert os.path.exists('/workspace/tests/conftest.py')
    
    def test_pyproject_toml_exists(self):
        """Test that pyproject.toml exists."""
        assert os.path.exists('/workspace/pyproject.toml')
    
    def test_test_dependencies_file_exists(self):
        """Test that test dependencies file exists."""
        assert os.path.exists('/workspace/requirements/test.txt')
    
    @pytest.mark.unit
    def test_unit_marker_works(self):
        """Test that the unit test marker is recognized."""
        assert True
    
    @pytest.mark.integration
    def test_integration_marker_works(self):
        """Test that the integration test marker is recognized."""
        assert True
    
    @pytest.mark.slow
    def test_slow_marker_works(self):
        """Test that the slow test marker is recognized."""
        assert True
    
    def test_temp_dir_fixture_basic(self):
        """Test basic temp directory creation."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            assert os.path.exists(tmpdir)
            test_file = os.path.join(tmpdir, 'test.txt')
            with open(test_file, 'w') as f:
                f.write('test')
            assert os.path.exists(test_file)
    
    def test_mock_available(self):
        """Test that mocking capabilities are available."""
        from unittest.mock import Mock
        mock_func = Mock(return_value=42)
        assert mock_func() == 42
        mock_func.assert_called_once()
    
    def test_coverage_is_configured(self):
        """Test that coverage is properly configured."""
        try:
            import coverage
            assert coverage.__version__
        except ImportError:
            pytest.fail("Coverage is not installed")
    
    def test_gitignore_updated(self):
        """Test that .gitignore has been updated with test entries."""
        with open('/workspace/.gitignore', 'r') as f:
            content = f.read()
        assert '.pytest_cache/' in content
        assert '.coverage' in content
        assert 'htmlcov/' in content
        assert '.claude/*' in content


@pytest.mark.unit
class TestPytestConfiguration:
    """Test pytest configuration from pyproject.toml."""
    
    def test_configuration_loads(self):
        """Verify that pytest can load and parse our configuration."""
        # This test passing means pytest successfully loaded pyproject.toml
        assert True
    
    def test_can_run_with_coverage(self):
        """Test that we can import and use coverage."""
        import coverage
        cov = coverage.Coverage()
        assert cov is not None


class TestPoetryScripts:
    """Test that Poetry scripts are configured."""
    
    def test_poetry_scripts_configured(self):
        """Test that test scripts are in pyproject.toml."""
        with open('/workspace/pyproject.toml', 'r') as f:
            content = f.read()
        assert '[tool.poetry.scripts]' in content
        assert 'test = "pytest:main"' in content
        assert 'tests = "pytest:main"' in content