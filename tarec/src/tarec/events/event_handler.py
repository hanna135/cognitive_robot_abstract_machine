# source for base: https://medium.com/@idelossantosruiz/events-in-python-e2b3cb76ac2d
from contextlib import contextmanager


from tarec.classes_and_methods.tasks import (
    SetTableTask,
    CleanTableTask,
    PutAwayObjectTask,
    LoadDishwasherTask,
    UnloadDishwasherTask,
    Belief,
    Task,
)
from tarec.classes_and_methods.triggers import TriggerContext
from cramph.context import StatechartContext
from semantic_digital_twin.exceptions import WorldEntityNotFoundError
from semantic_digital_twin.semantic_annotations.mixins import HasSupportingSurface
from semantic_digital_twin.semantic_annotations.semantic_annotations import Tableware
from krrood_spatial_math.spatial_types import Point3
from semantic_digital_twin.world import World
from semantic_digital_twin.world_description.world_entity import (
    Body,
    SemanticAnnotation,
)
from tarec.actions.predicate_mock import (
    reachable,
    misplaced,
    is_supported_by_surface_cached,
)
import datetime


class EventDispatcher:
    def __init__(self):
        self._listeners = []

        # ----- correct locations for items -----------------------------------------------------------------------------
        self.correct_location_tableware_dirty = None
        self.correct_location_tableware_clean = None
        self.correct_location_food = None
        self.correct_location_drinks = None
        self.correct_location_all_other_items = None

        self.dining_table = None
        self.dishwasher_exists = True

        # fixed so that both table tasks can be triggered in the demos
        self.set_table_time = datetime.datetime(
            year=2026, month=5, day=6, hour=9, minute=10
        )
        self.clean_table_time = datetime.datetime(
            year=2026, month=5, day=6, hour=11, minute=10
        )

        ##### replaces direct use of predicate functions for faster runtime ############################################
        self.perceived_objects = []
        """
        Objects detected via robot perception.
        """
        self.perceived_furniture = []

        self.reachable_objects = []
        """
        Objects detected via robot perception, that are reachable from one of the
        observe positions.
        """
        self.misplaced_objects = []
        """
        Objects that are at the wrong location, that are misplaced.
        """
        self.known_furniture = []
        """
        Furniture and walls existing in the world.
        """
        self.environment_boundaries: list[Point3] = []

        ################################################################################################################

        self.activated_tasks = []
        """
        All tasks that were triggered.
        """
        # self.used_by_tasks = []
        # """
        # objects that are used by a task
        # """ removed, only useful if tasks are chosen and executed

        ########## DEBUG ###############################################################################################
        self.locations = []
        self.trigger_nr = 0
        self.surface_annotation_cache = {}
        self.support_relation_cache = {}
        self.perceived_objects_changed = False

        self.add_listener(update_perceived_objects)
        self.add_listener(trigger_task)
        # self.add_listener(update_reachable_objects)

    def add_listener(self, listener) -> None:
        """
        Register a new listener.
        """
        self._listeners.append(listener)

    def remove_listener(self, listener) -> None:
        """
        Unregister an existing listener.
        """
        if listener in self._listeners:
            self._listeners.remove(listener)

    def current_belief(self, *, world: World) -> Belief:
        """
        :param world: The world the robot perceives.
        :return: What the robot knows about the world, sharing the dispatcher's lists
            and caches so it follows every later perception.
        """
        return Belief(
            world=world,
            perceived_objects=self.perceived_objects,
            reachable_objects=self.reachable_objects,
            misplaced_objects=self.misplaced_objects,
            surface_cache=self.surface_annotation_cache,
            support_cache=self.support_relation_cache,
        )

    def trigger_context(
        self, *, world: World, latest_perception: list[SemanticAnnotation]
    ) -> TriggerContext:
        """
        :param world: The world the robot perceives.
        :param latest_perception: The objects the perception that just arrived shows.
        :return: What the triggers of the tasks read for this perception.
        """
        return TriggerContext(
            belief=self.current_belief(world=world),
            latest_perception=latest_perception,
            perceived_furniture=self.perceived_furniture,
            dining_table=self.dining_table,
            dishwasher_exists=self.dishwasher_exists,
            set_table_time=self.set_table_time,
            clean_table_time=self.clean_table_time,
        )

    def activate_task(self, *, task: Task) -> None:
        """
        Add a triggered task to the activated tasks, unless a task of the same name is
        already active.

        :param task: The triggered task.
        """
        if any(active.name == task.name for active in self.activated_tasks):
            return
        self.activated_tasks.append(task)

    def trigger_event(
        self, event_data: list[Body], world: World, context: StatechartContext
    ) -> None:
        """
        Fire the event, passing event_data to every listener.
        """
        sem_annotations = []
        for data in event_data:
            if not data in self.known_furniture:
                try:
                    annotation = world.get_semantic_annotation_by_name(data.name)
                    sem_annotations.append(annotation)
                except WorldEntityNotFoundError:
                    print(f"Couldn't find Semantic Annotation for {data.name}")
            else:
                self.perceived_furniture.append(data)

        for listener in self._listeners:
            listener(self, sem_annotations, world, context)


