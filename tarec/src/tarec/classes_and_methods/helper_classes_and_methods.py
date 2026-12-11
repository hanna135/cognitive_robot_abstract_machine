from tarec.coraplex_resources import CoraplexResourceDirectory
from contextlib import contextmanager
from dataclasses import dataclass
from enum import Enum

from typing_extensions import List

from tarec.classes_and_methods.tasks import Task
from tarec.events.event_handler import EventDispatcher, print_perceived_objects
from coraplex.plans.executors import KinematicallySimulatedPlanExecutor
from cramph.composites import Sequence
from cramph.context import StatechartContext
from cramph.node import StatechartNode
from cramph.statechart import Statechart
from semantic_digital_twin.adapters.mesh import STLParser
from semantic_digital_twin.exceptions import WorldEntityNotFoundError
from semantic_digital_twin.semantic_annotations.mixins import HasSupportingSurface
from semantic_digital_twin.semantic_annotations.semantic_annotations import (
    Table,
    SideTable,
    Wardrobe,
    Sofa,
    Cup,
    ShelfLayer,
)
from krrood_spatial_math.spatial_types import Pose
from semantic_digital_twin.world import World
from semantic_digital_twin.world_description.world_entity import Body


class Environment(Enum):
    SuturoApartmentLab = 1
    Pr2ApartmentLab = 2
    TestBed = 3


@dataclass
class Plan:
    """
    Actions performed one after the other in a kinematic simulation of the world of a
    context.
    """

    actions: list[StatechartNode]
    context: StatechartContext

    def perform(self) -> None:
        context = StatechartContext.with_extensions(
            world=self.context.world, extensions=list(self.context.extensions.values())
        )
        statechart = Statechart(context=context)
        statechart.add_node(node=Sequence(nodes=self.actions))
        executor = KinematicallySimulatedPlanExecutor(context=context)
        executor.compile(statechart=statechart)
        executor.execute()


# -- METHODS ------------------------------------------------------------------------------------------------------------


def sort_tasks(tasks: List[Task], duration: float) -> list[Task]:
    """
    Returns optimal order of tasks to execute if robot has duration amount of time.
    """
    list_sort = []
    for task in tasks:
        list_sort = sorted_inserting(list_sort, task)

    list_return = []
    for task in list_sort:
        if duration > task.duration:
            list_return.append(task)
            duration = duration - task.duration

    return list_return


def print_sorted_task_list(tasks: List[Task], duration: float) -> None:
    print(f"OPTIMAL TASK ORDER FOR {duration / 60} minutes")
    print("-" * 120)

    header = f"{'Name':<60} | {'Feasibility':<15} | {'Score':<10} | {'Normalized Score':<18} | {'Duration':<10}"
    print(header)
    print("-" * 120)

    total_score = 0
    for task in tasks:
        name = task.name
        feasibility = task.calculate_feasibility()
        score = task.reward * feasibility
        norm_score = score / task.duration
        duration = task.duration
        total_score += score

        line = f"{name:<60} | {feasibility:<15.3f} | {score:<10.3f} | {norm_score:<18.3f} | {duration / 60:<10.3f}"
        print(line)

    print("-" * 120)
    print("TOTAL SCORE: ", total_score)


def sorted_inserting(sorted_list: List[Task], elem: Task) -> List[Task]:
    new_list = []
    found = False
    if not sorted_list:
        new_list.append(elem)
        return new_list

    for i in range(len(sorted_list)):
        if (
            sorted_list[i].calculate_current_score_normalized()
            > elem.calculate_current_score_normalized()
        ) or found:
            new_list.append(sorted_list[i])
        else:
            new_list.append(elem)
            new_list.append(sorted_list[i])
            found = True

    if not found:
        new_list.append(elem)
    return new_list


def timed_parse_stl(label: str, filename: str) -> World:
    return STLParser(str(CoraplexResourceDirectory.OBJECTS / filename)).create_world()


def timed_plan(label: str, action, context: StatechartContext) -> Plan | None:
    return Plan(actions=[action], context=context)


def debug_task_list_for_demo(dispatcher: EventDispatcher) -> None:
    """
    Print each activated task with its required objects and whether each of its
    preconditions and constraints holds.
    """
    print("\n \n", "DEBUG")

    for task in dispatcher.activated_tasks:
        print("." * 110)
        print(task.name)
        print(task.required_objects)
        print(
            [condition.holds(belief=task.belief) for condition in task.precondition()]
        )
        print([condition.holds(belief=task.belief) for condition in task.constraints()])


