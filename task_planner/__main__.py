import sys
import json
import time
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from task_planner.validator import (
    InputValidator,
    DependencyValidator,
    InputValidationError,
    EXIT_CODE_DEPENDENCY_ERROR
)
from task_planner.planner import RuleBasedPlanner, BasePlanner
from task_planner.logger import ExecutionLogger


EXIT_CODE_SUCCESS = 0
EXIT_CODE_GENERAL_ERROR = 1


class TaskPlannerCLI:
    def __init__(self, planner: BasePlanner = None, logger: ExecutionLogger = None):
        self.planner = planner or RuleBasedPlanner()
        self.logger = logger or ExecutionLogger()

    def get_input(self) -> bytes:
        if len(sys.argv) > 1:
            return sys.argv[1].encode('utf-8')
        else:
            return sys.stdin.read().encode('utf-8')

    def print_human_readable_summary(self, steps: list, task_description: str) -> None:
        print("=" * 60, file=sys.stderr)
        print("任务规划摘要", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        print(f"任务描述: {task_description}", file=sys.stderr)
        print(f"-" * 60, file=sys.stderr)
        print(f"共规划 {len(steps)} 个步骤:", file=sys.stderr)
        print(file=sys.stderr)

        for step in steps:
            deps_str = ", ".join(map(str, step['dependencies'])) if step['dependencies'] else "无"
            retry_str = "是" if step['retry_on_failure'] else "否"
            print(f"  步骤 {step['id']}: {step['description']}", file=sys.stderr)
            print(f"    ├── 预估耗时: {step['estimated_minutes']} 分钟", file=sys.stderr)
            print(f"    ├── 依赖步骤: {deps_str}", file=sys.stderr)
            print(f"    └── 失败重试: {retry_str}", file=sys.stderr)
            print(file=sys.stderr)

        total_time = sum(step['estimated_minutes'] for step in steps)
        print("-" * 60, file=sys.stderr)
        print(f"总预估耗时: {total_time} 分钟", file=sys.stderr)
        print("=" * 60, file=sys.stderr)

    def run(self) -> int:
        start_time = time.time()
        exit_code = EXIT_CODE_SUCCESS
        result = None
        error_message = None
        fingerprint = None

        try:
            input_bytes = self.get_input()
            task_description = InputValidator.validate(input_bytes)
            fingerprint = ExecutionLogger.compute_fingerprint(task_description)

            steps = self.planner.plan(task_description)

            is_valid, error_msg = DependencyValidator.validate(steps)
            if not is_valid:
                print(error_msg, file=sys.stderr)
                exit_code = EXIT_CODE_DEPENDENCY_ERROR
                error_message = error_msg
                return exit_code

            result = steps
            print(json.dumps(steps, ensure_ascii=False, indent=2))
            self.print_human_readable_summary(steps, task_description)

        except InputValidationError as e:
            print(e.message, file=sys.stderr)
            exit_code = e.exit_code
            error_message = e.message
        except Exception as e:
            print(f"执行出错: {str(e)}", file=sys.stderr)
            exit_code = EXIT_CODE_GENERAL_ERROR
            error_message = str(e)
        finally:
            duration_ms = int((time.time() - start_time) * 1000)
            if fingerprint:
                self.logger.log_execution(
                    input_fingerprint=fingerprint,
                    duration_ms=duration_ms,
                    exit_code=exit_code,
                    result=result,
                    error_message=error_message
                )

        return exit_code


def main():
    cli = TaskPlannerCLI()
    sys.exit(cli.run())


if __name__ == '__main__':
    main()
