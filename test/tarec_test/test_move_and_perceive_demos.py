"""
Regression tests for the move-and-perceive demos: each demo drives the robot through an
environment with its objects at fixed locations, and what the dispatcher believes and
which tasks it activates at the end are compared with a recorded run.
"""

from __future__ import annotations

import importlib

import pytest
from typing_extensions import Any

from semantic_digital_twin.robots.hsrb import HSRB
from semantic_digital_twin.utils import rclpy_installed

from .dataset import (
    isr_test_bed_expectations,
    pr2_apartment_expectations,
    suturo_apartment_expectations,
)
from .dataset.demo_observation import DemoCase, DispatcherRecorder, ObservedDemoRun

# %% demo runs


@pytest.fixture(
    scope="module",
    params=[
        suturo_apartment_expectations.demo_case,
        isr_test_bed_expectations.demo_case,
        pr2_apartment_expectations.demo_case,
    ],
    ids=["suturo_apartment", "isr_test_bed", "pr2_apartment"],
)
def demo_case(request: pytest.FixtureRequest) -> DemoCase:
    """
    :return: One move-and-perceive demo and what it is expected to produce.
    """
    return request.param()


@pytest.fixture(scope="module")
def demo_run(demo_case: DemoCase) -> tuple[ObservedDemoRun, tuple[Any, ...]]:
    """
    Run the demo once with the HSR, its objects at the case's locations.

    :return: The observation of the run and what the demo's ``main`` returned.
    """
    if not rclpy_installed():
        pytest.skip("The move-and-perceive demos need ROS.")
    demo_module = importlib.import_module(demo_case.demo_module_name)
    recorder = DispatcherRecorder(set_up_world=demo_module.hsrb_setup_world)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(
            demo_module,
            "hsrb_setup_world",
            recorder.set_up_world_and_keep_dispatcher,
        )
        returned = demo_module.main(
            HSRB,
            locations=demo_case.object_locations,
            random_set_of_objects=False,
        )
    observed = ObservedDemoRun.from_dispatcher(
        dispatcher=recorder.dispatcher, robot_world_comparison=returned[0]
    )
    return observed, returned


@pytest.fixture(scope="module")
def observed_run(demo_run: tuple[ObservedDemoRun, tuple[Any, ...]]) -> ObservedDemoRun:
    """
    :return: What the dispatcher believed and activated at the end of the run.
    """
    return demo_run[0]


# %% robot belief


def test_demo_perceives_the_expected_objects(
    demo_case: DemoCase, observed_run: ObservedDemoRun
) -> None:
    """
    The robot perceives exactly the objects of the recorded run.
    """
    assert (
        observed_run.perceived_object_names
        == demo_case.expected_run.perceived_object_names
    )


def test_demo_finds_the_expected_objects_reachable(
    demo_case: DemoCase, observed_run: ObservedDemoRun
) -> None:
    """
    Of the perceived objects, exactly those of the recorded run are reachable.
    """
    assert (
        observed_run.reachable_object_names
        == demo_case.expected_run.reachable_object_names
    )


def test_demo_finds_the_expected_objects_misplaced(
    demo_case: DemoCase, observed_run: ObservedDemoRun
) -> None:
    """
    Of the perceived objects, exactly those of the recorded run are misplaced.
    """
    assert (
        observed_run.misplaced_object_names
        == demo_case.expected_run.misplaced_object_names
    )


# %% activated tasks


def test_demo_activates_the_expected_tasks(
    demo_case: DemoCase, observed_run: ObservedDemoRun
) -> None:
    """
    The dispatcher activates the tasks of the recorded run, each of its class.
    """
    assert {name: task.task_type for name, task in observed_run.tasks.items()} == {
        name: task.task_type for name, task in demo_case.expected_run.tasks.items()
    }


def test_demo_tasks_require_the_expected_objects(
    demo_case: DemoCase, observed_run: ObservedDemoRun
) -> None:
    """
    Each activated task requires the objects it required in the recorded run.
    """
    assert {
        name: task.required_object_names for name, task in observed_run.tasks.items()
    } == {
        name: task.required_object_names
        for name, task in demo_case.expected_run.tasks.items()
    }


def test_demo_tasks_have_the_expected_feasibility(
    demo_case: DemoCase, observed_run: ObservedDemoRun
) -> None:
    """
    Each activated task is as feasible as in the recorded run.
    """
    assert {
        name: task.feasibility for name, task in observed_run.tasks.items()
    } == pytest.approx(
        {name: task.feasibility for name, task in demo_case.expected_run.tasks.items()}
    )


def test_demo_tasks_have_the_expected_reward_and_duration(
    demo_case: DemoCase, observed_run: ObservedDemoRun
) -> None:
    """
    Each activated task is worth the reward and takes the duration of the recorded run.
    """
    assert {
        name: (task.reward, task.duration) for name, task in observed_run.tasks.items()
    } == {
        name: (task.reward, task.duration)
        for name, task in demo_case.expected_run.tasks.items()
    }


# %% returned results


def test_demo_compares_robot_belief_with_the_real_world(
    demo_case: DemoCase, observed_run: ObservedDemoRun
) -> None:
    """
    The demo's comparison of the robot's tasks with the fully informed ones is that of
    the recorded run.
    """
    assert observed_run.robot_world_comparison == [
        pytest.approx(row) if row[0] is not None else row
        for row in demo_case.expected_run.robot_world_comparison
    ]


def test_demo_returns_the_feasibility_summary(
    demo_case: DemoCase, demo_run: tuple[ObservedDemoRun, tuple[Any, ...]]
) -> None:
    """
    The feasibility per task kind the demo returns is that of the recorded run.
    """
    if demo_case.expected_feasibility_summary is None:
        pytest.skip("This demo returns no feasibility summary.")
    assert demo_run[1][3] == pytest.approx(demo_case.expected_feasibility_summary)
