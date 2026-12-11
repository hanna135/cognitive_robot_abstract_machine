"""
A household small enough to set up every task with exactly the objects a scoring test
needs, without perceiving or reasoning about geometry.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass

from semantic_digital_twin.datastructures.prefixed_name import PrefixedName
from semantic_digital_twin.semantic_annotations.semantic_annotations import (
    Banana,
    Bottle,
    Bowl,
    Bread,
    Cup,
    DishwasherTab,
    Knife,
    Milk,
    Plate,
    Spoon,
    Table,
)
from semantic_digital_twin.world import World
from semantic_digital_twin.world_description.world_entity import (
    Body,
    SemanticAnnotation,
)
from tarec.classes_and_methods.triggers import TriggerContext
from tarec.classes_and_methods.tasks import (
    Belief,
    CleanTableTask,
    LoadDishwasherTask,
    PutAwayObjectTask,
    SetTableTask,
    UnloadDishwasherTask,
)

# %% household


@dataclass(kw_only=True)
class ScoringHousehold:
    """
    A world with a dining table, a dishwasher rack and the objects of the covered tasks.

    Which objects stand on the table or in the rack is handed to each task through its
    caches, so the bodies themselves need no meaningful placement.
    """

    world: World
    """
    The world the furniture and objects are in.
    """

    dining_table: Table
    """
    The table Set Table sets and Clean Table clears.
    """

    dishwasher_rack: Table
    """
    The rack of the dishwasher, named as the dishwasher tasks look it up.
    """

    bowl: Bowl
    """
    A bowl.
    """

    second_bowl: Bowl
    """
    Another bowl, for a kind of object perceived twice.
    """

    plate: Plate
    """
    A plate.
    """

    spoon: Spoon
    """
    A spoon.
    """

    knife: Knife
    """
    A knife.
    """

    cup: Cup
    """
    A cup.
    """

    milk: Milk
    """
    A milk container.
    """

    banana: Banana
    """
    A banana.
    """

    bread: Bread
    """
    A bread.
    """

    dishwasher_tab: DishwasherTab
    """
    The tab Load Dishwasher puts into the dishwasher.
    """

    bottle: Bottle
    """
    A bottle, which no table or dishwasher task requires.
    """

    @classmethod
    def create_in_new_world(cls) -> ScoringHousehold:
        """
        :return: The household, in a world of its own.
        """
        world = World()
        with world.modify_world():
            world.add_kinematic_structure_entity(Body(name=PrefixedName("root")))
            return cls(
                world=world,
                dining_table=Table.create_with_new_body_in_world(
                    name="dining_table", world=world
                ),
                dishwasher_rack=Table.create_with_new_body_in_world(
                    name="dishwasher_rack", world=world
                ),
                bowl=Bowl.create_with_new_body_in_world(name="bowl", world=world),
                second_bowl=Bowl.create_with_new_body_in_world(
                    name="second_bowl", world=world
                ),
                plate=Plate.create_with_new_body_in_world(name="plate", world=world),
                spoon=Spoon.create_with_new_body_in_world(name="spoon", world=world),
                knife=Knife.create_with_new_body_in_world(name="knife", world=world),
                cup=Cup.create_with_new_body_in_world(name="cup", world=world),
                milk=Milk.create_with_new_body_in_world(name="milk", world=world),
                banana=Banana.create_with_new_body_in_world(name="banana", world=world),
                bread=Bread.create_with_new_body_in_world(name="bread", world=world),
                dishwasher_tab=DishwasherTab.create_with_new_body_in_world(
                    name="dishwasher_tab", world=world
                ),
                bottle=Bottle.create_with_new_body_in_world(name="bottle", world=world),
            )

    def breakfast_items(self) -> list[SemanticAnnotation]:
        """
        :return: One object of each kind Set Table requires.
        """
        return [
            self.bowl,
            self.plate,
            self.spoon,
            self.knife,
            self.cup,
            self.milk,
            self.banana,
            self.bread,
        ]

    # %% task setup

    def belief(
        self,
        *,
        perceived: list[SemanticAnnotation],
        reachable: list[SemanticAnnotation],
        misplaced: list[SemanticAnnotation],
        objects_on_table: list[SemanticAnnotation],
        objects_in_rack: list[SemanticAnnotation],
    ) -> Belief:
        """
        :param perceived: The objects the robot has perceived.
        :param reachable: The perceived objects the robot can reach.
        :param misplaced: The perceived objects that are not where they belong.
        :param objects_on_table: The objects standing on the dining table.
        :param objects_in_rack: The perceived objects in the dishwasher rack.
        :return: What the robot knows about the household.
        """
        return Belief(
            world=self.world,
            perceived_objects=perceived,
            reachable_objects=reachable,
            misplaced_objects=misplaced,
            surface_cache=self.surface_cache(
                surface=self.dining_table, objects_on_surface=objects_on_table
            ),
            support_cache=self.rack_support_cache(
                perceived=perceived, objects_in_rack=objects_in_rack
            ),
        )

    def trigger_context(
        self,
        *,
        belief: Belief,
        latest_perception: list[SemanticAnnotation],
        looked_at: list[Table],
        time: datetime.datetime,
        dishwasher_exists: bool = True,
    ) -> TriggerContext:
        """
        :param belief: What the robot knows about the household.
        :param latest_perception: The objects the perception that just arrived shows.
        :param looked_at: The furniture the robot has looked at.
        :param time: The time of day both table triggers read.
        :param dishwasher_exists: Whether the household has a dishwasher.
        :return: What the triggers of the tasks read.
        """
        return TriggerContext(
            belief=belief,
            latest_perception=latest_perception,
            perceived_furniture=[furniture.root for furniture in looked_at],
            dining_table=self.dining_table,
            dishwasher_exists=dishwasher_exists,
            set_table_time=time,
            clean_table_time=time,
        )

    def put_away_task(
        self,
        *,
        misplaced_object: SemanticAnnotation,
        perceived: list[SemanticAnnotation],
        reachable: list[SemanticAnnotation],
    ) -> PutAwayObjectTask:
        """
        :param misplaced_object: The object to put away.
        :param perceived: The objects the robot has perceived.
        :param reachable: The perceived objects the robot can reach.
        :return: The task of putting the object away.
        """
        return PutAwayObjectTask(
            belief=self.belief(
                perceived=perceived,
                reachable=reachable,
                misplaced=[misplaced_object],
                objects_on_table=[],
                objects_in_rack=[],
            ),
            misplaced_object=misplaced_object,
        )

    def set_table_task(
        self,
        *,
        perceived: list[SemanticAnnotation],
        reachable: list[SemanticAnnotation],
        objects_on_table: list[SemanticAnnotation],
    ) -> SetTableTask:
        """
        :param perceived: The objects the robot has perceived.
        :param reachable: The perceived objects the robot can reach.
        :param objects_on_table: The objects standing on the dining table.
        :return: The task of setting the dining table.
        """
        return SetTableTask(
            belief=self.belief(
                perceived=perceived,
                reachable=reachable,
                misplaced=[],
                objects_on_table=objects_on_table,
                objects_in_rack=[],
            ),
            table=self.dining_table,
        )

    def clean_table_task(
        self,
        *,
        perceived: list[SemanticAnnotation],
        reachable: list[SemanticAnnotation],
        objects_on_table: list[SemanticAnnotation],
    ) -> CleanTableTask:
        """
        :param perceived: The objects the robot has perceived.
        :param reachable: The perceived objects the robot can reach.
        :param objects_on_table: The objects standing on the dining table.
        :return: The task of clearing the dining table.
        """
        return CleanTableTask(
            belief=self.belief(
                perceived=perceived,
                reachable=reachable,
                misplaced=[],
                objects_on_table=objects_on_table,
                objects_in_rack=[],
            ),
            table=self.dining_table,
        )

    def load_dishwasher_task(
        self,
        *,
        dishes: list[SemanticAnnotation],
        perceived: list[SemanticAnnotation],
        reachable: list[SemanticAnnotation],
        objects_in_rack: list[SemanticAnnotation],
    ) -> LoadDishwasherTask:
        """
        :param dishes: The dirty dishes to load; every other perceived object counts as
            misplaced, so the task does not require it.
        :param perceived: The objects the robot has perceived.
        :param reachable: The perceived objects the robot can reach.
        :param objects_in_rack: The perceived objects already in the dishwasher rack.
        :return: The task of loading the dishwasher.
        """
        return LoadDishwasherTask(
            belief=self.belief(
                perceived=perceived,
                reachable=reachable,
                misplaced=[
                    annotation for annotation in perceived if annotation not in dishes
                ],
                objects_on_table=[],
                objects_in_rack=objects_in_rack,
            ),
            dishwasher_rack=self.dishwasher_rack,
        )

    def unload_dishwasher_task(
        self,
        *,
        dishes: list[SemanticAnnotation],
        perceived: list[SemanticAnnotation],
        reachable: list[SemanticAnnotation],
    ) -> UnloadDishwasherTask:
        """
        :param dishes: The clean dishes in the dishwasher rack.
        :param perceived: The objects the robot has perceived.
        :param reachable: The perceived objects the robot can reach.
        :return: The task of unloading the dishwasher.
        """
        return UnloadDishwasherTask(
            belief=self.belief(
                perceived=perceived,
                reachable=reachable,
                misplaced=[],
                objects_on_table=[],
                objects_in_rack=dishes,
            ),
            dishwasher_rack=self.dishwasher_rack,
        )

    # %% caches

    @staticmethod
    def surface_cache(
        *, surface: Table, objects_on_surface: list[SemanticAnnotation]
    ) -> dict[str, list[SemanticAnnotation]]:
        """
        :param surface: A supporting surface.
        :param objects_on_surface: The objects standing on it.
        :return: The cache a task reads the objects on the surface from.
        """
        return {str(surface.name): objects_on_surface}

    def rack_support_cache(
        self,
        *,
        perceived: list[SemanticAnnotation],
        objects_in_rack: list[SemanticAnnotation],
    ) -> dict[tuple[str, str], bool]:
        """
        :param perceived: The objects the robot has perceived.
        :param objects_in_rack: The perceived objects standing in the dishwasher rack.
        :return: The cache a task reads from whether a perceived object stands in the
            rack.
        """
        return {
            (str(annotation.name), str(self.dishwasher_rack.name)): (
                annotation in objects_in_rack
            )
            for annotation in perceived
        }
