from tarec.coraplex_resources import CoraplexResourceDirectory

import rustworkx

from tarec.actions.predicate_mock import misplaced
from tarec.actions.random_location_generator import random_location_list, \
    pose_to_homogeneous_transformation_matrix_from_xyz_quaternion
from tarec.classes_and_methods.tasks import PutAwayObjectTask, SetTableTask, CleanTableTask
from krrood.entity_query_language.factories import variable
from coraplex.locations.locations import ReachabilityLocation
from coraplex.plans.context_extensions import RobotAccess, StatementGrounding
from coraplex.plans.plan_transformation import PlanRewriting
from coraplex.robot_plans.actions.composite.utils.rviz import CostmapHeatmapRviz
from coraplex.robot_plans.actions.core.navigation import NavigateAction
from coraplex.robot_plans.actions.core.robot_body import ParkArmsAction
from coraplex.robot_plans.plan_transformations import WriteTheOdometryInsteadOfDriving
from tarec.actions.locations import AllowedAreaLocation
from tarec.classes_and_methods.helper_classes_and_methods import Plan
from semantic_digital_twin.adapters.mesh import STLParser
from semantic_digital_twin.datastructures.prefixed_name import PrefixedName
from semantic_digital_twin.exceptions import PointOccupiedError
from semantic_digital_twin.reasoning.world_reasoner import WorldReasoner
from semantic_digital_twin.robots.robot_parts import EndEffector
from semantic_digital_twin.semantic_annotations.mixins import HasSupportingSurface
from semantic_digital_twin.semantic_annotations.semantic_annotations import Bowl, Spoon, Bottle, Cup, ShelfLayer, \
    CounterTop
from krrood_spatial_math.spatial_types import Point3, Quaternion
from krrood_spatial_math.spatial_types import Pose, HomogeneousTransformationMatrix, Pose2D
from semantic_digital_twin.robots.hsrb import HSRB
from cramph.context import StatechartContext
from tarec.hsrb_setup_world import hsrb_setup_world
from tarec.classes_and_methods.helper_classes_and_methods import Environment

#------------------ standard setup -------------------------------------------------------------------------------------
world, dispatcher = hsrb_setup_world(Environment.SuturoApartmentLab, robot=HSRB)



bowl = STLParser(
    str(CoraplexResourceDirectory.OBJECTS / "bowl.stl")
).create_world()

spoon = STLParser(
    str(CoraplexResourceDirectory.OBJECTS / "spoon.stl")
).create_world()

pitcher = STLParser(
str(CoraplexResourceDirectory.OBJECTS / "Static_MilkPitcher.stl")
).create_world()

coke = STLParser(
str(CoraplexResourceDirectory.OBJECTS / "Static_CokeBottle.stl")
).create_world()

jeroen_cup = STLParser(
str(CoraplexResourceDirectory.OBJECTS / "jeroen_cup.stl")
).create_world()

locs = random_location_list(world, 10)


with world.modify_world():
    world.merge_world_at_pose(
        bowl,
        pose_to_homogeneous_transformation_matrix_from_xyz_quaternion(Pose(Point3(x=2, y=-1.6, z=0.57)), world),
    )
    world.merge_world_at_pose(
        spoon,
        pose_to_homogeneous_transformation_matrix_from_xyz_quaternion(Pose(Point3(x=3, y=1, z=0.82)), world),
    )
    world.merge_world_at_pose(
        pitcher,
        pose_to_homogeneous_transformation_matrix_from_xyz_quaternion(locs[2], world),
    )
    world.merge_world_at_pose(
        coke,
        pose_to_homogeneous_transformation_matrix_from_xyz_quaternion(locs[3], world),
    )
    world.merge_world_at_pose(
        jeroen_cup,
        pose_to_homogeneous_transformation_matrix_from_xyz_quaternion(locs[4], world),
    )

