"""
The scoring model of the thesis, chapter *Theoretical Model*, written out so the tasks can
be checked against it: the points of the RoboCup@Home Pick and Place Challenge, the
duration estimate and the feasibility weights.
"""

from __future__ import annotations

from dataclasses import dataclass

# %% points and durations


@dataclass(kw_only=True)
class ThesisScoringTable:
    """
    The points and durations the thesis takes from the RoboCup@Home rulebook.
    """

    points_per_object: float = 200
    """
    Recognizing, picking up on the first attempt and placing one object.
    """

    points_per_cutlery: float = 50
    """
    The bonus for transporting one piece of cutlery to or from a table.
    """

    points_per_plate: float = 100
    """
    The bonus for transporting one plate to or from a table.
    """

    points_for_navigating_to_table: float = 15
    """
    Navigating to the table, awarded once per table task.
    """

    points_per_dishwasher_object: float = 70
    """
    The bonus for placing one object into, or taking it out of, the dishwasher.
    """

    points_for_picking_dishwasher_tab: float = 100
    """
    Picking up the dishwasher tab.
    """

    points_for_inserting_dishwasher_tab: float = 160
    """
    Putting the dishwasher tab into its slot.
    """

    points_for_handling_dishwasher_rack: float = 100
    """
    Pulling out and pushing in the dishwasher rack.
    """

    points_for_handling_dishwasher_door: float = 200
    """
    Opening and closing the dishwasher door.
    """

    seconds_per_object: float = 30
    """
    The time the thesis estimates for transporting one object.
    """

    seconds_per_dishwasher_operation: float = 60
    """
    The time the thesis estimates for closing the dishwasher.
    """

    def table_task_reward(self, *, objects: int, cutlery: int, plates: int) -> float:
        """
        :param objects: How many objects the task transports to or from the table.
        :param cutlery: How many of them are cutlery.
        :param plates: How many of them are plates.
        :return: The reward of Set Table or Clean Table.
        """
        return (
            objects * self.points_per_object
            + cutlery * self.points_per_cutlery
            + plates * self.points_per_plate
            + self.points_for_navigating_to_table
        )

    def load_dishwasher_reward(self, *, objects: int) -> float:
        """
        :param objects: How many objects are loaded into the dishwasher.
        :return: The reward of Load Dishwasher.
        """
        return (
            objects * (self.points_per_object + self.points_per_dishwasher_object)
            + self.points_for_picking_dishwasher_tab
            + self.points_for_inserting_dishwasher_tab
            + self.points_for_handling_dishwasher_rack
            + self.points_for_handling_dishwasher_door
        )

    def unload_dishwasher_reward(self, *, objects: int) -> float:
        """
        :param objects: How many objects are taken out of the dishwasher.
        :return: The reward of Unload Dishwasher.
        """
        return (
            objects * (self.points_per_object + self.points_per_dishwasher_object)
            + self.points_for_handling_dishwasher_rack
            + self.points_for_handling_dishwasher_door
        )

    def duration(self, *, objects: int, dishwasher_operations: int = 0) -> float:
        """
        :param objects: How many objects the task transports.
        :param dishwasher_operations: How often the task closes the dishwasher.
        :return: The expected duration of the task, in seconds.
        """
        return (
            objects * self.seconds_per_object
            + dishwasher_operations * self.seconds_per_dishwasher_operation
        )


# %% feasibility weights


@dataclass(kw_only=True)
class ThesisFeasibilityWeights:
    """
    The importance weights the thesis assigns to the preconditions and constraints.
    """

    object_exists: float = 1
    """
    A required object has been perceived.
    """

    object_reachable: float = 0.5
    """
    A required object can be reached.
    """

    table_empty: float = 3
    """
    The table Set Table sets is empty.
    """

    dishwasher_empty: float = 3
    """
    The dishwasher Load Dishwasher loads is empty.
    """

    dishwasher_tab_exists: float = 2
    """
    A dishwasher tab has been perceived.
    """

    dishwasher_tab_reachable: float = 0.5
    """
    The dishwasher tab can be reached.
    """


@dataclass(kw_only=True)
class WeightedFeasibility:
    """
    A feasibility as the thesis defines it: the weight of the satisfied preconditions and
    constraints divided by the weight of all of them.
    """

    satisfied_weight: float
    """
    The summed weight of the preconditions and constraints that hold.
    """

    total_weight: float
    """
    The summed weight of all preconditions and constraints of the task.
    """

    @property
    def feasibility(self) -> float:
        """
        :return: The feasibility the weights determine.
        """
        return self.satisfied_weight / self.total_weight