def create_annotations_for_bodies_sage10k(world: World) -> None:
    bodies = world.bodies
    with world.modify_world():
        for bod in bodies:
            if body_name_contains_keyword(bod, "table"):
                world.add_semantic_annotation(Table(root=bod, name=bod.name))
            elif body_name_contains_keyword(bod, "sideboard"):
                world.add_semantic_annotation(SideTable(root=bod, name=bod.name))
            elif body_name_contains_keyword(bod, "coatstand"):
                world.add_semantic_annotation(Wardrobe(root=bod, name=bod.name))
            elif (
                body_name_contains_keyword(bod, "chair")
                | body_name_contains_keyword(bod, "seat")
                | body_name_contains_keyword(bod, "pouf")
            ):
                world.add_semantic_annotation(Sofa(root=bod, name=bod.name))
            elif body_name_contains_keyword(bod, "mug"):
                world.add_semantic_annotation(Cup(root=bod, name=bod.name))
            elif body_name_contains_keyword(bod, "bookshelf"):
                world.add_semantic_annotation(ShelfLayer(root=bod, name=bod.name))

            try:
                sem_anno = world.get_semantic_annotation_by_name(bod.name)
                if isinstance(sem_anno, HasSupportingSurface):
                    sem_anno.calculate_supporting_surface(upward_threshold=2)
            except WorldEntityNotFoundError:
                pass


def body_name_contains_keyword(body: Body, keyword: str) -> bool:
    if keyword in body.name.name:
        return True

    if body.name.prefix is not None:
        if keyword in body.name.prefix:
            return True
    return False


def compare_robot_world_with_real(
    dispatcher: EventDispatcher, world: World, context: StatechartContext
) -> list[list[float | None]]:
    real_world_dispatcher = EventDispatcher()
    real_world_dispatcher.correct_location_tableware_clean = (
        dispatcher.correct_location_tableware_clean
    )
    real_world_dispatcher.correct_location_tableware_dirty = (
        dispatcher.correct_location_tableware_dirty
    )
    real_world_dispatcher.correct_location_food = dispatcher.correct_location_food
    real_world_dispatcher.correct_location_drinks = dispatcher.correct_location_drinks
    real_world_dispatcher.correct_location_all_other_items = (
        dispatcher.correct_location_all_other_items
    )

    real_world_dispatcher.dining_table = dispatcher.dining_table
    real_world_dispatcher.dishwasher_exists = dispatcher.dishwasher_exists

    real_world_dispatcher.known_furniture = dispatcher.known_furniture

    # dispatcher gets all semantically annotated objects in the world -> same case as if robot has found all objects
    real_world_dispatcher.perceived_objects = dispatcher.perceived_objects.copy()
    real_world_dispatcher.misplaced_objects = dispatcher.misplaced_objects.copy()
    real_world_dispatcher.reachable_objects = dispatcher.reachable_objects.copy()
    real_world_dispatcher.trigger_event(world.bodies, world, context=context)

    result = _print_task_comparison_robot_real(dispatcher, real_world_dispatcher)
    return result


def _print_task_comparison_robot_real(
    handler_robot: EventDispatcher, handler_world: EventDispatcher
) -> list[list[float | None]]:
    print("\n \n")
    print("COMPARE ROBOT WORLD VS REAL WORLD")
    print("-" * 110)

    header = (
        f"{'Name':<60} | {'Feasibility':<15} | {'Score':<10} | {'Normalized Score':<18}"
    )
    print(header)
    print("-" * 110)

    eval_array = []

    for task in handler_world.activated_tasks:
        # find task in robot handler
        robot_task = None
        for elem in handler_robot.activated_tasks:
            if elem.name == task.name:
                robot_task = elem

        if robot_task is None:
            print(f"{task.name: <60} not detected by robot")
            eval_array.append([None, None, None])
        else:
            name = task.name
            feasibility = task.calculate_feasibility()
            score = task.reward * feasibility
            norm_score = score / task.duration

            name_robot = robot_task.name
            feasibility_robot = robot_task.calculate_feasibility()
            score_robot = robot_task.reward * feasibility_robot
            norm_score_robot = score_robot / robot_task.duration

            line_robot = f"ROBOT:\n{name_robot:<60} | {feasibility_robot:<15.3f} | {score_robot:<10.3f} | {norm_score_robot:<18.3f}"
            print(line_robot)
            print("." * 110)

            line_world = f"WORLD:\n{name:<60} | {feasibility:<15.3f} | {score:<10.3f} | {norm_score:<18.3f}"
            print(line_world)
            print("." * 110)

            if feasibility == 0:
                percentage_feasibility = 0
            else:
                percentage_feasibility = feasibility_robot / feasibility

            line = f"ROBOT FOUND in percent:\n{name:<60} | {percentage_feasibility * 100:<15.3f} | {score_robot / score * 100:<10.3f}% | {norm_score_robot / norm_score * 100:<18.3f}%"
            print(line)
            print(":" * 110)

            # duration and reward are compared through score and normalized score, required objects and preconditions and constraints through feasibility
            eval_array.append(
                [
                    feasibility_robot / feasibility,
                    score_robot / score,
                    norm_score_robot / norm_score,
                ]
            )

    return eval_array


