"""
Tests that every covered task is triggered as the theoretical model of the thesis says:
a task becomes a candidate only when its independent trigger holds and objects satisfy
its object type specific trigger.
"""

from __future__ import annotations

import datetime

import pytest

from tarec.classes_and_methods.tasks import (
    CleanTableTask,
    LoadDishwasherTask,
    PutAwayObjectTask,
    SetTableTask,
    UnloadDishwasherTask,
)

from .dataset.scoring_household import ScoringHousehold
from .dataset.thesis_triggers import ThesisMealTimes

# %% fixtures


@pytest.fixture(scope="module")
def household() -> ScoringHousehold:
    """
    :return: The household every trigger test perceives.
    """
    return ScoringHousehold.create_in_new_world()


@pytest.fixture(scope="module")
def meal_times() -> ThesisMealTimes:
    """
    :return: The meal times of the thesis.
    """
    return ThesisMealTimes()


# %% set table


@pytest.mark.parametrize(
    "time", ThesisMealTimes().times_within_meals(), ids=lambda time: f"{time:%H:%M}"
)
def test_set_table_is_triggered_at_meal_time(
    household: ScoringHousehold, time: datetime.datetime
) -> None:
    """
    At meal time, with no human near and the dining table looked at, the dining table is
    set.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[],
            reachable=[],
            misplaced=[],
            objects_on_table=[],
            objects_in_rack=[],
        ),
        latest_perception=[],
        looked_at=[household.dining_table],
        time=time,
    )
    tasks = SetTableTask.triggered_tasks(context=context)
    assert [(type(task), task.table) for task in tasks] == [
        (SetTableTask, household.dining_table)
    ]


@pytest.mark.parametrize(
    "time", ThesisMealTimes().times_outside_meals(), ids=lambda time: f"{time:%H:%M}"
)
def test_set_table_is_not_triggered_outside_meal_time(
    household: ScoringHousehold, time: datetime.datetime
) -> None:
    """
    Outside meal time the table is not set.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[],
            reachable=[],
            misplaced=[],
            objects_on_table=[],
            objects_in_rack=[],
        ),
        latest_perception=[],
        looked_at=[household.dining_table],
        time=time,
    )
    assert SetTableTask.triggered_tasks(context=context) == []


def test_set_table_is_not_triggered_before_the_table_was_looked_at(
    household: ScoringHousehold, meal_times: ThesisMealTimes
) -> None:
    """
    A table the robot has not looked at yet is not set.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[],
            reachable=[],
            misplaced=[],
            objects_on_table=[],
            objects_in_rack=[],
        ),
        latest_perception=[],
        looked_at=[household.dishwasher_rack],
        time=meal_times.times_within_meals()[0],
    )
    assert SetTableTask.triggered_tasks(context=context) == []


# %% clean table


@pytest.mark.parametrize(
    "time", ThesisMealTimes().times_outside_meals(), ids=lambda time: f"{time:%H:%M}"
)
def test_clean_table_is_triggered_outside_meal_time(
    household: ScoringHousehold, time: datetime.datetime
) -> None:
    """
    Outside meal time, with an object seen on the looked-at dining table, the table is
    cleared.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[household.cup],
            reachable=[household.cup],
            misplaced=[],
            objects_on_table=[household.cup],
            objects_in_rack=[],
        ),
        latest_perception=[household.cup],
        looked_at=[household.dining_table],
        time=time,
    )
    tasks = CleanTableTask.triggered_tasks(context=context)
    assert [(type(task), task.table) for task in tasks] == [
        (CleanTableTask, household.dining_table)
    ]


@pytest.mark.parametrize(
    "time", ThesisMealTimes().times_within_meals(), ids=lambda time: f"{time:%H:%M}"
)
def test_clean_table_is_not_triggered_at_meal_time(
    household: ScoringHousehold, time: datetime.datetime
) -> None:
    """
    At meal time the table is not cleared.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[household.cup],
            reachable=[household.cup],
            misplaced=[],
            objects_on_table=[household.cup],
            objects_in_rack=[],
        ),
        latest_perception=[household.cup],
        looked_at=[household.dining_table],
        time=time,
    )
    assert CleanTableTask.triggered_tasks(context=context) == []


def test_clean_table_is_not_triggered_for_an_empty_table(
    household: ScoringHousehold, meal_times: ThesisMealTimes
) -> None:
    """
    A table with nothing on it is not cleared.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[household.cup],
            reachable=[household.cup],
            misplaced=[],
            objects_on_table=[],
            objects_in_rack=[],
        ),
        latest_perception=[household.cup],
        looked_at=[household.dining_table],
        time=meal_times.times_outside_meals()[0],
    )
    assert CleanTableTask.triggered_tasks(context=context) == []


def test_clean_table_is_not_triggered_before_the_table_was_looked_at(
    household: ScoringHousehold, meal_times: ThesisMealTimes
) -> None:
    """
    A table the robot has not looked at yet is not cleared.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[household.cup],
            reachable=[household.cup],
            misplaced=[],
            objects_on_table=[household.cup],
            objects_in_rack=[],
        ),
        latest_perception=[household.cup],
        looked_at=[],
        time=meal_times.times_outside_meals()[0],
    )
    assert CleanTableTask.triggered_tasks(context=context) == []


# %% put away object


def test_put_away_object_is_triggered_for_every_misplaced_object(
    household: ScoringHousehold, meal_times: ThesisMealTimes
) -> None:
    """
    Every misplaced object gets a task of its own.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[household.bottle, household.cup, household.milk],
            reachable=[],
            misplaced=[household.bottle, household.milk],
            objects_on_table=[],
            objects_in_rack=[],
        ),
        latest_perception=[],
        looked_at=[],
        time=meal_times.times_outside_meals()[0],
    )
    tasks = PutAwayObjectTask.triggered_tasks(context=context)
    assert [task.misplaced_object for task in tasks] == [
        household.bottle,
        household.milk,
    ]


