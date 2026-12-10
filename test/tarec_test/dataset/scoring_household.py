"""
A household small enough to set up every task with exactly the objects a scoring test
needs, without perceiving or reasoning about geometry.
"""

from __future__ import annotations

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
from tarec.classes_and_methods.tasks import (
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
    A world with a dining table, a dishwasher rack, a counter and the objects of the
    covered tasks.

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

    counter: Table
    """
    Where dirty tableware waits to be loaded into the dishwasher.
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
                counter=Table.create_with_new_body_in_world(
                    name="counter", world=world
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
            "put_away_object_task",
            required_objects=[misplaced_object],
            world=self.world,
            perceived_objects=perceived,
            reachable_objects=reachable,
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
            "set_table_task",
            self.dining_table,
            world=self.world,
            perceived_objects=perceived,
            reachable_objects=reachable,
            surface_cache=self.surface_cache(
                surface=self.dining_table, objects_on_surface=objects_on_table
            ),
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
            "clean_table_task",
            self.dining_table,
            world=self.world,
            perceived_objects=perceived,
            reachable_objects=reachable,
            surface_cache=self.surface_cache(
                surface=self.dining_table, objects_on_surface=objects_on_table
            ),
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
        :param dishes: The dirty dishes to load.
        :param perceived: The objects the robot has perceived.
        :param reachable: The perceived objects the robot can reach.
        :param objects_in_rack: The perceived objects already in the dishwasher rack.
        :return: The task of loading the dishwasher.
        """
        return LoadDishwasherTask(
            "load_dishwasher_task",
            perceived,
            reachable_objects=reachable,
            location_dishes=self.counter,
            world=self.world,
            surface_cache={},
            support_cache=self.rack_support_cache(
                perceived=perceived, objects_in_rack=objects_in_rack
            ),
            required_objects=dishes,
        )

    def unload_dishwasher_task(
        self,
        *,
        dishes: list[SemanticAnnotation],
        perceived: list[SemanticAnnotation],
        reachable: list[SemanticAnnotation],
    ) -> UnloadDishwasherTask:
        """
        :param dishes: The clean dishes in the dishwasher.
        :param perceived: The objects the robot has perceived.
        :param reachable: The perceived objects the robot can reach.
        :return: The task of unloading the dishwasher.
        """
        return UnloadDishwasherTask(
            "unload_dishwasher_task",
            perceived,
            reachable_objects=reachable,
            world=self.world,
            surface_cache={},
            required_objects=dishes,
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
