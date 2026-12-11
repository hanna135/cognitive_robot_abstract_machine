"""
The household tasks the robot detects, scored as the theoretical model of the thesis
defines: a task's feasibility is the weighted share of its preconditions and constraints
that hold in the robot's belief, its score is the feasibility times its reward, and its
normalized score is the score per second of its expected duration.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from typing_extensions import Self, TYPE_CHECKING

from krrood.patterns.classproperty import classproperty
from semantic_digital_twin.semantic_annotations.semantic_annotations import (
    Banana,
    Bowl,
    Bread,
    Cup,
    Cutlery,
    DishwasherTab,
    Knife,
    Milk,
    Plate,
    Spoon,
)
from tarec.actions.predicate_mock import (
    is_supported_by_surface_cached,
    semantic_annotations_on_surface_cached,
)
from tarec.classes_and_methods.triggers import (
    DishwasherExists,
    FurnitureLookedAt,
    HumanNear,
    MealTime,
    Negation,
    ObjectSeenOnTable,
    TriggerCondition,
    TriggerContext,
)

if TYPE_CHECKING:
    from semantic_digital_twin.semantic_annotations.mixins import HasSupportingSurface
    from semantic_digital_twin.world import World
    from semantic_digital_twin.world_description.world_entity import (
        SemanticAnnotation,
    )


# %% belief


@dataclass(kw_only=True)
class Belief:
    """
    What the robot knows about the world, which is the world state the tasks are scored
    in.

    The lists are shared with whoever perceives, so a task always reads the latest
    belief.
    """

    world: World
    """
    The world the robot acts in.
    """

    perceived_objects: list[SemanticAnnotation]
    """
    The objects the robot has perceived.
    """

    reachable_objects: list[SemanticAnnotation]
    """
    The perceived objects the robot can reach.
    """

    misplaced_objects: list[SemanticAnnotation]
    """
    The perceived objects that are not where they belong.
    """

    surface_cache: dict[str, list[SemanticAnnotation]]
    """
    The objects found on each supporting surface, by the surface's name.
    """

    support_cache: dict[tuple[str, str], bool]
    """
    Whether an object is supported by a surface, by the names of the two.
    """

    def is_perceived(self, *, annotation: SemanticAnnotation) -> bool:
        """
        :param annotation: An object.
        :return: Whether the robot has perceived it.
        """
        return annotation in self.perceived_objects

    def is_reachable(self, *, annotation: SemanticAnnotation) -> bool:
        """
        :param annotation: An object.
        :return: Whether the robot has perceived it and can reach it.
        """
        return annotation in self.reachable_objects

    def perceived_instances(
        self, *, annotation_type: type[SemanticAnnotation]
    ) -> list[SemanticAnnotation]:
        """
        :param annotation_type: A kind of object.
        :return: The perceived objects of that kind, in the order they were perceived.
        """
        return [
            annotation
            for annotation in self.perceived_objects
            if isinstance(annotation, annotation_type)
        ]

    def perceived_objects_on_surface(
        self, *, surface: HasSupportingSurface
    ) -> list[SemanticAnnotation]:
        """
        :param surface: A supporting surface.
        :return: The perceived objects standing on it, each once.
        """
        objects_on_surface = semantic_annotations_on_surface_cached(
            surface, self.world, self.surface_cache
        )
        return list(
            dict.fromkeys(
                annotation
                for annotation in objects_on_surface
                if self.is_perceived(annotation=annotation)
            )
        )

    def is_supported_by(
        self, *, annotation: SemanticAnnotation, surface: HasSupportingSurface
    ) -> bool:
        """
        :param annotation: An object.
        :param surface: A supporting surface.
        :return: Whether the object rests on the surface.
        """
        return is_supported_by_surface_cached(annotation, surface, self.support_cache)


# %% conditions


@dataclass(kw_only=True)
class WeightedCondition(ABC):
    """
    A precondition or constraint of a task together with how much it counts towards the
    task's feasibility.
    """

    weight: float
    """
    The importance of the condition, relative to the other conditions of the task.
    """

    @abstractmethod
    def holds(self, *, belief: Belief) -> bool:
        """
        :param belief: What the robot knows about the world.
        :return: Whether the condition holds in that belief.
        """


@dataclass(kw_only=True)
class ObjectPerceived(WeightedCondition):
    """
    A required object has been perceived.
    """

    annotation: SemanticAnnotation
    """
    The required object.
    """

    def holds(self, *, belief: Belief) -> bool:
        return belief.is_perceived(annotation=self.annotation)


@dataclass(kw_only=True)
class ObjectReachable(WeightedCondition):
    """
    A required object can be reached.
    """

    annotation: SemanticAnnotation
    """
    The required object.
    """

    def holds(self, *, belief: Belief) -> bool:
        return belief.is_reachable(annotation=self.annotation)


@dataclass(kw_only=True)
class KindPerceived(WeightedCondition):
    """
    An object of a required kind has been perceived.
    """

    annotation_type: type[SemanticAnnotation]
    """
    The required kind of object.
    """

    def holds(self, *, belief: Belief) -> bool:
        return bool(belief.perceived_instances(annotation_type=self.annotation_type))


@dataclass(kw_only=True)
class KindReachable(WeightedCondition):
    """
    The first perceived object of a required kind can be reached.
    """

    annotation_type: type[SemanticAnnotation]
    """
    The required kind of object.
    """

    def holds(self, *, belief: Belief) -> bool:
        instances = belief.perceived_instances(annotation_type=self.annotation_type)
        if not instances:
            return False
        return belief.is_reachable(annotation=instances[0])


@dataclass(kw_only=True)
class TableIsEmpty(WeightedCondition):
    """
    No perceived object stands on a table.
    """

    table: HasSupportingSurface
    """
    The table.
    """

    def holds(self, *, belief: Belief) -> bool:
        return not belief.perceived_objects_on_surface(surface=self.table)


@dataclass(kw_only=True)
class DishwasherIsEmpty(WeightedCondition):
    """
    No perceived object rests in the dishwasher rack.
    """

    dishwasher_rack: HasSupportingSurface
    """
    The rack of the dishwasher.
    """

    def holds(self, *, belief: Belief) -> bool:
        return not any(
            belief.is_supported_by(annotation=annotation, surface=self.dishwasher_rack)
            for annotation in belief.perceived_objects
        )


# %% scoring model


@dataclass(kw_only=True)
class RulebookPoints:
    """
    The points of the RoboCup@Home Pick and Place Challenge the rewards are made of.
    """

    per_object: float = 200
    """
    Recognizing, picking up on the first attempt and placing one object.
    """

    per_cutlery: float = 50
    """
    The bonus for transporting one piece of cutlery to or from a table.
    """

    per_plate: float = 100
    """
    The bonus for transporting one plate to or from a table.
    """

    navigating_to_table: float = 15
    """
    Navigating to the table, awarded once per table task.
    """

    per_dishwasher_object: float = 70
    """
    The bonus for placing one object into, or taking it out of, the dishwasher.
    """

    picking_dishwasher_tab: float = 100
    """
    Picking up the dishwasher tab.
    """

    inserting_dishwasher_tab: float = 160
    """
    Putting the dishwasher tab into its slot.
    """

    handling_dishwasher_rack: float = 100
    """
    Pulling out and pushing in the dishwasher rack.
    """

    handling_dishwasher_door: float = 200
    """
    Opening and closing the dishwasher door.
    """


@dataclass(kw_only=True)
class DurationEstimate:
    """
    The time, in seconds, the steps of a task are expected to take.
    """

    per_object: float = 30
    """
    Transporting one object.
    """

    per_dishwasher_operation: float = 60
    """
    Closing the dishwasher.
    """


@dataclass(kw_only=True)
class FeasibilityWeights:
    """
    The importance weights of the preconditions and constraints.
    """

    object_perceived: float = 1
    """
    A required object has been perceived.
    """

    object_reachable: float = 0.5
    """
    A required object can be reached.
    """

    table_empty: float = 3
    """
    The table to set is empty.
    """

    dishwasher_empty: float = 3
    """
    The dishwasher to load is empty.
    """

    dishwasher_tab_perceived: float = 2
    """
    A dishwasher tab has been perceived.
    """

    dishwasher_tab_reachable: float = 0.5
    """
    The dishwasher tab can be reached.
    """


@dataclass(kw_only=True)
class ScoringModel:
    """
    The points, durations and weights a task is scored with.
    """

    points: RulebookPoints = field(default_factory=RulebookPoints)
    """
    The points the rewards are made of.
    """

    durations: DurationEstimate = field(default_factory=DurationEstimate)
    """
    The time the steps of a task take.
    """

    weights: FeasibilityWeights = field(default_factory=FeasibilityWeights)
    """
    The weights of the preconditions and constraints.
    """


# %% task


@dataclass(kw_only=True)
class Task(ABC):
    """
    A household task the robot detected, scored in the robot's current belief.
    """

    belief: Belief
    """
    What the robot knows about the world.
    """

    scoring_model: ScoringModel = field(default_factory=ScoringModel)
    """
    The points, durations and weights the task is scored with.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """
        :return: The name that identifies the task among the detected tasks.
        """

    @property
    @abstractmethod
    def required_objects(
        self,
    ) -> list[SemanticAnnotation] | list[type[SemanticAnnotation]]:
        """
        :return: The objects the task needs, or the kinds of object it needs one of
            each.
        """

    @abstractmethod
    def precondition(self) -> list[WeightedCondition]:
        """
        :return: The preconditions of the task.
        """

    @abstractmethod
    def constraints(self) -> list[WeightedCondition]:
        """
        :return: The constraints on executing the task.
        """

    @property
    @abstractmethod
    def reward(self) -> float:
        """
        :return: The points the task is worth when it is fully feasible.
        """

    @property
    @abstractmethod
    def duration(self) -> float:
        """
        :return: The time, in seconds, the task is expected to take.
        """

    @classmethod
    @abstractmethod
    def independent_trigger(cls, *, context: TriggerContext) -> list[TriggerCondition]:
        """
        :param context: What the triggers read.
        :return: The predicates of the trigger that refer to no particular object.
        """

    @classmethod
    @abstractmethod
    def object_triggered_tasks(cls, *, context: TriggerContext) -> list[Self]:
        """
        :param context: What the triggers read.
        :return: A task for every binding of objects that satisfies the object type
            specific part of the trigger.
        """

    @classmethod
    def triggered_tasks(cls, *, context: TriggerContext) -> list[Self]:
        """
        :param context: What the triggers read.
        :return: The tasks of this kind the context activates: none unless every
            condition of the independent trigger holds, otherwise the object triggered
            ones.
        """
        if not all(
            condition.holds(context=context)
            for condition in cls.independent_trigger(context=context)
        ):
            return []
        return cls.object_triggered_tasks(context=context)

    def calculate_feasibility(self) -> float:
        """
        :return: The weighted share of the preconditions and constraints that hold,
            and *0* for a task without any.
        """
        conditions = [*self.precondition(), *self.constraints()]
        total_weight = sum(condition.weight for condition in conditions)
        if total_weight == 0:
            return 0.0
        satisfied_weight = sum(
            condition.weight
            for condition in conditions
            if condition.holds(belief=self.belief)
        )
        return satisfied_weight / total_weight

    def calculate_current_score(self) -> float:
        """
        :return: The reward weighted with the feasibility.
        """
        return self.reward * self.calculate_feasibility()

    def calculate_current_score_normalized(self) -> float:
        """
        :return: The current score per second of the expected duration.
        """
        return self.calculate_current_score() / self.duration