# the merged bodies can only be looked up once the merge block has ended
with world.modify_world():
    world.add_semantic_annotations(
        [
            Bowl(root=world.get_body_by_name("bowl.stl"), name=PrefixedName("bowl.stl")),
            Spoon(root=world.get_body_by_name("spoon.stl"), name=PrefixedName("spoon.stl")),
            Bottle(root=world.get_body_by_name("Static_MilkPitcher.stl"), name=PrefixedName("Static_MilkPitcher.stl")),
            Bottle(root=world.get_body_by_name("Static_CokeBottle.stl"), name=PrefixedName("Static_CokeBottle.stl")),
            Cup(root=world.get_body_by_name("jeroen_cup.stl"), name=PrefixedName("jeroen_cup.stl")),
        ]
    )
    # world.add_semantic_annotations(
    #     [
    #         ShelfLayer(root=world.get_body_by_name("shelf_1"), name=PrefixedName("shelf_1")),
    #         ShelfLayer(root=world.get_body_by_name("shelf_2"), name=PrefixedName("shelf_2"))
    #
    #     ]
    # )
    supporting_surfaces = []
    supporting_surfaces.append(world.get_semantic_annotation_by_name("shelf_1"))
    supporting_surfaces.append(world.get_semantic_annotation_by_name("shelf_2"))
    supporting_surfaces.append(world.get_semantic_annotation_by_name("counterTop"))
    supporting_surfaces.append(world.get_semantic_annotation_by_name("table"))
    supporting_surfaces.append(world.get_semantic_annotation_by_name("lowerTable"))
    supporting_surfaces.append(world.get_semantic_annotation_by_name("desk"))
    supporting_surfaces.append(world.get_semantic_annotation_by_name("cooking_table"))
    supporting_surfaces.append(world.get_semantic_annotation_by_name("dining_table"))

    for surface in supporting_surfaces:
        if isinstance(surface, HasSupportingSurface):
            surface.calculate_supporting_surface()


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
teleport_context = StatechartContext.with_extensions(
    world=world,
    extensions=[
        RobotAccess(robot=hsrb),
        StatementGrounding(),
        PlanRewriting(transformations=[WriteTheOdometryInsteadOfDriving()]),
    ],
)

with world.modify_world():
    world_reasoner = WorldReasoner(world)
    world_reasoner.reason()


# get coordinates from publish point in rviz2
plan_driving = [Plan(actions=[ParkArmsAction(arms=hsrb.all_arms)], context=context),

        # kitchen counter
        Plan(actions=[NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(1.677089, -0.91819, 0), orientation=(Quaternion(z=-0.673775, w=0.7389362)),
                                reference_frame=world.root)))], context=context),
        Plan(actions=[NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(3.099597, -0.897218, 0), orientation=(Quaternion(z=-0.679143, w=0.734005727)),
                                 reference_frame=world.root)))], context=context),

        # high kitchen counter
        Plan(actions=[NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(3.393497, -0.3331599, 0), orientation=(Quaternion(z=0.748984068, w=0.6625880)),
                                 reference_frame=world.root)))], context=context),
        Plan(actions=[NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(4.839765, -0.061004, 0), orientation=(Quaternion(z=0.7564081, w=0.654099959)),
                                 reference_frame=world.root)))], context=context),

        # transition point to not drive through counter
        Plan(actions=[NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(1.777967, -0.090250, 0), orientation=(Quaternion(z=0.900024, w=0.435840186)),
                                 reference_frame=world.root)))], context=context),

        # pc desk
        Plan(actions=[NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(1.0679969, 1.530962, 0), orientation=(Quaternion(z=-0.9981287, w=0.0611478)),
                                                reference_frame=world.root)))], context=context),

        # popcorn table
        Plan(actions=[NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(1.09943246, 5.53489685, 0), orientation=(Quaternion(z=0.7474030, w=0.6643709)),
                                                reference_frame=world.root)))], context=context),

        # transition point to not drive in wall
        Plan(actions=[NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(1.7850532, 3.3190565, 0), orientation=(Quaternion(z=0.1006678, w=0.99492009)),
                                                reference_frame=world.root)))], context=context),

        # sofa table
        Plan(actions=[NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(3.57369399, 3.0707988, 0), orientation=(Quaternion(z=0.0701156, w=0.99753887)),
                                 reference_frame=world.root)))], context=context),

        # living room table
        Plan(actions=[NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(3.2095706, 6.522722, 0), orientation=(Quaternion(z=-0.9995140, w=0.03117147)),
                                 reference_frame=world.root)))], context=context),

        # shelf
        Plan(actions=[NavigateAction(
            planar_goal_pose=Pose2D.from_pose(Pose(Point3(3.3593473, 5.40832, 0), orientation=(Quaternion(z=0.0721225, w=0.997395779)),
                                 reference_frame=world.root)))], context=context),
        ]

