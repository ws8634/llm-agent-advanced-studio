import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from task_planner.validator import (
    InputValidator,
    DependencyValidator,
    InputValidationError,
    EXIT_CODE_EMPTY,
    EXIT_CODE_INVALID_UTF8,
    EXIT_CODE_TOO_LONG,
    EXIT_CODE_DEPENDENCY_ERROR
)


class TestInputValidator:
    def test_empty_string(self):
        with pytest.raises(InputValidationError) as exc_info:
            InputValidator.validate(b"  \n  \t  ")
        assert exc_info.value.exit_code == EXIT_CODE_EMPTY
        assert "空" in exc_info.value.message

    def test_empty_bytes(self):
        with pytest.raises(InputValidationError) as exc_info:
            InputValidator.validate(b"")
        assert exc_info.value.exit_code == EXIT_CODE_EMPTY

    def test_invalid_utf8(self):
        invalid_utf8 = b'\x80\x81\x82'
        with pytest.raises(InputValidationError) as exc_info:
            InputValidator.validate(invalid_utf8)
        assert exc_info.value.exit_code == EXIT_CODE_INVALID_UTF8
        assert "UTF-8" in exc_info.value.message

    def test_too_long_input(self):
        long_input = b"a" * (InputValidator.MAX_BYTES + 1)
        with pytest.raises(InputValidationError) as exc_info:
            InputValidator.validate(long_input)
        assert exc_info.value.exit_code == EXIT_CODE_TOO_LONG
        assert "字节" in exc_info.value.message

    def test_max_length_valid(self):
        valid_input = b"a" * InputValidator.MAX_BYTES
        result = InputValidator.validate(valid_input)
        assert len(result) == InputValidator.MAX_BYTES

    def test_valid_input(self):
        valid_input = "Hello, 世界".encode('utf-8')
        result = InputValidator.validate(valid_input)
        assert result == "Hello, 世界"

    def test_whitespace_trimmed(self):
        input_with_ws = b"  \n\t  test input  \r\n  "
        result = InputValidator.validate(input_with_ws)
        assert result == "test input"


class TestDependencyValidator:
    def test_valid_dependencies(self):
        steps = [
            {'id': 1, 'dependencies': [], 'description': 'Step 1'},
            {'id': 2, 'dependencies': [1], 'description': 'Step 2'},
            {'id': 3, 'dependencies': [1, 2], 'description': 'Step 3'},
        ]
        is_valid, error_msg = DependencyValidator.validate(steps)
        assert is_valid is True
        assert error_msg is None

    def test_cyclic_dependency_direct(self):
        steps = [
            {'id': 1, 'dependencies': [2], 'description': 'Step 1'},
            {'id': 2, 'dependencies': [1], 'description': 'Step 2'},
        ]
        is_valid, error_msg = DependencyValidator.validate(steps)
        assert is_valid is False
        assert "循环" in error_msg or "cycle" in error_msg.lower()

    def test_cyclic_dependency_indirect(self):
        steps = [
            {'id': 1, 'dependencies': [3], 'description': 'Step 1'},
            {'id': 2, 'dependencies': [1], 'description': 'Step 2'},
            {'id': 3, 'dependencies': [2], 'description': 'Step 3'},
        ]
        is_valid, error_msg = DependencyValidator.validate(steps)
        assert is_valid is False
        assert "循环" in error_msg or "cycle" in error_msg.lower()

    def test_missing_dependency(self):
        steps = [
            {'id': 1, 'dependencies': [], 'description': 'Step 1'},
            {'id': 2, 'dependencies': [1, 99], 'description': 'Step 2'},
        ]
        is_valid, error_msg = DependencyValidator.validate(steps)
        assert is_valid is False
        assert "不存在" in error_msg or "missing" in error_msg.lower()

    def test_no_dependencies(self):
        steps = [
            {'id': 1, 'dependencies': [], 'description': 'Step 1'},
            {'id': 2, 'dependencies': [], 'description': 'Step 2'},
        ]
        is_valid, error_msg = DependencyValidator.validate(steps)
        assert is_valid is True

    def test_single_step(self):
        steps = [
            {'id': 1, 'dependencies': [], 'description': 'Step 1'},
        ]
        is_valid, error_msg = DependencyValidator.validate(steps)
        assert is_valid is True

    def test_multiple_paths(self):
        steps = [
            {'id': 1, 'dependencies': [], 'description': 'Step 1'},
            {'id': 2, 'dependencies': [1], 'description': 'Step 2'},
            {'id': 3, 'dependencies': [1], 'description': 'Step 3'},
            {'id': 4, 'dependencies': [2, 3], 'description': 'Step 4'},
        ]
        is_valid, error_msg = DependencyValidator.validate(steps)
        assert is_valid is True

    def test_self_reference(self):
        steps = [
            {'id': 1, 'dependencies': [1], 'description': 'Step 1'},
        ]
        is_valid, error_msg = DependencyValidator.validate(steps)
        assert is_valid is False
        assert "循环" in error_msg or "cycle" in error_msg.lower()
