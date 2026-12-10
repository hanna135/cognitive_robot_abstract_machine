"""
Situations of the covered tasks with the feasibility, reward and duration the scoring
model of the thesis gives them.
"""

from __future__ import annotations

from dataclasses import dataclass

from typing_extensions import Callable, TYPE_CHECKING

from .scoring_household import ScoringHousehold
from .thesis_scoring import (
    ThesisFeasibilityWeights,
    ThesisScoringTable,
    WeightedFeasibility,
)

if TYPE_CHECKING:
    from tarec.classes_and_methods.tasks import Task

# %% scoring case


@dataclass(kw_only=True)
class ScoringCase:
    """
    A task in one situation and what the thesis says it scores there.
    """

    description: str
    """
    The situation, as it reads in the test id.
    """

    build_task: Callable[[ScoringHousehold], Task]
    """
    Sets the task up in the household.
    """

    expected_feasibility: WeightedFeasibility
    """
    The feasibility the thesis gives the task.
    """

    expected_reward: float
    """
    The maximum points the thesis gives the task.
    """

    expected_duration: float
    """
    The expected duration, in seconds, the thesis gives the task.
    """

    @property
    def expected_score(self) -> float:
        """
        :return: The score of the thesis: the feasibility times the reward.
        """
        return self.expected_feasibility.feasibility * self.expected_reward

    @property
    def expected_normalized_score(self) -> float:
        """
        :return: The normalized score of the thesis: the score divided by the duration.
        """
        return self.expected_score / self.expected_duration


# %% tasks updated to a later belief


def set_table_after_perceiving_the_last_two_items(
    household: ScoringHousehold,
) -> Task:
    """
    :return: Set Table set up with six breakfast items found, then updated to all eight.
    """
    task = household.set_table_task(
        perceived=household.breakfast_items()[:6],
        reachable=household.breakfast_items()[:6],
        objects_on_table=[],
    )
    task.update_to_current_world_state(
        household.world,
        household.breakfast_items(),
        household.breakfast_items(),
        household.surface_cache(surface=household.dining_table, objects_on_surface=[]),
    )
    return task


def clean_table_after_perceiving_the_remaining_object(
    household: ScoringHousehold,
) -> Task:
    """
    :return: Clean Table set up with two of the three objects on the table perceived,
        then updated to all three.
    """
    objects_on_table = [household.plate, household.knife, household.cup]
    task = household.clean_table_task(
        perceived=[household.plate, household.cup],
        reachable=[household.plate, household.cup],
        objects_on_table=objects_on_table,
    )
    task.update_to_current_world_state(
        household.world,
        objects_on_table,
        objects_on_table,
        household.surface_cache(
            surface=household.dining_table, objects_on_surface=objects_on_table
        ),
    )
    return task


def load_dishwasher_after_perceiving_two_more_dishes(
    household: ScoringHousehold,
) -> Task:
    """
    :return: Load Dishwasher set up with one dish found, then updated to three.
    """
    task = household.load_dishwasher_task(
        dishes=[household.bowl],
        perceived=[household.bowl, household.dishwasher_tab],
        reachable=[household.bowl, household.dishwasher_tab],
        objects_in_rack=[],
    )
    dishes = [household.bowl, household.plate, household.spoon]
    perceived = [*dishes, household.dishwasher_tab]
    task.update_to_current_world_state(
        household.world,
        perceived,
        perceived,
        surface_cache={},
        support_cache=household.rack_support_cache(
            perceived=perceived, objects_in_rack=[]
        ),
        required_objects=dishes,
    )
    return task


def unload_dishwasher_after_perceiving_a_second_dish(
    household: ScoringHousehold,
) -> Task:
    """
    :return: Unload Dishwasher set up with one dish found, then updated to two.
    """
    task = household.unload_dishwasher_task(
        dishes=[household.plate],
        perceived=[household.plate],
        reachable=[household.plate],
    )
    dishes = [household.plate, household.bowl]
    task.update_to_current_world_state(
        household.world,
        dishes,
        reachable_objects=dishes,
        surface_cache={},
        required_objects=dishes,
    )
    return task


