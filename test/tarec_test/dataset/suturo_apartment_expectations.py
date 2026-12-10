"""
The run the move-and-perceive demo in the SUTURO apartment lab is expected to produce,
with its objects at fixed locations.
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
    :return: The move-and-perceive demo in the SUTURO apartment lab and what it produces.
    """
    return DemoCase(
        demo_module_name="tarec.basic_demos.move_and_perceive",
        object_locations=[
            Pose(Point3(x=4.34451, y=5.20153, z=0.52), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(Point3(x=4.41704, y=5.70009, z=0.52), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(
                Point3(x=3.14758, y=-1.88804, z=0.545), Quaternion(x=0, y=0, z=0, w=1)
            ),
            Pose(
                Point3(x=2.64776, y=-1.36981, z=0.545), Quaternion(x=0, y=0, z=0, w=1)
            ),
            Pose(Point3(x=3.14174, y=0.69104, z=0.845), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(Point3(x=4.32238, y=2.5949, z=0.44), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(Point3(x=0.182056, y=2.0052, z=0.75), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(Point3(x=1.53983, y=6.52527, z=0.71), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(Point3(x=2.37098, y=6.53524, z=0.73), Quaternion(x=0, y=0, z=0, w=1)),
            Pose(Point3(x=2.10353, y=-1.20035, z=0.14), Quaternion(x=0, y=0, z=0, w=1)),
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
                "knife.stl",
                "plate.stl",
                "spoon.stl",
            },
            reachable_object_names={
                "Static_CokeBottle.stl",
                "Static_MilkPitcher.stl",
                "banana.stl",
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
                "banana.stl",
                "bowl.stl",
                "bread.stl",
                "dishwasher_tab.stl",
                "jeroen_cup.stl",
                "knife.stl",
                "plate.stl",
                "spoon.stl",
            },
            tasks={
                "clean_table_task_dining_table": ObservedTask(
                    name="clean_table_task_dining_table",
                    task_type=CleanTableTask,
                    required_object_names={"knife.stl"},
                    feasibility=1.0,
                    reward=265,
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
                "set_table_task_dining_table": ObservedTask(
                    name="set_table_task_dining_table",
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
                    feasibility=0.8,
                    reward=1815,
                    duration=240,
                ),
                "unload_dishwasher_task": ObservedTask(
                    name="unload_dishwasher_task",
                    task_type=UnloadDishwasherTask,
                    required_object_names={"plate.stl"},
                    feasibility=1.0,
                    reward=570,
                    duration=90,
                ),
            },
            robot_world_comparison=[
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
                [1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0],
                [1.0, 1.0, 1.0],
            ],
        ),
        expected_feasibility_summary={
            "set_the_table": 0.8,
            "clean_the_table": 1.0,
            "load_the_dishwasher": 1.0,
            "unload_the_dishwasher": 0,
            "put_away_object_task_bowl": 1.0,
            "put_away_object_task_spoon": 1.0,
            "put_away_object_task_Static_MilkPitcher": 1.0,
            "put_away_object_task_Static_CokeBottle": 1.0,
            "put_away_object_task_jeroen_cup": 1.0,
            "put_away_object_task_dishwasher_tab": 1.0,
            "put_away_object_task_banana": 1.0,
            "put_away_object_task_bread": 1.0,
            "put_away_object_task_knife": 1.0,
            "put_away_object_task_plate": 1.0,
        },
    )
