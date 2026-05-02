import pytest
import sys
import os
import tempfile
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from task_planner.logger import ExecutionLogger


class TestExecutionLogger:
    def test_init_creates_db(self):
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
            db_path = tmp.name

        try:
            logger = ExecutionLogger(db_path)
            assert os.path.exists(db_path)
        finally:
            if os.path.exists(db_path):
                os.unlink(db_path)

    def test_compute_fingerprint_consistent(self):
        text1 = "测试任务描述"
        text2 = "测试任务描述"
        text3 = "不同的任务描述"

        fp1 = ExecutionLogger.compute_fingerprint(text1)
        fp2 = ExecutionLogger.compute_fingerprint(text2)
        fp3 = ExecutionLogger.compute_fingerprint(text3)

        assert fp1 == fp2
        assert fp1 != fp3
        assert len(fp1) == 64

    def test_log_execution_success(self):
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
            db_path = tmp.name

        try:
            logger = ExecutionLogger(db_path)
            fingerprint = "test_fingerprint_123"
            result = [{'id': 1, 'description': 'Test'}]

            logger.log_execution(
                input_fingerprint=fingerprint,
                duration_ms=100,
                exit_code=0,
                result=result
            )

            logs = logger.get_logs(fingerprint)
            assert len(logs) == 1
            assert logs[0]['input_fingerprint'] == fingerprint
            assert logs[0]['duration_ms'] == 100
            assert logs[0]['exit_code'] == 0
            assert logs[0]['result'] == result

        finally:
            if os.path.exists(db_path):
                os.unlink(db_path)

    def test_log_execution_with_error(self):
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
            db_path = tmp.name

        try:
            logger = ExecutionLogger(db_path)
            fingerprint = "error_fingerprint"

            logger.log_execution(
                input_fingerprint=fingerprint,
                duration_ms=50,
                exit_code=2,
                error_message="输入不能为空"
            )

            logs = logger.get_logs(fingerprint)
            assert len(logs) == 1
            assert logs[0]['exit_code'] == 2
            assert logs[0]['error_message'] == "输入不能为空"
            assert logs[0]['result'] is None

        finally:
            if os.path.exists(db_path):
                os.unlink(db_path)

    def test_get_logs_without_fingerprint(self):
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
            db_path = tmp.name

        try:
            logger = ExecutionLogger(db_path)

            for i in range(5):
                logger.log_execution(
                    input_fingerprint=f"fp_{i}",
                    duration_ms=i * 10,
                    exit_code=0
                )

            logs = logger.get_logs(limit=10)
            assert len(logs) == 5

            logs_limited = logger.get_logs(limit=3)
            assert len(logs_limited) == 3

        finally:
            if os.path.exists(db_path):
                os.unlink(db_path)

    def test_get_logs_by_fingerprint(self):
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
            db_path = tmp.name

        try:
            logger = ExecutionLogger(db_path)

            logger.log_execution(
                input_fingerprint="fp_a",
                duration_ms=10,
                exit_code=0
            )
            logger.log_execution(
                input_fingerprint="fp_b",
                duration_ms=20,
                exit_code=0
            )
            logger.log_execution(
                input_fingerprint="fp_a",
                duration_ms=30,
                exit_code=0
            )

            logs_a = logger.get_logs("fp_a")
            logs_b = logger.get_logs("fp_b")

            assert len(logs_a) == 2
            assert len(logs_b) == 1

        finally:
            if os.path.exists(db_path):
                os.unlink(db_path)

    def test_logs_ordered_by_time(self):
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
            db_path = tmp.name

        try:
            import time
            logger = ExecutionLogger(db_path)

            logger.log_execution(
                input_fingerprint="fp_1",
                duration_ms=10,
                exit_code=0
            )
            time.sleep(0.01)
            logger.log_execution(
                input_fingerprint="fp_2",
                duration_ms=20,
                exit_code=0
            )
            time.sleep(0.01)
            logger.log_execution(
                input_fingerprint="fp_3",
                duration_ms=30,
                exit_code=0
            )

            logs = logger.get_logs()
            assert len(logs) == 3
            assert logs[0]['input_fingerprint'] == "fp_3"
            assert logs[2]['input_fingerprint'] == "fp_1"

        finally:
            if os.path.exists(db_path):
                os.unlink(db_path)