# %% cases


def put_away_object_cases(
    *, table: ThesisScoringTable, weights: ThesisFeasibilityWeights
) -> list[ScoringCase]:
    """
    :return: The cases of Put Away Object.
    """
    total_weight = weights.object_exists + weights.object_reachable
    return [
        ScoringCase(
            description="put away: object perceived and reachable",
            build_task=lambda household: household.put_away_task(
                misplaced_object=household.bottle,
                perceived=[household.bottle],
                reachable=[household.bottle],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=total_weight, total_weight=total_weight
            ),
            expected_reward=table.points_per_object,
            expected_duration=table.duration(objects=1),
        ),
        ScoringCase(
            description="put away: object perceived, not reachable",
            build_task=lambda household: household.put_away_task(
                misplaced_object=household.bottle,
                perceived=[household.bottle],
                reachable=[],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=weights.object_exists, total_weight=total_weight
            ),
            expected_reward=table.points_per_object,
            expected_duration=table.duration(objects=1),
        ),
        ScoringCase(
            description="put away: object not perceived",
            build_task=lambda household: household.put_away_task(
                misplaced_object=household.bottle, perceived=[], reachable=[]
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=0, total_weight=total_weight
            ),
            expected_reward=table.points_per_object,
            expected_duration=table.duration(objects=1),
        ),
    ]


def set_table_cases(
    *, table: ThesisScoringTable, weights: ThesisFeasibilityWeights
) -> list[ScoringCase]:
    """
    :return: The cases of Set Table, whose eight required objects include two pieces of
        cutlery and a plate.
    """
    per_object = weights.object_exists + weights.object_reachable
    total_weight = weights.table_empty + 8 * per_object
    reward = table.table_task_reward(objects=8, cutlery=2, plates=1)
    return [
        ScoringCase(
            description="set table: 8 of 8 found and reachable, table empty",
            build_task=lambda household: household.set_table_task(
                perceived=household.breakfast_items(),
                reachable=household.breakfast_items(),
                objects_on_table=[],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=total_weight, total_weight=total_weight
            ),
            expected_reward=reward,
            expected_duration=table.duration(objects=8),
        ),
        ScoringCase(
            description="set table: 6 of 8 found and reachable, table empty",
            build_task=lambda household: household.set_table_task(
                perceived=household.breakfast_items()[:6],
                reachable=household.breakfast_items()[:6],
                objects_on_table=[],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=weights.table_empty + 6 * per_object,
                total_weight=total_weight,
            ),
            expected_reward=reward,
            expected_duration=table.duration(objects=6),
        ),
        ScoringCase(
            description="set table: 6 of 8 found, 3 of them reachable, table empty",
            build_task=lambda household: household.set_table_task(
                perceived=household.breakfast_items()[:6],
                reachable=household.breakfast_items()[:3],
                objects_on_table=[],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=weights.table_empty
                + 6 * weights.object_exists
                + 3 * weights.object_reachable,
                total_weight=total_weight,
            ),
            expected_reward=reward,
            expected_duration=table.duration(objects=6),
        ),
        ScoringCase(
            description="set table: 8 of 8 found, none reachable, table empty",
            build_task=lambda household: household.set_table_task(
                perceived=household.breakfast_items(),
                reachable=[],
                objects_on_table=[],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=weights.table_empty + 8 * weights.object_exists,
                total_weight=total_weight,
            ),
            expected_reward=reward,
            expected_duration=table.duration(objects=8),
        ),
        ScoringCase(
            description="set table: 6 of 8 found and reachable, table occupied",
            build_task=lambda household: household.set_table_task(
                perceived=[*household.breakfast_items()[:6], household.bottle],
                reachable=household.breakfast_items()[:6],
                objects_on_table=[household.bottle],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=6 * per_object, total_weight=total_weight
            ),
            expected_reward=reward,
            expected_duration=table.duration(objects=6),
        ),
        ScoringCase(
            description="set table: 1 of 8 found and reachable, table empty",
            build_task=lambda household: household.set_table_task(
                perceived=household.breakfast_items()[:1],
                reachable=household.breakfast_items()[:1],
                objects_on_table=[],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=weights.table_empty + per_object,
                total_weight=total_weight,
            ),
            expected_reward=reward,
            expected_duration=table.duration(objects=1),
        ),
        ScoringCase(
            description="set table: a second bowl adds no time",
            build_task=lambda household: household.set_table_task(
                perceived=[*household.breakfast_items(), household.second_bowl],
                reachable=[*household.breakfast_items(), household.second_bowl],
                objects_on_table=[],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=total_weight, total_weight=total_weight
            ),
            expected_reward=reward,
            expected_duration=table.duration(objects=8),
        ),
        ScoringCase(
            description="set table: an object it does not require adds no time",
            build_task=lambda household: household.set_table_task(
                perceived=[*household.breakfast_items()[:6], household.bottle],
                reachable=[*household.breakfast_items()[:6], household.bottle],
                objects_on_table=[],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=weights.table_empty + 6 * per_object,
                total_weight=total_weight,
            ),
            expected_reward=reward,
            expected_duration=table.duration(objects=6),
        ),
        ScoringCase(
            description="set table: updated from 6 of 8 to 8 of 8 found",
            build_task=set_table_after_perceiving_the_last_two_items,
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=total_weight, total_weight=total_weight
            ),
            expected_reward=reward,
            expected_duration=table.duration(objects=8),
        ),
    ]


