from dataclasses import dataclass

from typing_extensions import Callable

from coraplex.locations.costmaps import Costmap, OccupancyCostmap
from coraplex.locations.locations import CostmapLocation, LocationFilter
from krrood_spatial_math.spatial_types import Point3, Pose, Pose2D


@dataclass(kw_only=True)
class AllowedAreaLocation(LocationFilter):
    """
    The poses of another location that lie inside the bounding box of the allowed area points.
    Without allowed area points, every pose of the other location is allowed.
    """

    allowed_area_points: list[Point3]
    """
    The corner points of the area the poses have to lie in.
    """

    def build_candidate_test(self) -> Callable[[Pose2D], bool]:
        if not self.allowed_area_points:
            return lambda pose: True
        xs = [float(p.x) for p in self.allowed_area_points]
        ys = [float(p.y) for p in self.allowed_area_points]
        min_x, max_x, min_y, max_y = min(xs), max(xs), min(ys), max(ys)
        return lambda pose: min_x <= float(pose.x) <= max_x and min_y <= float(pose.y) <= max_y


@dataclass
class FreeSpaceLocation(CostmapLocation):
    """
    Where the robot's base can stand clear of obstacles around a target.
    """

    target_pose: Pose

    def costmap(self) -> Costmap:
        return OccupancyCostmap.default_map(
            robot=self.robot,
            target=self._in_world(self.target_pose),
            resolution=self.map_resolution,
            cells=self.map_cells,
        )