@dataclass(kw_only=True)
class ObjectTask(Task, ABC):
    """
    A task that needs particular objects, each of which has to be perceived and
    reachable.
    """

    @property
    @abstractmethod
    def required_objects(self) -> list[SemanticAnnotation]: ...

    def required_objects_perceived(self) -> list[WeightedCondition]:
        """
        :return: For each required object, that it has been perceived.
        """
        return [
            ObjectPerceived(
                annotation=annotation,
                weight=self.scoring_model.weights.object_perceived,
            )
            for annotation in self.required_objects
        ]

    def constraints(self) -> list[WeightedCondition]:
        return [
            ObjectReachable(
                annotation=annotation,
                weight=self.scoring_model.weights.object_reachable,
            )
            for annotation in self.required_objects
        ]


# %% put away object


@dataclass(kw_only=True)
class PutAwayObjectTask(ObjectTask):
    """
    Bring a misplaced object to where it belongs.
    """

    misplaced_object: SemanticAnnotation
    """
    The object to put away.
    """

    @classmethod
    def independent_trigger(cls, *, context: TriggerContext) -> list[TriggerCondition]:
        return []

    @classmethod
    def object_triggered_tasks(cls, *, context: TriggerContext) -> list[Self]:
        """
        :return: A task for every misplaced object.
        """
        return [
            cls(belief=context.belief, misplaced_object=misplaced_object)
            for misplaced_object in context.belief.misplaced_objects
        ]

    @property
    def name(self) -> str:
        return f"put_away_object_task_{self.misplaced_object.name.name}"

    @property
    def required_objects(self) -> list[SemanticAnnotation]:
        return [self.misplaced_object]

    def precondition(self) -> list[WeightedCondition]:
        return self.required_objects_perceived()

    @property
    def reward(self) -> float:
        return self.scoring_model.points.per_object

    @property
    def duration(self) -> float:
        return self.scoring_model.durations.per_object