def test_put_away_object_is_not_triggered_without_misplaced_objects(
    household: ScoringHousehold, meal_times: ThesisMealTimes
) -> None:
    """
    Without a misplaced object nothing is put away.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[household.cup],
            reachable=[household.cup],
            misplaced=[],
            objects_on_table=[],
            objects_in_rack=[],
        ),
        latest_perception=[],
        looked_at=[],
        time=meal_times.times_outside_meals()[0],
    )
    assert PutAwayObjectTask.triggered_tasks(context=context) == []


# %% load dishwasher


def test_load_dishwasher_is_triggered_by_a_dish_to_load(
    household: ScoringHousehold, meal_times: ThesisMealTimes
) -> None:
    """
    With the dishwasher looked at and a dish where dirty dishes wait, the dishwasher is
    loaded.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[household.bowl],
            reachable=[household.bowl],
            misplaced=[],
            objects_on_table=[],
            objects_in_rack=[],
        ),
        latest_perception=[],
        looked_at=[household.dishwasher_rack],
        time=meal_times.times_outside_meals()[0],
    )
    tasks = LoadDishwasherTask.triggered_tasks(context=context)
    assert [(type(task), task.dishwasher_rack) for task in tasks] == [
        (LoadDishwasherTask, household.dishwasher_rack)
    ]


def test_load_dishwasher_is_not_triggered_without_a_dish_to_load(
    household: ScoringHousehold, meal_times: ThesisMealTimes
) -> None:
    """
    Without a dish to load, the dishwasher is not loaded.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[household.bowl, household.bottle],
            reachable=[household.bowl, household.bottle],
            misplaced=[household.bowl],
            objects_on_table=[],
            objects_in_rack=[],
        ),
        latest_perception=[],
        looked_at=[household.dishwasher_rack],
        time=meal_times.times_outside_meals()[0],
    )
    assert LoadDishwasherTask.triggered_tasks(context=context) == []


def test_load_dishwasher_is_not_triggered_without_a_dishwasher(
    household: ScoringHousehold, meal_times: ThesisMealTimes
) -> None:
    """
    A household without a dishwasher has none to load.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[household.bowl],
            reachable=[household.bowl],
            misplaced=[],
            objects_on_table=[],
            objects_in_rack=[],
        ),
        latest_perception=[],
        looked_at=[household.dishwasher_rack],
        time=meal_times.times_outside_meals()[0],
        dishwasher_exists=False,
    )
    assert LoadDishwasherTask.triggered_tasks(context=context) == []


def test_load_dishwasher_is_not_triggered_before_the_dishwasher_was_looked_at(
    household: ScoringHousehold, meal_times: ThesisMealTimes
) -> None:
    """
    A dishwasher the robot has not looked at yet is not loaded.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[household.bowl],
            reachable=[household.bowl],
            misplaced=[],
            objects_on_table=[],
            objects_in_rack=[],
        ),
        latest_perception=[],
        looked_at=[household.dining_table],
        time=meal_times.times_outside_meals()[0],
    )
    assert LoadDishwasherTask.triggered_tasks(context=context) == []


# %% unload dishwasher


def test_unload_dishwasher_is_triggered_by_a_dish_in_the_rack(
    household: ScoringHousehold, meal_times: ThesisMealTimes
) -> None:
    """
    With the dishwasher looked at and a dish in its rack, the dishwasher is unloaded.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[household.plate],
            reachable=[household.plate],
            misplaced=[household.plate],
            objects_on_table=[],
            objects_in_rack=[household.plate],
        ),
        latest_perception=[],
        looked_at=[household.dishwasher_rack],
        time=meal_times.times_outside_meals()[0],
    )
    tasks = UnloadDishwasherTask.triggered_tasks(context=context)
    assert [(type(task), task.dishwasher_rack) for task in tasks] == [
        (UnloadDishwasherTask, household.dishwasher_rack)
    ]


def test_unload_dishwasher_is_not_triggered_by_an_empty_rack(
    household: ScoringHousehold, meal_times: ThesisMealTimes
) -> None:
    """
    A dishwasher without dishes in its rack is not unloaded.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[household.plate],
            reachable=[household.plate],
            misplaced=[household.plate],
            objects_on_table=[],
            objects_in_rack=[],
        ),
        latest_perception=[],
        looked_at=[household.dishwasher_rack],
        time=meal_times.times_outside_meals()[0],
    )
    assert UnloadDishwasherTask.triggered_tasks(context=context) == []


def test_unload_dishwasher_is_not_triggered_by_something_other_than_a_dish(
    household: ScoringHousehold, meal_times: ThesisMealTimes
) -> None:
    """
    Only dishes are unloaded, so an object in the rack that is no dish does not trigger
    unloading.
    """
    context = household.trigger_context(
        belief=household.belief(
            perceived=[household.bottle],
            reachable=[household.bottle],
            misplaced=[household.bottle],
            objects_on_table=[],
            objects_in_rack=[household.bottle],
        ),
        latest_perception=[],
        looked_at=[household.dishwasher_rack],
        time=meal_times.times_outside_meals()[0],
    )
    assert UnloadDishwasherTask.triggered_tasks(context=context) == []
