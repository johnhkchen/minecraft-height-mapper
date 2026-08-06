"""Handle coordinate system transformations and geometry processing."""

from dataclasses import dataclass

import numpy as np
from pyproj import Transformer
from shapely.geometry import LineString

from .data_loader import ContourFeature


@dataclass
class ProjectedBounds:
    """Spatial bounds in projected coordinates (meters)."""

    min_x: float
    max_x: float
    min_y: float
    max_y: float

    @property
    def width(self) -> float:
        """Width in meters."""
        return self.max_x - self.min_x

    @property
    def height(self) -> float:
        """Height in meters."""
        return self.max_y - self.min_y


class GeometryProcessor:
    """Process geometries and handle coordinate transformations."""

    def __init__(self, source_crs: str = "EPSG:4326", target_crs: str = "EPSG:26943"):
        """
        Initialize geometry processor.

        Args:
            source_crs: Source coordinate system (default WGS84)
            target_crs: Target projected CRS (default CA State Plane Zone 3 for SF Bay Area)
        """
        self.source_crs = source_crs
        self.target_crs = target_crs
        self.transformer = Transformer.from_crs(source_crs, target_crs, always_xy=True)

    def project_features(self, features: list[ContourFeature]) -> list[ContourFeature]:
        """
        Project all features to target CRS.

        Returns new ContourFeature objects with projected geometries.
        """
        print(f"Projecting {len(features)} features from {self.source_crs} to {self.target_crs}...")

        projected_features = []
        for feature in features:
            projected_geom = self._project_linestring(feature.geometry)

            # Create new feature with projected geometry
            projected_feature = ContourFeature(
                objectid=feature.objectid,
                elevation=feature.elevation,
                geometry=projected_geom,
                isoline_type=feature.isoline_type,
                shape_length=feature.shape_length,
            )
            projected_features.append(projected_feature)

        return projected_features

    def _project_linestring(self, linestring: LineString) -> LineString:
        """Project a single LineString geometry."""
        coords = list(linestring.coords)
        lons, lats = zip(*coords)

        # Transform coordinates
        xs, ys = self.transformer.transform(lons, lats)

        # Create new LineString with projected coordinates
        return LineString(zip(xs, ys))

    def calculate_projected_bounds(self, features: list[ContourFeature]) -> ProjectedBounds:
        """Calculate spatial bounds of projected features."""
        all_coords = []
        for feature in features:
            coords = list(feature.geometry.coords)
            all_coords.extend(coords)

        xs = [c[0] for c in all_coords]
        ys = [c[1] for c in all_coords]

        return ProjectedBounds(
            min_x=min(xs),
            max_x=max(xs),
            min_y=min(ys),
            max_y=max(ys),
        )

    def sample_contour_points(
        self, features: list[ContourFeature], sample_density: float = 10.0
    ) -> tuple[np.ndarray, np.ndarray]:
        """
        Sample points along contour lines for interpolation.

        Args:
            features: List of contour features (should be projected)
            sample_density: Approximate spacing between samples in meters

        Returns:
            Tuple of (points, elevations) where points is Nx2 array of [x, y]
        """
        print(f"Sampling contour points with density {sample_density}m...")

        all_points = []
        all_elevations = []

        for feature in features:
            line = feature.geometry
            line_length = line.length

            # Calculate number of samples based on length
            num_samples = max(2, int(line_length / sample_density))

            # Sample points along the line
            for i in range(num_samples):
                fraction = i / (num_samples - 1) if num_samples > 1 else 0.5
                point = line.interpolate(fraction, normalized=True)
                all_points.append([point.x, point.y])
                all_elevations.append(feature.elevation)

        points = np.array(all_points)
        elevations = np.array(all_elevations)

        print(f"Sampled {len(points)} points from {len(features)} contour lines")
        return points, elevations
