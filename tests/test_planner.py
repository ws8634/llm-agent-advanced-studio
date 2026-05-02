import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from task_planner.planner import RuleBasedPlanner, BasePlanner
from task_planner.validator import DependencyValidator


class TestBasePlanner:
    def test_cannot_instantiate_abstract(self):
        with pytest.raises(TypeError):
            BasePlanner()

    def test_rule_based_planner_implements_interface(self):
        planner = RuleBasedPlanner()
        assert isinstance(planner, BasePlanner)
        assert planner.get_name() == "rule_based"


class TestRuleBasedPlannerDeterminism:
    def test_same_input_produces_same_output(self):
        planner = RuleBasedPlanner()
        task = "创建一个Python项目，实现测试功能，并编写文档"

        result1 = planner.plan(task)
        result2 = planner.plan(task)

        assert result1 == result2

    def test_multiple_calls_deterministic(self):
        planner = RuleBasedPlanner()
        task = "简单的任务描述"

        results = []
        for _ in range(5):
            results.append(planner.plan(task))

        for i in range(1, len(results)):
            assert results[i] == results[0]

    def test_different_inputs_produce_different_outputs(self):
        planner = RuleBasedPlanner()
        task1 = "创建项目结构"
        task2 = "实现核心功能模块"

        result1 = planner.plan(task1)
        result2 = planner.plan(task2)

        assert result1 != result2

    def test_same_steps_structure(self):
        planner = RuleBasedPlanner()
        task = "测试任务"

        result = planner.plan(task)

        assert len(result) > 0
        for step in result:
            assert 'id' in step
            assert 'description' in step
            assert 'dependencies' in step
            assert 'estimated_minutes' in step
            assert 'retry_on_failure' in step

            assert isinstance(step['id'], int)
            assert isinstance(step['description'], str)
            assert isinstance(step['dependencies'], list)
            assert isinstance(step['estimated_minutes'], int)
            assert isinstance(step['retry_on_failure'], bool)


class TestRuleBasedPlannerPlanning:
    def test_empty_steps_still_valid(self):
        planner = RuleBasedPlanner()
        result = planner.plan("任意任务")

        is_valid, _ = DependencyValidator.validate(result)
        assert is_valid is True

    def test_steps_with_create_keyword(self):
        planner = RuleBasedPlanner()
        result = planner.plan("创建一个新项目")

        assert len(result) > 0
        descriptions = [s['description'] for s in result]
        assert any('创建' in d for d in descriptions)

    def test_steps_with_implement_keyword(self):
        planner = RuleBasedPlanner()
        result = planner.plan("实现核心功能")

        descriptions = [s['description'] for s in result]
        assert any('实现' in d for d in descriptions)

    def test_steps_with_test_keyword(self):
        planner = RuleBasedPlanner()
        result = planner.plan("编写测试用例 test the code")

        descriptions = [s['description'] for s in result]
        assert any('测试' in d for d in descriptions)

    def test_steps_with_doc_keyword(self):
        planner = RuleBasedPlanner()
        result = planner.plan("编写README文档")

        descriptions = [s['description'] for s in result]
        assert any('文档' in d for d in descriptions)

    def test_estimated_minutes_positive(self):
        planner = RuleBasedPlanner()
        result = planner.plan("测试任务")

        for step in result:
            assert step['estimated_minutes'] > 0

    def test_dependencies_are_valid(self):
        planner = RuleBasedPlanner()
        result = planner.plan("创建一个复杂项目，实现多个模块，测试所有功能")

        step_ids = set(s['id'] for s in result)
        for step in result:
            for dep_id in step['dependencies']:
                assert dep_id in step_ids

    def test_verify_step_order(self):
        planner = RuleBasedPlanner()
        result = planner.plan("创建项目并测试")

        for i, step in enumerate(result):
            for dep_id in step['dependencies']:
                dep_step = next(s for s in result if s['id'] == dep_id)
                dep_index = result.index(dep_step)
                assert dep_index < i


class TestCustomPlanner:
    def test_custom_planner_can_be_used(self):
        class CustomPlanner(BasePlanner):
            def get_name(self) -> str:
                return "custom"

            def plan(self, task_description: str):
                return [
                    {
                        'id': 1,
                        'description': f'Custom: {task_description}',
                        'dependencies': [],
                        'estimated_minutes': 1,
                        'retry_on_failure': True
                    }
                ]

        planner = CustomPlanner()
        result = planner.plan("测试")

        assert len(result) == 1
        assert result[0]['description'] == 'Custom: 测试'
