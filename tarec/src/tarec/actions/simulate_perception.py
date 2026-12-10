import os
from contextlib import contextmanager


from tarec.hsrb_setup_world import hsrb_setup_world
from tarec.events.event_handler import EventDispatcher, update_perceived_objects
from coraplex.locations.costmaps import VisibilityCostmap
from rclpy.node import Node

from coraplex.plans.context_extensions import RobotAccess, StatementGrounding
from coraplex.robot_plans.actions.core.navigation import NavigateAction
from scipy.spatial.transform import Rotation
from semantic_digital_twin.adapters.mesh import STLParser
from semantic_digital_twin.datastructures.camera_resolution import CameraResolution
from semantic_digital_twin.reasoning.world_reasoner import WorldReasoner
from semantic_digital_twin.robots.robot_parts import AbstractRobot
from semantic_digital_twin.robots.hsrb import HSRB
from krrood_spatial_math.spatial_types import Pose, Point3, Quaternion, HomogeneousTransformationMatrix
from semantic_digital_twin.world import World



import os
import threading
import time
import numpy as np

from cramph.context import StatechartContext
from coraplex.robot_plans.actions.composite.utils.rviz import CameraVisiblePointsRviz
from coraplex.robot_plans.actions.composite.transporting import TransportAction
from coraplex.robot_plans.actions.core.robot_body import ParkArmsAction, MoveTorsoAction

from coraplex.testing import setup_world
from semantic_digital_twin.adapters.mesh import STLParser
from semantic_digital_twin.adapters.ros.tf_publisher import TFPublisher
from semantic_digital_twin.spatial_computations.raytracer import RayTracer
from semantic_digital_twin.datastructures.definitions import TorsoState
from semantic_digital_twin.reasoning.world_reasoner import WorldReasoner
from semantic_digital_twin.robots.pr2 import PR2
from semantic_digital_twin.semantic_annotations.semantic_annotations import (
    Bowl,
    Spoon,
    Drawer,
    Handle,
)
from krrood_spatial_math.spatial_types import (
    HomogeneousTransformationMatrix,
)
from krrood_spatial_math.spatial_types import Pose, Point3, Quaternion
from semantic_digital_twin.world import World
from semantic_digital_twin.world_description.connections import FixedConnection


RVIZ_PUBLISH_WAIT_SECONDS = float(os.environ.get("MOVE_AND_PERCEIVE_RVIZ_WAIT", "0.2"))
REASON_WORLD_EACH_PERCEPTION = os.environ.get("MOVE_AND_PERCEIVE_REASON_EACH", "0") != "0"
_PERCEPTION_DEBUG_NODE = None


def get_perception_debug_node():
    global _PERCEPTION_DEBUG_NODE
    if _PERCEPTION_DEBUG_NODE is not None:
        return _PERCEPTION_DEBUG_NODE

    try:
        import rclpy

        try:
            rclpy.init()
        except:
            pass

        _PERCEPTION_DEBUG_NODE = rclpy.create_node("pycram_perception_debug")
    except ImportError:
        _PERCEPTION_DEBUG_NODE = None
    return _PERCEPTION_DEBUG_NODE


def look_at(location: Pose, robot_world: World):
    vis = VisibilityCostmap(
        minimum_height=1,
        maximum_height=1.3,
        origin=location,
        resolution=0.02,
        width=200,
        height=200,
        world=robot_world,
    )
    return vis

