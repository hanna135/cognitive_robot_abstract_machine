from tarec.coraplex_resources import CoraplexResourceDirectory
from coraplex.plans.context_extensions import RobotAccess, StatementGrounding
from coraplex.robot_plans.actions.core.navigation import NavigateAction
from coraplex.robot_plans.actions.core.robot_body import ParkArmsAction
from tarec.classes_and_methods.helper_classes_and_methods import Plan
from semantic_digital_twin.adapters.mesh import STLParser
from semantic_digital_twin.reasoning.world_reasoner import WorldReasoner
from krrood_spatial_math.spatial_types import Point3, Quaternion, Pose2D
from krrood_spatial_math.spatial_types import Pose, HomogeneousTransformationMatrix
from semantic_digital_twin.robots.hsrb import HSRB
from cramph.context import StatechartContext
from tarec.hsrb_setup_world import hsrb_setup_world



#------------------ standard setup -------------------------------------------------------------------------------------
world = hsrb_setup_world()[0]

spoon = STLParser(
    str(CoraplexResourceDirectory.OBJECTS / "spoon.stl")
).create_world()
bowl = STLParser(
    str(CoraplexResourceDirectory.OBJECTS / "bowl.stl")
).create_world()

with world.modify_world():
    world.merge_world_at_pose(
        bowl,
        HomogeneousTransformationMatrix.from_xyz_quaternion(
            2.4, 2.2, 1, reference_frame=world.root
        ),
    )



try:
    import rclpy
    try:
        rclpy.init()
    except:
        pass
    from semantic_digital_twin.adapters.ros.visualization.viz_marker import (
        VizMarkerPublisher,
    )

    node = rclpy.create_node("viz_marker")
    v = VizMarkerPublisher(_world=world, node=node)
except ImportError:
    node = None

hsrb = HSRB.from_world(world)
context = StatechartContext.with_extensions(
    world=world, extensions=[RobotAccess(robot=hsrb), StatementGrounding()]
)

with world.modify_world():
    world_reasoner = WorldReasoner(world)
    world_reasoner.reason()


# get coordinates from publish point in rviz2
plan_drive_around = Plan(
    actions=[
        ParkArmsAction(arms=hsrb.all_arms),
        # kitchen counter
        NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(1.677089, -0.91819, 0), orientation=(Quaternion(z=-0.673775, w=0.7389362)),
                                            reference_frame=world.root))),
        NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(3.099597, -0.897218, 0), orientation=(Quaternion(z=-0.679143, w=0.734005727)),
                                 reference_frame=world.root))),

        # high kitchen counter
        NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(3.393497, -0.3331599, 0), orientation=(Quaternion(z=0.748984068, w=0.6625880)),
                                 reference_frame=world.root))),
        NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(4.839765, -0.061004, 0), orientation=(Quaternion(z=0.7564081, w=0.654099959)),
                                 reference_frame=world.root))),

        # transition point to not drive through counter
        NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(1.777967, -0.090250, 0), orientation=(Quaternion(z=0.900024, w=0.435840186)),
                                 reference_frame=world.root))),

        # pc desk
        NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(1.0679969, 1.530962, 0), orientation=(Quaternion(z=-0.9981287, w=0.0611478)),
                                                reference_frame=world.root))),
        # popcorn table
        NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(1.09943246, 5.53489685, 0), orientation=(Quaternion(z=0.7474030, w=0.6643709)),
                                                reference_frame=world.root))),

        # transition point to not drive in wall
        NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(1.7850532, 3.3190565, 0), orientation=(Quaternion(z=0.1006678, w=0.99492009)),
                                                reference_frame=world.root))),

        # sofa table
        NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(3.57369399, 3.0707988, 0), orientation=(Quaternion(z=0.0701156, w=0.99753887)),
                                 reference_frame=world.root))),

        # living room table
        NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(3.2095706, 6.522722, 0), orientation=(Quaternion(z=-0.9995140, w=0.03117147)),
                                 reference_frame=world.root))),

        # shelf
        NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(3.3593473, 5.40832, 0), orientation=(Quaternion(z=0.0721225, w=0.997395779)),
                                 reference_frame=world.root))),

    ],
    context=context,
)

plan_drive_around.perform()