# %% table tasks


@dataclass(kw_only=True)
class TableTask(Task, ABC):
    """
    A task that transports objects to or from a table.
    """

    table: HasSupportingSurface
    """
    The table.
    """

    @classproperty
    def meal_hours(cls) -> tuple[int, ...]:
        """
        :return: The hours of the day meals are eaten in.
        """
        return 9, 13, 19

    @classmethod
    def object_triggered_tasks(cls, *, context: TriggerContext) -> list[Self]:
        """
        :return: The task for the dining table.
        """
        return [cls(belief=context.belief, table=context.dining_table)]

    def table_reward(self, *, objects: int, cutlery: int, plates: int) -> float:
        """
        :param objects: How many objects the task transports.
        :param cutlery: How many of them are cutlery.
        :param plates: How many of them are plates.
        :return: The points for transporting them and navigating to the table.
        """
        points = self.scoring_model.points
        return (
            objects * points.per_object
            + cutlery * points.per_cutlery
            + plates * points.per_plate
            + points.navigating_to_table
        )


@dataclass(kw_only=True)
class SetTableTask(TableTask):
    """
    Set a table for breakfast with one object of each kind breakfast needs.
    """

    @classproperty
    def required_kinds(cls) -> list[type[SemanticAnnotation]]:
        """
        :return: The kinds of object a set table has one of each.
        """
        return [Bowl, Plate, Spoon, Knife, Cup, Milk, Banana, Bread]

    @classmethod
    def independent_trigger(cls, *, context: TriggerContext) -> list[TriggerCondition]:
        """
        :return: That it is meal time, no human is near and the robot has looked at the
            dining table.
        """
        return [
            MealTime(time=context.set_table_time, meal_hours=cls.meal_hours),
            Negation(condition=HumanNear()),
            FurnitureLookedAt(furniture_name=context.dining_table.name.name),
        ]

    @property
    def name(self) -> str:
        return f"set_table_task_{self.table.name.name}"

    @property
    def required_objects(self) -> list[type[SemanticAnnotation]]:
        return self.required_kinds

    def precondition(self) -> list[WeightedCondition]:
        weights = self.scoring_model.weights
        return [
            TableIsEmpty(table=self.table, weight=weights.table_empty),
            *(
                KindPerceived(annotation_type=kind, weight=weights.object_perceived)
                for kind in self.required_kinds
            ),
        ]

    def constraints(self) -> list[WeightedCondition]:
        return [
            KindReachable(
                annotation_type=kind,
                weight=self.scoring_model.weights.object_reachable,
            )
            for kind in self.required_kinds
        ]

    @property
    def reward(self) -> float:
        return self.table_reward(
            objects=len(self.required_kinds),
            cutlery=sum(issubclass(kind, Cutlery) for kind in self.required_kinds),
            plates=sum(issubclass(kind, Plate) for kind in self.required_kinds),
        )

    @property
    def duration(self) -> float:
        """
        Only the kinds of which an object has been found are transported, so only they
        take time.
        """
        found_kinds = sum(
            bool(self.belief.perceived_instances(annotation_type=kind))
            for kind in self.required_kinds
        )
        return found_kinds * self.scoring_model.durations.per_object


