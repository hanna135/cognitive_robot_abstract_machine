"""
What a run of a move-and-perceive demo leaves behind, in a form tests can compare.
"""

from __future__ import annotations

from dataclasses import dataclass

from typing_extensions import Any, Callable, TYPE_CHECKING

from krrood_spatial_math.spatial_types import Pose

if TYPE_CHECKING:
    from tarec.classes_and_methods.tasks import Task
    from tarec.events.event_handler import EventDispatcher
    from semantic_digital_twin.world import World
    from semantic_digital_twin.world_description.world_entity import (
        SemanticAnnotation,
    )


# %% observed tasks


@dataclass(kw_only=True)
class ObservedTask:
    """
    The scoring-relevant state of one task the demo activated.
    """

    name: str
    """
    The name the dispatcher gave the task, which identifies it among the activated tasks.
    """

    task_type: type[Task]
    """
    The class of the task.
    """

    required_object_names: set[str]
    """
    The names of the annotations the task needs, or, for a task that names the kinds of
    object it needs instead, the names of those classes.
    """

    feasibility: float
    """
    How executable the task is in the robot's belief at the end of the run.
    """

    reward: float
    """
    The points the task is worth when it is fully feasible.
    """

    duration: float
    """
    The expected time, in seconds, the task takes.
    """

    @classmethod
    def from_task(cls, *, task: Task) -> ObservedTask:
        """
        :param task: An activated task at the end of a run.
        :return: The observation of that task.
        """
        return cls(
            name=task.name,
            task_type=type(task),
            required_object_names={
                cls.required_object_name(required_object=required_object)
                for required_object in task.required_objects
            },
            feasibility=task.calculate_feasibility(),
            reward=task.reward,
            duration=task.duration,
        )

    @staticmethod
    def required_object_name(
        *, required_object: SemanticAnnotation | type[SemanticAnnotation]
    ) -> str:
        """
        :param required_object: An annotation a task needs, or the class of one.
        :return: The name of the annotation, or of the class.
        """
        if isinstance(required_object, type):
            return required_object.__name__
        return required_object.name.name


# %% observed runs


@dataclass(kw_only=True)
class ObservedDemoRun:
    """
    What the dispatcher of a demo believed and which tasks it activated, at the end of
    the run.
    """

    perceived_object_names: set[str]
    """
    The names of the objects the robot perceived.
    """

    reachable_object_names: set[str]
    """
    The names of the perceived objects the robot can reach.
    """

    misplaced_object_names: set[str]
    """
    The names of the perceived objects that are not where they belong.
    """

    tasks: dict[str, ObservedTask]
    """
    The activated tasks, by name.
    """

    robot_world_comparison: list[list[float | None]]
    """
    Per task the fully informed dispatcher activates, the robot's feasibility, score and
    normalized score as a fraction of the fully informed ones; *None* where the robot
    missed the task.
    """

    @classmethod
    def from_dispatcher(
        cls,
        *,
        dispatcher: EventDispatcher,
        robot_world_comparison: list[list[float | None]],
    ) -> ObservedDemoRun:
        """
        :param dispatcher: The dispatcher of the demo at the end of its run.
        :param robot_world_comparison: The comparison the demo returned.
        :return: The observation of the run.
        """
        return cls(
            perceived_object_names={
                annotation.name.name for annotation in dispatcher.perceived_objects
            },
            reachable_object_names={
                annotation.name.name for annotation in dispatcher.reachable_objects
            },
            misplaced_object_names={
                annotation.name.name for annotation in dispatcher.misplaced_objects
            },
            tasks={
                task.name: ObservedTask.from_task(task=task)
                for task in dispatcher.activated_tasks
            },
            robot_world_comparison=robot_world_comparison,
        )


# %% demo cases


@dataclass(kw_only=True)
class DemoCase:
    """
    A move-and-perceive demo, the object placement it is run with and what it is expected
    to produce.
    """

    demo_module_name: str
    """
    The dotted name of the module whose ``main`` runs the demo.
    """

    object_locations: list[Pose]
    """
    Where the demo places its objects, in the order the demo creates them.
    """

    expected_run: ObservedDemoRun
    """
    What the run is expected to leave behind.
    """

    expected_feasibility_summary: dict[str, float] | None = None
    """
    The feasibility per task kind the demo returns, for a demo that returns one.
    """


# %% recording the dispatcher


@dataclass(kw_only=True)
class DispatcherRecorder:
    """
    Stands in for a demo's world setup and keeps the dispatcher the setup created.
    """

    set_up_world: Callable[..., tuple[World, EventDispatcher]]
    """
    The world setup of the demo.
    """

    dispatcher: EventDispatcher | None = None
    """
    The dispatcher of the last world set up, once one is.
    """

    def set_up_world_and_keep_dispatcher(
        self, **setup_arguments: Any
    ) -> tuple[World, EventDispatcher]:
        """
        :param setup_arguments: The arguments the demo passes to its world setup.
        :return: The world and dispatcher the world setup created.
        """
        world, self.dispatcher = self.set_up_world(**setup_arguments)
        return world, self.dispatcher
