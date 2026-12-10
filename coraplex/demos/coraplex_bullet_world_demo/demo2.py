import os
import threading
import time
import numpy as np

from cramph.context import StatechartContext
from coraplex.locations.costmaps import VisibilityCostmap
from coraplex.plans.context_extensions import RobotAccess, StatementGrounding
from coraplex.robot_plans.actions.composite.utils.rviz import CameraVisiblePointsRviz
from coraplex.robot_plans.actions.composite.transporting import TransportAction
from coraplex.robot_plans.actions.core.robot_body import ParkArmsAction, MoveTorsoAction
from scipy.spatial.transform import Rotation

from coraplex.testing import setup_world
from semantic_digital_twin.adapters.mesh import STLParser
from semantic_digital_twin.datastructures.camera_resolution import CameraResolution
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

world = setup_world()

spoon = STLParser(
    os.path.join(
        os.path.dirname(__file__), "..", "..", "resources", "objects", "spoon.stl"
    )
).create_world()
bowl = STLParser(
    os.path.join(
        os.path.dirname(__file__), "..", "..", "resources", "objects", "bowl.stl"
    )
).create_world()

with world.modify_world():
    world.merge_world_at_pose(
        bowl,
        HomogeneousTransformationMatrix.from_xyz_quaternion(
            2.4, 2.2, 1, reference_frame=world.root
        ),
    )
    connection = FixedConnection(
        parent=world.get_body_by_name("cabinet10_drawer_top"), child=spoon.root
    )
    world.merge_world(spoon, connection)


node = None
executor = None
executor_thread = None
try:
    import rclpy
    from rclpy.executors import SingleThreadedExecutor
    from semantic_digital_twin.adapters.ros.visualization.viz_marker import (
        VizMarkerPublisher,
    )

    rclpy.init()
    node = rclpy.create_node("pycram_bullet_world_demo")
    executor = SingleThreadedExecutor()
    executor.add_node(node)
    executor_thread = threading.Thread(
        target=executor.spin, daemon=True, name="pycram-demo-rclpy-executor"
    )
    executor_thread.start()

    TFPublisher(_world=world, node=node)
    VizMarkerPublisher(_world=world, node=node)
except ImportError:
    pass

pr2 = PR2.from_world(world)
context = StatechartContext.with_extensions(
    world=world, extensions=[RobotAccess(robot=pr2), StatementGrounding()]
)

with world.modify_world():
    world_reasoner = WorldReasoner(world)
    world_reasoner.reason()
    world.add_semantic_annotations(
        [
            Bowl(root=world.get_body_by_name("bowl.stl")),
            Spoon(root=world.get_body_by_name("spoon.stl")),
        ]
    )
    world.add_semantic_annotation(
        Drawer(
            root=world.get_body_by_name("cabinet10_drawer_top"),
            handle=Handle(root=world.get_body_by_name("handle_cab10_t")),
        )
    )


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


visualize = look_at(
    location=Pose(
        Point3(2.3, 8, 1.25),
        orientation=(Quaternion(z=-0.9995140, w=0.03117147)),
    ),
    robot_world=world,
)

print(visualize.map)

if node is not None:
    camera = pr2.get_default_camera()
    # the default camera frame of the PR2 lies inside its head mount, which hides
    # everything else, so the wide stereo camera frame is used instead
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
    robot_body_ids = {body.index for body in pr2.bodies}
    visible_bodies = [
        ray_tracer.index_to_body[idx]
        for idx in sorted(visible_body_ids)
        if idx not in robot_body_ids and idx in ray_tracer.index_to_body
    ]
    print("Visible bodies from default camera:")
    for body in visible_bodies:
        print(f" - {body.name}")

    CameraVisiblePointsRviz(
        world=world,
        camera_pose=raytracer_camera_pose,
        node=node,
        frame_id=str(world.root.name),
        topic="/debug/camera/visible_points",
        resolution=128,
        point_scale=0.01,
        show_rays=True,
        ray_stride=12,
        ray_alpha=0.15,
        origin_scale=0.04,
        republish_hz=2.0,
    )

try:
    while node is not None and rclpy.ok():
        time.sleep(0.1)
except KeyboardInterrupt:
    pass
finally:
    if executor is not None:
        executor.shutdown()
    if node is not None:
        node.destroy_node()
    if executor_thread is not None:
        executor_thread.join(timeout=2.0)
    if "rclpy" in globals() and rclpy.ok():
        rclpy.shutdown()