def clean_table_cases(
    *, table: ThesisScoringTable, weights: ThesisFeasibilityWeights
) -> list[ScoringCase]:
    """
    :return: The cases of Clean Table.
    """
    per_object = weights.object_exists + weights.object_reachable
    return [
        ScoringCase(
            description="clean table: plate and knife",
            build_task=lambda household: household.clean_table_task(
                perceived=[household.plate, household.knife],
                reachable=[household.plate, household.knife],
                objects_on_table=[household.plate, household.knife],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=2 * per_object, total_weight=2 * per_object
            ),
            expected_reward=table.table_task_reward(objects=2, cutlery=1, plates=1),
            expected_duration=table.duration(objects=2),
        ),
        ScoringCase(
            description="clean table: cup and milk, neither cutlery nor plate",
            build_task=lambda household: household.clean_table_task(
                perceived=[household.cup, household.milk],
                reachable=[household.cup, household.milk],
                objects_on_table=[household.cup, household.milk],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=2 * per_object, total_weight=2 * per_object
            ),
            expected_reward=table.table_task_reward(objects=2, cutlery=0, plates=0),
            expected_duration=table.duration(objects=2),
        ),
        ScoringCase(
            description="clean table: spoon, knife and plate",
            build_task=lambda household: household.clean_table_task(
                perceived=[household.spoon, household.knife, household.plate],
                reachable=[household.spoon, household.knife, household.plate],
                objects_on_table=[household.spoon, household.knife, household.plate],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=3 * per_object, total_weight=3 * per_object
            ),
            expected_reward=table.table_task_reward(objects=3, cutlery=2, plates=1),
            expected_duration=table.duration(objects=3),
        ),
        ScoringCase(
            description="clean table: 2 of the 3 objects on it perceived",
            build_task=lambda household: household.clean_table_task(
                perceived=[household.plate, household.cup],
                reachable=[household.plate, household.cup],
                objects_on_table=[household.plate, household.knife, household.cup],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=2 * per_object, total_weight=2 * per_object
            ),
            expected_reward=table.table_task_reward(objects=2, cutlery=0, plates=1),
            expected_duration=table.duration(objects=2),
        ),
        ScoringCase(
            description="clean table: 1 of 2 objects reachable",
            build_task=lambda household: household.clean_table_task(
                perceived=[household.plate, household.cup],
                reachable=[household.plate],
                objects_on_table=[household.plate, household.cup],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=2 * weights.object_exists + weights.object_reachable,
                total_weight=2 * per_object,
            ),
            expected_reward=table.table_task_reward(objects=2, cutlery=0, plates=1),
            expected_duration=table.duration(objects=2),
        ),
        ScoringCase(
            description="clean table: updated from 2 to 3 perceived objects",
            build_task=clean_table_after_perceiving_the_remaining_object,
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=3 * per_object, total_weight=3 * per_object
            ),
            expected_reward=table.table_task_reward(objects=3, cutlery=1, plates=1),
            expected_duration=table.duration(objects=3),
        ),
    ]


