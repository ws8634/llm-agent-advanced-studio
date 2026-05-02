import sys
from typing import List, Dict, Any, Tuple, Optional

EXIT_CODE_EMPTY = 2
EXIT_CODE_INVALID_UTF8 = 3
EXIT_CODE_TOO_LONG = 4
EXIT_CODE_DEPENDENCY_ERROR = 5


class InputValidationError(Exception):
    def __init__(self, message: str, exit_code: int):
        self.message = message
        self.exit_code = exit_code
        super().__init__(message)


class InputValidator:
    MAX_BYTES = 65535

    @classmethod
    def validate(cls, input_bytes: bytes) -> str:
        if len(input_bytes) > cls.MAX_BYTES:
            raise InputValidationError(
                f"输入超过 {cls.MAX_BYTES} 字节",
                EXIT_CODE_TOO_LONG
            )

        try:
            text = input_bytes.decode('utf-8')
        except UnicodeDecodeError:
            raise InputValidationError(
                "输入不是合法的 UTF-8 编码",
                EXIT_CODE_INVALID_UTF8
            )

        text = text.strip()
        if not text:
            raise InputValidationError(
                "输入不能为空",
                EXIT_CODE_EMPTY
            )

        return text


class DependencyValidator:
    @classmethod
    def validate(cls, steps: List[Dict[str, Any]]) -> Tuple[bool, Optional[str]]:
        step_ids = set()
        for step in steps:
            step_id = step.get('id')
            if step_id is None:
                return False, f"步骤缺少 id 字段"
            step_ids.add(step_id)

        for step in steps:
            step_id = step.get('id')
            dependencies = step.get('dependencies', [])
            for dep_id in dependencies:
                if dep_id not in step_ids:
                    return False, f"步骤 {step_id} 依赖不存在的步骤 {dep_id}"

        if cls._has_cycle(steps):
            return False, "步骤之间存在循环依赖"

        return True, None

    @classmethod
    def _has_cycle(cls, steps: List[Dict[str, Any]]) -> bool:
        step_map = {step['id']: step for step in steps}
        visited = set()
        recursion_stack = set()

        def dfs(step_id: int) -> bool:
            if step_id in recursion_stack:
                return True
            if step_id in visited:
                return False

            visited.add(step_id)
            recursion_stack.add(step_id)

            step = step_map.get(step_id)
            if step:
                for dep_id in step.get('dependencies', []):
                    if dfs(dep_id):
                        return True

            recursion_stack.remove(step_id)
            return False

        for step_id in step_map.keys():
            if dfs(step_id):
                return True

        return False