@dataclass(kw_only=True)
class CleanTableTask(TableTask, ObjectTask):
    """
    Clear a table of every perceived object on it.
    """

    @classmethod
    def independent_trigger(cls, *, context: TriggerContext) -> list[TriggerCondition]:
        """
        :return: That it is not meal time, no human is near, the latest perception
            shows an object on the dining table and the robot has looked at the table.
        """
        return [
            Negation(
                condition=MealTime(
                    time=context.clean_table_time, meal_hours=cls.meal_hours
                )
            ),
            Negation(condition=HumanNear()),
            ObjectSeenOnTable(table=context.dining_table),
            FurnitureLookedAt(furniture_name=context.dining_table.name.name),
        ]

    @property
    def name(self) -> str:
        return f"clean_table_task_{self.table.name.name}"

    @property
    def required_objects(self) -> list[SemanticAnnotation]:
        return self.belief.perceived_objects_on_surface(surface=self.table)

    def precondition(self) -> list[WeightedCondition]:
        return self.required_objects_perceived()

    @property
    def reward(self) -> float:
        required_objects = self.required_objects
        return self.table_reward(
            objects=len(required_objects),
            cutlery=sum(isinstance(obj, Cutlery) for obj in required_objects),
            plates=sum(isinstance(obj, Plate) for obj in required_objects),
        )

    @property
    def duration(self) -> float:
        return len(self.required_objects) * self.scoring_model.durations.per_object


