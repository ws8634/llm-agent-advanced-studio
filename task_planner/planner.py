from abc import ABC, abstractmethod
from typing import List, Dict, Any
import hashlib


class BasePlanner(ABC):
    @abstractmethod
    def plan(self, task_description: str) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def get_name(self) -> str:
        pass


class RuleBasedPlanner(BasePlanner):
    def __init__(self):
        self._deterministic_seed = None

    def _compute_seed(self, task_description: str) -> int:
        hash_obj = hashlib.sha256(task_description.encode('utf-8'))
        return int(hash_obj.hexdigest()[:16], 16)

    def get_name(self) -> str:
        return "rule_based"

    def plan(self, task_description: str) -> List[Dict[str, Any]]:
        self._deterministic_seed = self._compute_seed(task_description)
        steps = self._generate_steps(task_description)
        return steps

    def _generate_steps(self, task_description: str) -> List[Dict[str, Any]]:
        steps = []
        keywords = self._extract_keywords(task_description)

        if '创建' in keywords or '新建' in keywords or '初始化' in keywords or 'setup' in keywords:
            steps.append({
                'id': 1,
                'description': '分析需求并创建项目结构',
                'dependencies': [],
                'estimated_minutes': 5,
                'retry_on_failure': True
            })

        steps.append({
            'id': len(steps) + 1,
            'description': '解析任务需求，明确输入输出',
            'dependencies': [steps[-1]['id']] if steps else [],
            'estimated_minutes': 3,
            'retry_on_failure': True
        })

        if '实现' in keywords or '编码' in keywords or '开发' in keywords or 'implement' in keywords:
            steps.append({
                'id': len(steps) + 1,
                'description': '实现核心功能模块',
                'dependencies': [steps[-1]['id']],
                'estimated_minutes': 15,
                'retry_on_failure': False
            })

        if '测试' in keywords or 'test' in keywords:
            steps.append({
                'id': len(steps) + 1,
                'description': '编写并执行测试用例',
                'dependencies': [steps[-1]['id']],
                'estimated_minutes': 10,
                'retry_on_failure': True
            })

        if '文档' in keywords or 'doc' in keywords or 'README' in task_description:
            steps.append({
                'id': len(steps) + 1,
                'description': '编写项目文档',
                'dependencies': [steps[-1]['id']] if steps else [],
                'estimated_minutes': 5,
                'retry_on_failure': True
            })

        steps.append({
            'id': len(steps) + 1,
            'description': '验证最终结果并输出',
            'dependencies': [steps[-1]['id']] if steps else [],
            'estimated_minutes': 2,
            'retry_on_failure': False
        })

        if not steps:
            steps = [
                {
                    'id': 1,
                    'description': '理解并分析任务需求',
                    'dependencies': [],
                    'estimated_minutes': 5,
                    'retry_on_failure': True
                },
                {
                    'id': 2,
                    'description': '制定执行计划',
                    'dependencies': [1],
                    'estimated_minutes': 3,
                    'retry_on_failure': True
                },
                {
                    'id': 3,
                    'description': '执行核心任务',
                    'dependencies': [2],
                    'estimated_minutes': 10,
                    'retry_on_failure': False
                },
                {
                    'id': 4,
                    'description': '验证结果并输出',
                    'dependencies': [3],
                    'estimated_minutes': 2,
                    'retry_on_failure': False
                }
            ]

        return steps

    def _extract_keywords(self, text: str) -> List[str]:
        keywords = []
        trigger_words = [
            '创建', '新建', '初始化', '设置', 'setup',
            '实现', '编码', '开发', '编写', 'implement', 'code',
            '测试', '验证', 'test', 'verify',
            '文档', '说明', 'README', 'doc',
            '规划', '计划', 'plan',
            '执行', '运行', 'execute', 'run'
        ]

        text_lower = text.lower()
        for word in trigger_words:
            if word in text_lower or word.lower() in text_lower:
                if word not in keywords:
                    keywords.append(word)

        return sorted(keywords)