def simulate_perception(
    world: World,
    dispatcher: EventDispatcher,
    context: StatechartContext,
    hsrb: AbstractRobot,
):
    """
    returns a list of visible bodies detected using raytracing
    """
    node = get_perception_debug_node()

    # hsrb = HSRB.from_world(world)
    # context = Context(world=world, robot=hsrb)

    if REASON_WORLD_EACH_PERCEPTION:
        with world.modify_world():
            world_reasoner = WorldReasoner(world)
            world_reasoner.reason()
    else:
        # skip world reasoning: MOVE_AND_PERCEIVE_REASON_EACH=0
        pass



    ####################################################

    visualize = look_at(
        location=Pose(
            Point3(2.3, 8, 1.25),
            orientation=(Quaternion(z=-0.9995140, w=0.03117147)),
        ),
        robot_world=world,
    )

    # print(visualize.map)

    if node is not None:
        camera_details = hsrb.get_default_camera()  # for simulation: use default stats
        if hsrb.name.name == "HSRB":
            camera = world.get_body_by_name("head_rgbd_sensor_link")  # we use head mount instead of default camera
            camera_pose = Pose(
                position=Point3(x=camera.global_pose.x, y=camera.global_pose.y, z=camera.global_pose.z + 0.03),
                orientation=camera.global_pose.quaternion)
            forward_axis = np.asarray(
                camera_details.viewing_direction.to_list(), dtype=float
            ).reshape(-1)[:3]
            alignment_quaternion = Rotation.align_vectors(
                [forward_axis], [np.array([1.0, 0.0, 0.0], dtype=float)]
            )[0].as_quat()
            camera_quaternion = np.asarray(camera_pose.quaternion.to_list(), dtype=float)
            aligned_quaternion = (
                Rotation.from_quat(camera_quaternion) * Rotation.from_quat(alignment_quaternion)
            ).as_quat()
            camera_position = np.asarray(camera_pose.position.to_list(), dtype=float)[:3]
        else:
            camera = camera_details
            camera_pose = camera.root.global_pose
            if hsrb.name.name == "PR2":
                # the default camera frame of the PR2 lies inside its head mount, which
                # hides everything else, so the wide stereo camera frame is used instead
                camera_pose = world.get_body_by_name("wide_stereo_optical_frame").global_pose
            forward_axis = np.asarray(
                camera.viewing_direction.to_list(), dtype=float
            ).reshape(-1)[:3]
            alignment_quaternion = Rotation.align_vectors(
                [forward_axis], [np.array([1.0, 0.0, 0.0], dtype=float)]
            )[0].as_quat()
            camera_quaternion = np.asarray(camera_pose.quaternion.to_list(), dtype=float)
            aligned_quaternion = (
                Rotation.from_quat(camera_quaternion) * Rotation.from_quat(alignment_quaternion)
            ).as_quat()
            camera_position = np.asarray(camera_pose.position.to_list(), dtype=float)[:3]

        raytracer_camera_pose = Pose.from_xyz_quaternion(
            *camera_position,
            *aligned_quaternion,
            reference_frame=camera_pose.reference_frame,
        )

        ray_tracer = RayTracer(world)
        segmentation = ray_tracer.create_segmentation_mask(
            raytracer_camera_pose,
            resolution=CameraResolution(width=128, height=128),
        )
        visible_body_ids = {int(idx) for idx in segmentation[segmentation >= 0].flatten()}
        robot_body_ids = {body.index for body in hsrb.bodies}
        visible_bodies = [
            ray_tracer.index_to_body[idx]
            for idx in sorted(visible_body_ids)
            if idx not in robot_body_ids and idx in ray_tracer.index_to_body
        ]

        CameraVisiblePointsRviz(
            world=world,
            camera_pose=raytracer_camera_pose,
            node=node,
            frame_id=str(world.root.name),
            topic="/debug/camera/visible_points",
            marker_ns="camera_visible_points",
            resolution=128,
            point_scale=0.01,
            show_rays=True,
            ray_stride=12,
            ray_alpha=0.15,
            origin_scale=0.04,
            republish_hz=None,
            clear_existing=True,
        )
        # RViz publish wait sleep
        if RVIZ_PUBLISH_WAIT_SECONDS > 0:
            time.sleep(RVIZ_PUBLISH_WAIT_SECONDS)

        # dispatch perceived bodies event
        dispatcher.trigger_event(visible_bodies, world, context)
        return visible_bodies

if __name__ == '__main__':
    this_world = hsrb_setup_world()
    hsrb = HSRB.from_world(this_world[0])
    context = StatechartContext.with_extensions(
        world=this_world[0], extensions=[RobotAccess(robot=hsrb), StatementGrounding()]
    )
    simulate_perception(this_world[0], this_world[1], context, hsrb)