# %% dishwasher tasks


@dataclass(kw_only=True)
class DishwasherTask(ObjectTask, ABC):
    """
    A task that moves dishes into or out of the dishwasher.
    """

    dishwasher_rack: HasSupportingSurface
    """
    The rack of the dishwasher.
    """

    @classproperty
    def dish_kinds(cls) -> tuple[type[SemanticAnnotation], ...]:
        """
        :return: The kinds of object that go into the dishwasher.
        """
        return Cutlery, Plate, Bowl, Cup

    @classproperty
    def dishwasher_rack_name(cls) -> str:
        """
        :return: The name of the dishwasher rack's annotation in the world.
        """
        return "dishwasher_rack"

    @classmethod
    def independent_trigger(cls, *, context: TriggerContext) -> list[TriggerCondition]:
        """
        :return: That no human is near, the household has a dishwasher and the robot
            has looked at its rack.
        """
        return [
            Negation(condition=HumanNear()),
            DishwasherExists(),
            FurnitureLookedAt(furniture_name=cls.dishwasher_rack_name),
        ]

    @classmethod
    def object_triggered_tasks(cls, *, context: TriggerContext) -> list[Self]:
        """
        :return: The task for the dishwasher, if it requires at least one dish.
        """
        task = cls(
            belief=context.belief,
            dishwasher_rack=context.belief.world.get_semantic_annotation_by_name(
                cls.dishwasher_rack_name
            ),
        )
        if not task.required_objects:
            return []
        return [task]

    def dishes_reward(self) -> float:
        """
        :return: The points for moving every required dish and handling the rack and
            the door.
        """
        points = self.scoring_model.points
        return (
            len(self.required_objects)
            * (points.per_object + points.per_dishwasher_object)
            + points.handling_dishwasher_rack
            + points.handling_dishwasher_door
        )

    @property
    def duration(self) -> float:
        durations = self.scoring_model.durations
        return (
            len(self.required_objects) * durations.per_object
            + durations.per_dishwasher_operation
        )


@dataclass(kw_only=True)
class LoadDishwasherTask(DishwasherTask):
    """
    Load the perceived dishes into the dishwasher and insert a dishwasher tab.
    """

    @property
    def name(self) -> str:
        return "load_dishwasher_task"

    @property
    def required_objects(self) -> list[SemanticAnnotation]:
        """
        :return: The perceived dishes that are where they belong.
        """
        return [
            annotation
            for annotation in self.belief.perceived_objects
            if isinstance(annotation, self.dish_kinds)
            and annotation not in self.belief.misplaced_objects
        ]

    def precondition(self) -> list[WeightedCondition]:
        weights = self.scoring_model.weights
        return [
            DishwasherIsEmpty(
                dishwasher_rack=self.dishwasher_rack, weight=weights.dishwasher_empty
            ),
            KindPerceived(
                annotation_type=DishwasherTab, weight=weights.dishwasher_tab_perceived
            ),
            *self.required_objects_perceived(),
        ]

    def constraints(self) -> list[WeightedCondition]:
        return [
            *super().constraints(),
            KindReachable(
                annotation_type=DishwasherTab,
                weight=self.scoring_model.weights.dishwasher_tab_reachable,
            ),
        ]

    @property
    def reward(self) -> float:
        points = self.scoring_model.points
        return (
            self.dishes_reward()
            + points.picking_dishwasher_tab
            + points.inserting_dishwasher_tab
        )


@dataclass(kw_only=True)
class UnloadDishwasherTask(DishwasherTask):
    """
    Take the perceived dishes out of the dishwasher.
    """

    @property
    def name(self) -> str:
        return "unload_dishwasher_task"

    @property
    def required_objects(self) -> list[SemanticAnnotation]:
        """
        :return: The perceived dishes in the dishwasher rack.
        """
        return [
            annotation
            for annotation in self.belief.perceived_objects
            if isinstance(annotation, self.dish_kinds)
            and self.belief.is_supported_by(
                annotation=annotation, surface=self.dishwasher_rack
            )
        ]

    def precondition(self) -> list[WeightedCondition]:
        return self.required_objects_perceived()

    @property
    def reward(self) -> float:
        return self.dishes_reward()
