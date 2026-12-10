"""
Tests that every covered task scores as the scoring model of the thesis says: its
feasibility is the weighted share of the preconditions and constraints that hold, its
score is feasibility times reward, and its normalized score is the score per second of
the expected duration.
"""

from __future__ import annotations

import pytest

from .dataset.scoring_cases import ScoringCase, scoring_cases
from .dataset.scoring_household import ScoringHousehold

# %% fixtures


@pytest.fixture(scope="module")
def household() -> ScoringHousehold:
    """
    :return: The household every scoring case sets its task up in.
    """
    return ScoringHousehold.create_in_new_world()


def scoring_case_id(case: ScoringCase) -> str:
    """
    :param case: A scoring case.
    :return: The id the case has in the test report.
    """
    return case.description


# %% parts of the score


@pytest.mark.parametrize("case", scoring_cases(), ids=scoring_case_id)
def test_task_feasibility(case: ScoringCase, household: ScoringHousehold) -> None:
    """
    The feasibility is the weighted share of the preconditions and constraints that
    hold.
    """
    task = case.build_task(household)
    assert task.calculate_feasibility() == pytest.approx(
        case.expected_feasibility.feasibility
    )


@pytest.mark.parametrize("case", scoring_cases(), ids=scoring_case_id)
def test_task_reward(case: ScoringCase, household: ScoringHousehold) -> None:
    """
    The reward adds the rulebook points of every step of the task.
    """
    task = case.build_task(household)
    assert task.reward == pytest.approx(case.expected_reward)


@pytest.mark.parametrize("case", scoring_cases(), ids=scoring_case_id)
def test_task_duration(case: ScoringCase, household: ScoringHousehold) -> None:
    """
    The duration counts thirty seconds per object the task transports and a minute per
    dishwasher operation.
    """
    task = case.build_task(household)
    assert task.duration == pytest.approx(case.expected_duration)


# %% score


@pytest.mark.parametrize("case", scoring_cases(), ids=scoring_case_id)
def test_task_current_score(case: ScoringCase, household: ScoringHousehold) -> None:
    """
    The current score is the reward weighted with the feasibility.
    """
    task = case.build_task(household)
    assert task.calculate_current_score() == pytest.approx(case.expected_score)


@pytest.mark.parametrize("case", scoring_cases(), ids=scoring_case_id)
def test_task_normalized_score(case: ScoringCase, household: ScoringHousehold) -> None:
    """
    The normalized score is the current score per second of the expected duration.
    """
    task = case.build_task(household)
    assert task.calculate_current_score_normalized() == pytest.approx(
        case.expected_normalized_score
    )