# Usage example
def update_perceived_objects(
    handler: EventDispatcher,
    data: list[SemanticAnnotation],
    world: World,
    context: StatechartContext,
) -> None:
    is_none = []
    if (handler.correct_location_drinks is None) or not isinstance(
        handler.correct_location_drinks, HasSupportingSurface
    ):
        is_none.append("handler.correct_location_drinks")
    if (handler.correct_location_food is None) or not isinstance(
        handler.correct_location_food, HasSupportingSurface
    ):
        is_none.append("handler.correct_location_food")
    if (handler.correct_location_tableware_dirty is None) or not isinstance(
        handler.correct_location_tableware_dirty, HasSupportingSurface
    ):
        is_none.append("handler.correct_location_tableware_dirty")
    if (handler.correct_location_tableware_clean is None) or not isinstance(
        handler.correct_location_tableware_clean, HasSupportingSurface
    ):
        is_none.append("handler.correct_location_tableware_clean")
    if (handler.correct_location_all_other_items is None) or not isinstance(
        handler.correct_location_all_other_items, HasSupportingSurface
    ):
        is_none.append("handler.correct_location_all_other_items")
    if (handler.dining_table is None) or not isinstance(
        handler.dining_table, HasSupportingSurface
    ):
        is_none.append("handler.dining_table")
    if handler.environment_boundaries is []:
        raise Exception(
            "No environment coordinate boundaries set. Please input list of corner points."
        )

    if is_none:
        raise Exception(f"{is_none} is not set or is not a supporting surface.")
    print(world.root)
    print("#" * 110 + "\n" + "#" * 110)
    print(f"NEW UPDATE No. {handler.trigger_nr}\n \n")
    handler.trigger_nr += 1
    new_objects = 0

    for obj in data:
        if obj not in handler.perceived_objects:  # furniture already filtered out
            new_objects += 1

            handler.perceived_objects.append(obj)

            if (
                isinstance(obj, Tableware)
                and handler.dishwasher_exists
                and is_supported_by_surface_cached(
                    obj,
                    world.get_semantic_annotation_by_name("dishwasher_rack"),
                    handler.support_relation_cache,
                )
            ):
                obj.clean = True
            elif isinstance(obj, Tableware):
                obj.clean = False

            out_misplaced = misplaced(
                obj,
                world,
                handler.correct_location_tableware_dirty,
                handler.correct_location_tableware_clean,
                handler.correct_location_food,
                handler.correct_location_drinks,
                handler.correct_location_all_other_items,
                handler.surface_annotation_cache,
                handler.support_relation_cache,
            )

            is_reachable = reachable(obj, context, handler.environment_boundaries)

            if is_reachable:
                handler.reachable_objects.append(obj)

            if out_misplaced[0]:
                handler.misplaced_objects.append(obj)

            handler.locations.append([obj, out_misplaced[1]])
    handler.perceived_objects_changed = new_objects > 0
    print_perceived_objects(handler)


def trigger_task(
    handler: EventDispatcher,
    data: list[SemanticAnnotation],
    world: World,
    context: StatechartContext,
) -> None:
    """
    Activate every task whose trigger the perception that just arrived satisfies.
    """
    trigger_context = handler.trigger_context(world=world, latest_perception=data)
    for task_type in (
        SetTableTask,
        CleanTableTask,
        PutAwayObjectTask,
        LoadDishwasherTask,
        UnloadDishwasherTask,
    ):
        for task in task_type.triggered_tasks(context=trigger_context):
            handler.activate_task(task=task)

    print_tasks(handler)


def print_tasks(handler: EventDispatcher) -> None:
    print("\n \n")
    print("ACTIVE TASKS")
    print("-" * 110)

    header = (
        f"{'Name':<60} | {'Feasibility':<15} | {'Score':<10} | {'Normalized Score':<18}"
    )
    print(header)
    print("-" * 110)

    for task in handler.activated_tasks:
        name = task.name
        feasibility = task.calculate_feasibility()
        score = task.reward * feasibility
        if task.duration == 0:
            norm_score = 0
        else:
            norm_score = score / task.duration

        line = (
            f"{name:<60} | {feasibility:<15.3f} | {score:<10.3f} | {norm_score:<18.3f}"
        )
        print(line)


def print_perceived_objects(handler: EventDispatcher) -> None:
    print("PERCEIVED OBJECTS")
    print("-" * 110)
    print(
        f"{'Name':<35} | "
        f"{'Reachable':<10} | "
        f"{'Misplaced':<10} | "
        f"{'Belongs at Location':<30} "
    )
    print("-" * 110)

    for obj in handler.perceived_objects:
        is_reachable = False
        is_misplaced = False
        location = None

        if obj in handler.reachable_objects:
            is_reachable = True
        if obj in handler.misplaced_objects:
            is_misplaced = True
        for loc in handler.locations:
            if loc[0] == obj:
                location = loc[1].name.name

        print(
            f"{obj.name.name:<35} | "
            f"{'YES' if is_reachable else 'NO':<10} | "
            f"{'YES' if is_misplaced else 'NO':<10} | "
            f"{str(location):<30} "
        )
