"""
The run the move-and-perceive demo in the ISR test bed is expected to produce, with its
objects at fixed locations.
"""

from __future__ import annotations

from krrood_spatial_math.spatial_types import Point3, Pose, Quaternion
from tarec.classes_and_methods.tasks import (
    CleanTableTask,
    PutAwayObjectTask,
    SetTableTask,
    UnloadDishwasherTask,
)

from .demo_observation import DemoCase, ObservedDemoRun, ObservedTask

# %% demo case


def demo_case() -> DemoCase:
    """
    :return: The move-and-perceive demo in the ISR test bed and what it produces.
    """
    return DemoCase(
        demo_module_name="tarec.basic_demos.move_and_perceive_test_bed",
        object_locations=[
            Pose(Point3(x=2.10113, y=1.32413, z=0.14), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(Point3(x=-2.71624, y=-2.61606, z=0.4), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(
                Point3(x=-0.703271, y=4.9674, z=0.554529),
                Quaternion(x=0, y=0, z=0, w=1),
            ),
            Pose(
                Point3(x=-2.90538, y=4.8972, z=0.554529), Quaternion(x=0, y=0, z=0, w=1)
            ),
            Pose(Point3(x=2.18391, y=-1.95688, z=0.8), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(Point3(x=1.978, y=0.300084, z=0.79), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(
                Point3(x=-2.79475, y=-1.06288, z=0.45), Quaternion(x=0, y=0, z=0, w=1)
            ),
            Pose(Point3(x=-2.62165, y=-2.4946, z=0.4), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(Point3(x=-2.92837, y=-2.63041, z=0.4), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(
                Point3(x=-0.596321, y=4.99409, z=0.554529),
                Quaternion(x=0, y=0, z=0, w=1),
            ),
        ],
        expected_run=ObservedDemoRun(
            perceived_object_names={
                "Static_CokeBottle.stl",
                "Static_MilkPitcher.stl",
                "bowl.stl",
                "bread.stl",
                "dishwasher_tab.stl",
                "jeroen_cup.stl",
                "knife.stl",
                "plate.stl",
                "spoon.stl",
            },
            reachable_object_names={
                "Static_CokeBottle.stl",
                "Static_MilkPitcher.stl",
                "bowl.stl",
                "bread.stl",
                "dishwasher_tab.stl",
                "jeroen_cup.stl",
                "knife.stl",
                "plate.stl",
                "spoon.stl",
            },
            misplaced_object_names={
                "Static_CokeBottle.stl",
                "Static_MilkPitcher.stl",
                "bowl.stl",
                "bread.stl",
                "dishwasher_tab.stl",
                "jeroen_cup.stl",
                "knife.stl",
                "plate.stl",
                "spoon.stl",
            },
            tasks={
                "clean_table_task_dinning_room_table__dinning_room_table__base_link": ObservedTask(
                    name="clean_table_task_dinning_room_table__dinning_room_table__base_link",
                    task_type=CleanTableTask,
                    required_object_names={"jeroen_cup.stl"},
                    feasibility=1.0,
                    reward=215,
                    duration=30,
                ),
                "put_away_object_task_Static_CokeBottle.stl": ObservedTask(
                    name="put_away_object_task_Static_CokeBottle.stl",
                    task_type=PutAwayObjectTask,
                    required_object_names={"Static_CokeBottle.stl"},
                    feasibility=1.0,
                    reward=200,
                    duration=30,
                ),
                "put_away_object_task_Static_MilkPitcher.stl": ObservedTask(
                    name="put_away_object_task_Static_MilkPitcher.stl",
                    task_type=PutAwayObjectTask,
                    required_object_names={"Static_MilkPitcher.stl"},
                    feasibility=1.0,
                    reward=200,
                    duration=30,
                ),
                "put_away_object_task_bowl.stl": ObservedTask(
                    name="put_away_object_task_bowl.stl",
                    task_type=PutAwayObjectTask,
                    required_object_names={"bowl.stl"},
                    feasibility=1.0,
                    reward=200,
                    duration=30,
                ),
                "put_away_object_task_bread.stl": ObservedTask(
                    name="put_away_object_task_bread.stl",
                    task_type=PutAwayObjectTask,
                    required_object_names={"bread.stl"},
                    feasibility=1.0,
                    reward=200,
                    duration=30,
                ),
                "put_away_object_task_dishwasher_tab.stl": ObservedTask(
                    name="put_away_object_task_dishwasher_tab.stl",
                    task_type=PutAwayObjectTask,
                    required_object_names={"dishwasher_tab.stl"},
                    feasibility=1.0,
                    reward=200,
                    duration=30,
                ),
                "put_away_object_task_jeroen_cup.stl": ObservedTask(
                    name="put_away_object_task_jeroen_cup.stl",
                    task_type=PutAwayObjectTask,
                    required_object_names={"jeroen_cup.stl"},
                    feasibility=1.0,
                    reward=200,
                    duration=30,
                ),
                "put_away_object_task_knife.stl": ObservedTask(
                    name="put_away_object_task_knife.stl",
                    task_type=PutAwayObjectTask,
                    required_object_names={"knife.stl"},
                    feasibility=1.0,
                    reward=200,
                    duration=30,
                ),
                "put_away_object_task_plate.stl": ObservedTask(
                    name="put_away_object_task_plate.stl",
                    task_type=PutAwayObjectTask,
                    required_object_names={"plate.stl"},
                    feasibility=1.0,
                    reward=200,
                    duration=30,
                ),
                "put_away_object_task_spoon.stl": ObservedTask(
                    name="put_away_object_task_spoon.stl",
                    task_type=PutAwayObjectTask,
                    required_object_names={"spoon.stl"},
                    feasibility=1.0,
                    reward=200,
                    duration=30,
                ),
                "set_table_task_dinning_room_table__dinning_room_table__base_link": ObservedTask(
                    name="set_table_task_dinning_room_table__dinning_room_table__base_link",
                    task_type=SetTableTask,
                    required_object_names={
                        "Banana",
                        "Bowl",
                        "Bread",
                        "Cup",
                        "Knife",
                        "Milk",
                        "Plate",
                        "Spoon",
                    },
                    feasibility=0.7,
                    reward=1815,
                    duration=210,
                ),
                "unload_dishwasher_task": ObservedTask(
                    name="unload_dishwasher_task",
                    task_type=UnloadDishwasherTask,
                    required_object_names={"bowl.stl"},
                    feasibility=1.0,
                    reward=570,
                    duration=90,
                ),
            },
            robot_world_comparison=[
                [0.8749999999999999, 0.875, 1.0],
                [1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0],
                [None, None, None],
                [1.0, 1.0, 1.0],
            ],
        ),
    )