def print_object_locations(dispatcher: EventDispatcher, world: World) -> None:
    print("#" * 110)
    for body in world.bodies:
        if body not in dispatcher.known_furniture:
            print(
                f"{body.name} at location ({body.global_pose.x}, {body.global_pose.y}, {body.global_pose.z})"
            )
    print("#" * 110)


def print_locs_as_copy_paste_list(locs: list[Pose]):
    print("locs = [")
    for loc in locs:
        print(
            f"    Pose(Point3(x={loc.x}, y={loc.y}, z={loc.z}), Quaternion(x={loc.quaternion.x}, y={loc.quaternion.y}, z={loc.quaternion.z}, w={loc.quaternion.w})),"
        )
    print("]")


def list_feasibility_of_each_task(dispatcher: EventDispatcher):
    dictio = {
        "set_the_table": 0,
        "clean_the_table": 0,
        "load_the_dishwasher": 0,
        "unload_the_dishwasher": 0,
        "put_away_object_task_bowl": 0,
        "put_away_object_task_spoon": 0,
        "put_away_object_task_Static_MilkPitcher": 0,
        "put_away_object_task_Static_CokeBottle": 0,
        "put_away_object_task_jeroen_cup": 0,
        "put_away_object_task_dishwasher_tab": 0,
        "put_away_object_task_banana": 0,
        "put_away_object_task_bread": 0,
        "put_away_object_task_knife": 0,
        "put_away_object_task_plate": 0,
    }

    for task in dispatcher.activated_tasks:
        if "set_table" in task.name:
            dictio["set_the_table"] = task.calculate_feasibility()
        elif "clean_table" in task.name:
            dictio["clean_the_table"] = task.calculate_feasibility()
        elif "load_dishwasher" in task.name:
            dictio["load_the_dishwasher"] = task.calculate_feasibility()
        elif "unload_dishwasher" in task.name:
            dictio["unload_the_dishwasher"] = task.calculate_feasibility()
        elif "put_away_object_task_bowl" in task.name:
            dictio["put_away_object_task_bowl"] = task.calculate_feasibility()
        elif "put_away_object_task_spoon" in task.name:
            dictio["put_away_object_task_spoon"] = task.calculate_feasibility()
        elif "put_away_object_task_Static_MilkPitcher" in task.name:
            dictio["put_away_object_task_Static_MilkPitcher"] = (
                task.calculate_feasibility()
            )
        elif "put_away_object_task_Static_CokeBottle" in task.name:
            dictio["put_away_object_task_Static_CokeBottle"] = (
                task.calculate_feasibility()
            )
        elif "put_away_object_task_jeroen_cup" in task.name:
            dictio["put_away_object_task_jeroen_cup"] = task.calculate_feasibility()
        elif "put_away_object_task_dishwasher_tab" in task.name:
            dictio["put_away_object_task_dishwasher_tab"] = task.calculate_feasibility()
        elif "put_away_object_task_banana" in task.name:
            dictio["put_away_object_task_banana"] = task.calculate_feasibility()
        elif "put_away_object_task_bread" in task.name:
            dictio["put_away_object_task_bread"] = task.calculate_feasibility()
        elif "put_away_object_task_knife" in task.name:
            dictio["put_away_object_task_knife"] = task.calculate_feasibility()
        elif "put_away_object_task_plate" in task.name:
            dictio["put_away_object_task_plate"] = task.calculate_feasibility()
    return dictio
