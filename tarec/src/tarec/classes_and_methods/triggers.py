"""
The cues in the environment that make a task a candidate for execution: the independent
trigger conditions of the theoretical model, which refer to fixed entities and the
situation rather than to a particular object.
"""

from __future__ import annotations

import datetime
from abc import ABC, abstractmethod
from dataclasses import dataclass

from typing_extensions import TYPE_CHECKING

from tarec.actions.predicate_mock import human_near, is_empty

if TYPE_CHECKING:
    from semantic_digital_twin.semantic_annotations.mixins import HasSupportingSurface
    from semantic_digital_twin.world_description.world_entity import (
        Body,
        SemanticAnnotation,
    )
    from tarec.classes_and_methods.tasks import Belief


# %% trigger context


@dataclass(kw_only=True)
class TriggerContext:
    """
    What the triggers of the tasks read when a perception arrives.
    """

    belief: Belief
    """
    What the robot knows about the world.
    """

    latest_perception: list[SemanticAnnotation]
    """
    The objects the perception that just arrived shows.
    """

    perceived_furniture: list[Body]
    """
    The furniture the robot has looked at.
    """

    dining_table: HasSupportingSurface
    """
    The table meals are served on.
    """

    dishwasher_exists: bool
    """
    Whether the household has a dishwasher.
    """

    set_table_time: datetime.datetime
    """
    The time of day the trigger of Set Table reads.
    """

    clean_table_time: datetime.datetime
    """
    The time of day the trigger of Clean Table reads.
    """

    def has_looked_at(self, *, furniture_name: str) -> bool:
        """
        :param furniture_name: The name, or a part of the name, of a piece of furniture.
        :return: Whether the robot has looked at furniture of that name.
        """
        return any(
            furniture.name.name == furniture_name
            or furniture_name in furniture.name.name
            for furniture in self.perceived_furniture
        )


# %% trigger conditions


@dataclass(kw_only=True)
class TriggerCondition(ABC):
    """
    One predicate of a task's independent trigger.
    """

    @abstractmethod
    def holds(self, *, context: TriggerContext) -> bool:
        """
        :param context: What the triggers read.
        :return: Whether the predicate holds.
        """


@dataclass(kw_only=True)
class Negation(TriggerCondition):
    """
    Another trigger condition does not hold.
    """

    condition: TriggerCondition
    """
    The condition that must not hold.
    """

    def holds(self, *, context: TriggerContext) -> bool:
        return not self.condition.holds(context=context)


@dataclass(kw_only=True)
class MealTime(TriggerCondition):
    """
    A time of day falls into one of the hours meals are eaten in.
    """

    time: datetime.datetime
    """
    The time of day.
    """

    meal_hours: tuple[int, ...]
    """
    The hours of the day meals are eaten in.
    """

    def holds(self, *, context: TriggerContext) -> bool:
        return self.time.hour in self.meal_hours


@dataclass(kw_only=True)
class HumanNear(TriggerCondition):
    """
    A human is close to the robot.
    """

    def holds(self, *, context: TriggerContext) -> bool:
        return human_near()


@dataclass(kw_only=True)
class FurnitureLookedAt(TriggerCondition):
    """
    The robot has looked at a piece of furniture at least once.
    """

    furniture_name: str
    """
    The name, or a part of the name, of the furniture.
    """

    def holds(self, *, context: TriggerContext) -> bool:
        return context.has_looked_at(furniture_name=self.furniture_name)


@dataclass(kw_only=True)
class ObjectSeenOnTable(TriggerCondition):
    """
    The latest perception shows an object standing on a table.
    """

    table: HasSupportingSurface
    """
    The table.
    """

    def holds(self, *, context: TriggerContext) -> bool:
        return not is_empty(
            self.table,
            context.latest_perception,
            context.belief.world,
            context.belief.surface_cache,
        )


@dataclass(kw_only=True)
class DishwasherExists(TriggerCondition):
    """
    The household has a dishwasher.
    """

    def holds(self, *, context: TriggerContext) -> bool:
        return context.dishwasher_exists
