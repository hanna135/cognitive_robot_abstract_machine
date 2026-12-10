import logging
import os
from typing import Tuple

import rclpy

from semantic_digital_twin.adapters.mesh import STLParser
from semantic_digital_twin.adapters.package_resolver import CompositePathResolver, FileUriResolver, PackageUriResolver
from semantic_digital_twin.adapters.urdf import URDFParser
from semantic_digital_twin.datastructures.prefixed_name import PrefixedName
from semantic_digital_twin.robots.hsrb import HSRB
from semantic_digital_twin.robots.pr2 import PR2
from krrood_spatial_math.spatial_types import (
    HomogeneousTransformationMatrix,
    Pose,
)
from semantic_digital_twin.world import World
from semantic_digital_twin.world_description.connections import OmniDrive
from tarec.coraplex_resources import CoraplexResourceDirectory
from tarec.own_environments.kitchen_environment import KitchenEnvironment

from tarec.events.event_handler import EventDispatcher, update_perceived_objects
from tarec.classes_and_methods.helper_classes_and_methods import Environment
from semantic_digital_twin.world_description.world_entity import Body

logger = logging.getLogger(__name__)

try:
    from semantic_digital_twin.adapters.ros.visualization.viz_marker import (
        VizMarkerPublisher,
    )
except ImportError:
    logger.info(
        "Could not import VizMarkerPublisher. This is probably because you are not running ROS."
    )

## apartment lab #######################################################################################################



########################################################################################################################





def hsrb_setup_world(environment: Environment, robot: type[PR2] | type[HSRB]) -> Tuple[World, EventDispatcher]:
    """
    return
    world : the world
    dispatcher : the dispatcher for event handling
    """

    logger.setLevel(logging.DEBUG)

    if robot == PR2:
        hsrb_sem_world = URDFParser.from_xacro(
            "package://iai_pr2_description/robots/pr2_with_ft2_cableguide.xacro"
        ).create_world()
    elif robot == HSRB:
        hsrb_sem_world = URDFParser.from_xacro(
            "package://hsr_description/robots/hsrb4s.urdf.xacro"
        ).create_world()

    if environment == Environment.SuturoApartmentLab:

        try:
            rclpy.init()
        except RuntimeError:
            "rclpy already initialized"

        node = rclpy.create_node("kitchen_environment")
        publisher = VizMarkerPublisher(_world=KitchenEnvironment().get_world(), node=node)

        apartment_world = KitchenEnvironment().get_world()
    elif environment == Environment.Pr2ApartmentLab:
        root = Body(name=PrefixedName("map"))
        apartment_world = URDFParser.from_file(
            os.path.join(
                os.path.dirname(__file__),
                "own_environments",
                "modified_apartment.urdf",
            )
        ).create_world()

    elif environment == Environment.TestBed:
        apartment_world = URDFParser.from_file(
            str(CoraplexResourceDirectory.WORLDS / "isr-testbed.urdf")
        ).create_world()
        print(apartment_world.root)


    else:
        apartment_world = KitchenEnvironment().get_world()

    with apartment_world.modify_world():
        hsrb_root = hsrb_sem_world.get_body_by_name("base_footprint")
        apartment_root = apartment_world.root
        c_root_bf = OmniDrive.create_with_dofs(
            parent=apartment_root, child=hsrb_root, world=apartment_world
        )
        apartment_world.merge_world(hsrb_sem_world, c_root_bf)
        c_root_bf.origin = HomogeneousTransformationMatrix.from_xyz_rpy(1, 0.4, 0)


    dispatcher = EventDispatcher()


    return apartment_world, dispatcher
