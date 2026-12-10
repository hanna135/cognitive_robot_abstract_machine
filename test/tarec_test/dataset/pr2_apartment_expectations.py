"""
The run the move-and-perceive demo in the PR2 apartment lab is expected to produce, with
its objects at fixed locations.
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
    :return: The move-and-perceive demo in the PR2 apartment lab and what it produces.
    """
    return DemoCase(
        demo_module_name="tarec.basic_demos.move_and_perceive_pr2_apartment",
        object_locations=[
            Pose(Point3(x=1.80137, y=3.74752, z=0.14), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(
                Point3(x=0.441988, y=3.22805, z=0.9205), Quaternion(x=0, y=0, z=0, w=1)
            ),
            Pose(
                Point3(x=16.3231, y=2.86242, z=0.392059), Quaternion(x=0, y=0, z=0, w=1)
            ),
            Pose(Point3(x=16.0674, y=1.84087, z=0.46), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(
                Point3(x=2.5612, y=1.51565, z=0.951027), Quaternion(x=0, y=0, z=0, w=1)
            ),
            Pose(
                Point3(x=5.08668, y=4.48623, z=0.722643), Quaternion(x=0, y=0, z=0, w=1)
            ),
            Pose(Point3(x=2.21439, y=3.98385, z=0.14), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(
                Point3(x=0.16466, y=3.58551, z=0.9205), Quaternion(x=0, y=0, z=0, w=1)
            ),
            Pose(
                Point3(x=16.5754, y=2.61031, z=0.392059), Quaternion(x=0, y=0, z=0, w=1)
            ),
            Pose(Point3(x=1.89091, y=4.10946, z=0.14), Quaternion(x=0, y=0, z=0, w=1)),
        ],
        expected_run=ObservedDemoRun(
            perceived_object_names={
                "Static_CokeBottle.stl",
                "Static_MilkPitcher.stl",
                "banana.stl",
                "bowl.stl",
                "bread.stl",
                "dishwasher_tab.stl",
                "jeroen_cup.stl",
                "plate.stl",
                "spoon.stl",
            },
            reachable_object_names={
                "banana.stl",
                "bowl.stl",
                "bread.stl",
                "dishwasher_tab.stl",
                "jeroen_cup.stl",
                "plate.stl",
                "spoon.stl",
            },
            misplaced_object_names={
                "Static_CokeBottle.stl",
                "Static_MilkPitcher.stl",
                "banana.stl",
                "bowl.stl",
                "dishwasher_tab.stl",
                "jeroen_cup.stl",
                "plate.stl",
                "spoon.stl",
            },
            tasks={
                "clean_table_task_coffee_table": ObservedTask(
                    name="clean_table_task_coffee_table",
                    task_type=CleanTableTask,
                    required_object_names={"Static_MilkPitcher.stl"},
                    feasibility=0.6666666666666666,
                    reward=215,
                    duration=30,
                ),
                "put_away_object_task_Static_CokeBottle.stl": ObservedTask(
                    name="put_away_object_task_Static_CokeBottle.stl",
                    task_type=PutAwayObjectTask,
                    required_object_names={"Static_CokeBottle.stl"},
                    feasibility=0.6666666666666666,
                    reward=200,
                    duration=30,
                ),
                "put_away_object_task_Static_MilkPitcher.stl": ObservedTask(
                    name="put_away_object_task_Static_MilkPitcher.stl",
                    task_type=PutAwayObjectTask,
                    required_object_names={"Static_MilkPitcher.stl"},
                    feasibility=0.6666666666666666,
                    reward=200,
                    duration=30,
                ),
                "put_away_object_task_banana.stl": ObservedTask(
                    name="put_away_object_task_banana.stl",
                    task_type=PutAwayObjectTask,
                    required_object_names={"banana.stl"},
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
                "set_table_task_coffee_table": ObservedTask(
                    name="set_table_task_coffee_table",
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
                    feasibility=0.6666666666666666,
                    reward=1815,
                    duration=210,
                ),
                "unload_dishwasher_task": ObservedTask(
                    name="unload_dishwasher_task",
                    task_type=UnloadDishwasherTask,
                    required_object_names={"bowl.stl", "plate.stl"},
                    feasibility=1.0,
                    reward=840,
                    duration=120,
                ),
            },
            robot_world_comparison=[
                [0.8695652173913042, 0.8695652173913043, 0.9937888198757764],
                [0.7999999999999999, 0.3698924731182795, 0.739784946236559],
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