def load_dishwasher_cases(
    *, table: ThesisScoringTable, weights: ThesisFeasibilityWeights
) -> list[ScoringCase]:
    """
    :return: The cases of Load Dishwasher.
    """
    per_object = weights.object_exists + weights.object_reachable
    tab_weight = weights.dishwasher_tab_exists + weights.dishwasher_tab_reachable

    def total_weight(dishes: int) -> float:
        return weights.dishwasher_empty + tab_weight + dishes * per_object

    return [
        ScoringCase(
            description="load dishwasher: 1 dish, tab reachable, dishwasher empty",
            build_task=lambda household: household.load_dishwasher_task(
                dishes=[household.bowl],
                perceived=[household.bowl, household.dishwasher_tab],
                reachable=[household.bowl, household.dishwasher_tab],
                objects_in_rack=[],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=total_weight(1), total_weight=total_weight(1)
            ),
            expected_reward=table.load_dishwasher_reward(objects=1),
            expected_duration=table.duration(objects=1, dishwasher_operations=1),
        ),
        ScoringCase(
            description="load dishwasher: 3 dishes, tab reachable, dishwasher empty",
            build_task=lambda household: household.load_dishwasher_task(
                dishes=[household.bowl, household.plate, household.spoon],
                perceived=[
                    household.bowl,
                    household.plate,
                    household.spoon,
                    household.dishwasher_tab,
                ],
                reachable=[
                    household.bowl,
                    household.plate,
                    household.spoon,
                    household.dishwasher_tab,
                ],
                objects_in_rack=[],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=total_weight(3), total_weight=total_weight(3)
            ),
            expected_reward=table.load_dishwasher_reward(objects=3),
            expected_duration=table.duration(objects=3, dishwasher_operations=1),
        ),
        ScoringCase(
            description="load dishwasher: no tab perceived",
            build_task=lambda household: household.load_dishwasher_task(
                dishes=[household.bowl],
                perceived=[household.bowl],
                reachable=[household.bowl],
                objects_in_rack=[],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=weights.dishwasher_empty + per_object,
                total_weight=total_weight(1),
            ),
            expected_reward=table.load_dishwasher_reward(objects=1),
            expected_duration=table.duration(objects=1, dishwasher_operations=1),
        ),
        ScoringCase(
            description="load dishwasher: tab perceived, not reachable",
            build_task=lambda household: household.load_dishwasher_task(
                dishes=[household.bowl],
                perceived=[household.bowl, household.dishwasher_tab],
                reachable=[household.bowl],
                objects_in_rack=[],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=weights.dishwasher_empty
                + weights.dishwasher_tab_exists
                + per_object,
                total_weight=total_weight(1),
            ),
            expected_reward=table.load_dishwasher_reward(objects=1),
            expected_duration=table.duration(objects=1, dishwasher_operations=1),
        ),
        ScoringCase(
            description="load dishwasher: dishwasher not empty",
            build_task=lambda household: household.load_dishwasher_task(
                dishes=[household.bowl],
                perceived=[household.bowl, household.cup, household.dishwasher_tab],
                reachable=[household.bowl, household.cup, household.dishwasher_tab],
                objects_in_rack=[household.cup],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=tab_weight + per_object,
                total_weight=total_weight(1),
            ),
            expected_reward=table.load_dishwasher_reward(objects=1),
            expected_duration=table.duration(objects=1, dishwasher_operations=1),
        ),
        ScoringCase(
            description="load dishwasher: 1 of 2 dishes reachable",
            build_task=lambda household: household.load_dishwasher_task(
                dishes=[household.bowl, household.plate],
                perceived=[household.bowl, household.plate, household.dishwasher_tab],
                reachable=[household.bowl, household.dishwasher_tab],
                objects_in_rack=[],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=weights.dishwasher_empty
                + tab_weight
                + 2 * weights.object_exists
                + weights.object_reachable,
                total_weight=total_weight(2),
            ),
            expected_reward=table.load_dishwasher_reward(objects=2),
            expected_duration=table.duration(objects=2, dishwasher_operations=1),
        ),
        ScoringCase(
            description="load dishwasher: updated from 1 to 3 dishes",
            build_task=load_dishwasher_after_perceiving_two_more_dishes,
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=total_weight(3), total_weight=total_weight(3)
            ),
            expected_reward=table.load_dishwasher_reward(objects=3),
            expected_duration=table.duration(objects=3, dishwasher_operations=1),
        ),
    ]