# def navigate_to_reach(object_body):
#     gcs = navigation_map_at_target(target=object_body)
#
#     arm = Arms.LEFT
#
#     min_p = object_body.collision.min_point
#     max_p = object_body.collision.max_point
#
#     x = min_p.x - 0.05
#     y = (min_p.y + max_p.y) / 2
#     z = (min_p.z + max_p.z) / 2
#
#     pre_grasp_pose = Pose.from_xyz_rpy(
#         x=x, y=y, z=z, reference_frame=object_body
#     )
#
#     # Find a node in free space that is near the pre-grasp pose.
#     target_node = gcs.node_of_point(pre_grasp_pose.position)
#     if target_node is None:
#         raise PointOccupiedError(
#            world.transform(pre_grasp_pose, world.root).position
#         )
#
#     gcs = gcs.create_subgraph(
#         list(
#             rustworkx.node_connected_component(
#                 gcs.graph, gcs.box_to_index_map[target_node]
#             )
#         )
#     )
#
#     reach_query = underspecified(MoveToReach)(
#         target_pose_offset_robot=underspecified(Pose2D)(
#             x=..., y=..., yaw=..., reference_frame=None
#         ),
#         hip_rotation=0.0,
#         target_pose_end_effector=pre_grasp_pose,
#         grasp_description=underspecified(GraspDescription)(
#             approach_direction=ApproachDirection.FRONT,
#             vertical_alignment=VerticalAlignment.NoAlignment,
#             end_effector=variable(EndEffector, world.semantic_annotations),
#             rotate_gripper=False,
#         ),
#     )
#
#     where_condition = translate_free_space_to_where_condition(
#         gcs.free_space_event,
#         reach_query.expression,
#         x_variable_name="MoveToReach.target_pose_offset_robot.x",
#         y_variable_name="MoveToReach.target_pose_offset_robot.y",
#     )
#
#     reach_action = reach_query.where(where_condition)
#
#
#     plan = execute_single(reach_action, context=context)
#     with simulated_robot:
#         plan.perform()
#


test_task = "set_table_task_dining_table"

dispatcher.correct_location_tableware_dirty = world.get_semantic_annotation_by_name("counterTop")
dispatcher.correct_location_tableware_clean = world.get_semantic_annotation_by_name("desk")
dispatcher.correct_location_food = world.get_semantic_annotation_by_name("table")
dispatcher.correct_location_drinks = world.get_semantic_annotation_by_name("desk")
dispatcher.correct_location_all_other_items = world.get_semantic_annotation_by_name("shelf_1")

dispatcher.dining_table = world.get_semantic_annotation_by_name("dining_table")

surface_cache = {}
cL = AllowedAreaLocation(
    location=ReachabilityLocation(
        target_pose=world.get_body_by_name("jeroen_cup.stl").global_pose,
        arm=hsrb.all_arms[0],
        context=context,
    ),
    allowed_area_points=[
        Point3(x=0.3, y=-2.0, z=0.0),
        Point3(x=5.45, y=-1.69, z=0.0),
        Point3(x=4.0, y=6.45, z=0.0),
        Point3(x=-0.6, y=6.03, z=0.0),
    ],
)
costmap = cL.location.costmap()
costmap_viz = CostmapHeatmapRviz(
    costmap,
    node=node,
    topic="costmap_heatmap",
    frame_id=str(world.root.name),
    sample_stride=2,
    min_normalized_value=0.0,
    republish_hz=None,  # publish once, no ROS spin needed
)
pickup_pose = cL.ground()
Plan(
    actions=[NavigateAction(planar_goal_pose=pickup_pose)],
    context=teleport_context,
).perform()
# navigate_to_reach(world.get_body_by_name("bowl.stl"))
# for plan in plan_driving:
#     plan.perform()
#     simulate_perception(world, dispatcher, context, hsrb)
dispatcher.trigger_event([world.get_body_by_name("bowl.stl"), world.get_body_by_name("spoon.stl")], world, context)
task1 = None

for task in dispatcher.activated_tasks:
    if task.name == test_task:
        task1=task