def unload_dishwasher_cases(
    *, table: ThesisScoringTable, weights: ThesisFeasibilityWeights
) -> list[ScoringCase]:
    """
    :return: The cases of Unload Dishwasher.
    """
    per_object = weights.object_exists + weights.object_reachable
    return [
        ScoringCase(
            description="unload dishwasher: 1 dish",
            build_task=lambda household: household.unload_dishwasher_task(
                dishes=[household.plate],
                perceived=[household.plate],
                reachable=[household.plate],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=per_object, total_weight=per_object
            ),
            expected_reward=table.unload_dishwasher_reward(objects=1),
            expected_duration=table.duration(objects=1, dishwasher_operations=1),
        ),
        ScoringCase(
            description="unload dishwasher: 2 dishes",
            build_task=lambda household: household.unload_dishwasher_task(
                dishes=[household.plate, household.bowl],
                perceived=[household.plate, household.bowl],
                reachable=[household.plate, household.bowl],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=2 * per_object, total_weight=2 * per_object
            ),
            expected_reward=table.unload_dishwasher_reward(objects=2),
            expected_duration=table.duration(objects=2, dishwasher_operations=1),
        ),
        ScoringCase(
            description="unload dishwasher: 1 of 2 dishes reachable",
            build_task=lambda household: household.unload_dishwasher_task(
                dishes=[household.plate, household.bowl],
                perceived=[household.plate, household.bowl],
                reachable=[household.plate],
            ),
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=2 * weights.object_exists + weights.object_reachable,
                total_weight=2 * per_object,
            ),
            expected_reward=table.unload_dishwasher_reward(objects=2),
            expected_duration=table.duration(objects=2, dishwasher_operations=1),
        ),
        ScoringCase(
            description="unload dishwasher: updated from 1 to 2 dishes",
            build_task=unload_dishwasher_after_perceiving_a_second_dish,
            expected_feasibility=WeightedFeasibility(
                satisfied_weight=2 * per_object, total_weight=2 * per_object
            ),
            expected_reward=table.unload_dishwasher_reward(objects=2),
            expected_duration=table.duration(objects=2, dishwasher_operations=1),
        ),
    ]


def scoring_cases() -> list[ScoringCase]:
    """
    :return: The cases of every covered task, scored with the thesis's points and
        weights.
    """
    table = ThesisScoringTable()
    weights = ThesisFeasibilityWeights()
    return [
        *put_away_object_cases(table=table, weights=weights),
        *set_table_cases(table=table, weights=weights),
        *clean_table_cases(table=table, weights=weights),
        *load_dishwasher_cases(table=table, weights=weights),
        *unload_dishwasher_cases(table=table, weights=weights),
    ]
