"""Interpolate elevation between contour lines using TIN/Delaunay triangulation."""

import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import Delaunay


class ContourInterpolator:
    """Interpolate continuous elevation surface from contour lines."""

    def __init__(self, points: np.ndarray, elevations: np.ndarray):
        """
        Initialize interpolator with sampled contour points.

        Args:
            points: Nx2 array of [x, y] coordinates in projected CRS
            elevations: N-length array of elevation values
        """
        self.points = points
        self.elevations = elevations
        self._interpolator = None
        self._build_interpolator()

    def _build_interpolator(self) -> None:
        """Build Delaunay triangulation and linear interpolator."""
        print("Building Delaunay triangulation...")

        # Create triangulation
        try:
            tri = Delaunay(self.points)
            print(f"Created triangulation with {len(tri.simplices)} triangles")
        except Exception as e:
            raise RuntimeError(f"Failed to create Delaunay triangulation: {e}")

        # Create linear interpolator
        self._interpolator = LinearNDInterpolator(tri, self.elevations)
        print("Interpolator ready")

    def interpolate_grid(
        self, x_coords: np.ndarray, y_coords: np.ndarray, fill_value: float | None = None
    ) -> np.ndarray:
        """
        Interpolate elevation values on a regular grid.

        Args:
            x_coords: 1D array of x coordinates
            y_coords: 1D array of y coordinates
            fill_value: Value for points outside triangulation (default: min elevation)

        Returns:
            2D array of interpolated elevations with shape (len(y_coords), len(x_coords))
        """
        if fill_value is None:
            fill_value = float(np.min(self.elevations))

        # Create meshgrid
        X, Y = np.meshgrid(x_coords, y_coords)

        # Flatten for interpolation
        points_grid = np.column_stack([X.ravel(), Y.ravel()])

        print(f"Interpolating {len(points_grid)} grid points...")

        # Interpolate
        elevations_flat = self._interpolator(points_grid)

        # Fill NaN values (points outside triangulation)
        nan_mask = np.isnan(elevations_flat)
        nan_count = np.sum(nan_mask)
        if nan_count > 0:
            print(f"Filling {nan_count} points outside triangulation with {fill_value}")
            elevations_flat[nan_mask] = fill_value

        # Reshape to 2D grid
        elevations_grid = elevations_flat.reshape(len(y_coords), len(x_coords))

        return elevations_grid


class GridGenerator:
    """Generate regular grid coordinates for rasterization."""

    @staticmethod
    def create_grid(
        min_x: float,
        max_x: float,
        min_y: float,
        max_y: float,
        width_pixels: int,
        height_pixels: int | None = None,
    ) -> tuple[np.ndarray, np.ndarray]:
        """
        Create regular grid coordinates.

        Args:
            min_x, max_x: X bounds in projected coordinates
            min_y, max_y: Y bounds in projected coordinates
            width_pixels: Number of pixels in x direction
            height_pixels: Number of pixels in y direction (default: calculated to maintain aspect ratio)

        Returns:
            Tuple of (x_coords, y_coords) as 1D arrays
        """
        # Calculate aspect ratio
        aspect_ratio = (max_y - min_y) / (max_x - min_x)

        # Calculate height if not provided
        if height_pixels is None:
            height_pixels = int(width_pixels * aspect_ratio)

        print(f"Creating grid: {width_pixels}x{height_pixels} pixels")

        # Create coordinate arrays
        # X: west to east (left to right in image)
        x_coords = np.linspace(min_x, max_x, width_pixels)
        # Y: north to south (top to bottom in image) - REVERSED from geographic coords
        y_coords = np.linspace(max_y, min_y, height_pixels)

        meters_per_pixel_x = (max_x - min_x) / width_pixels
        meters_per_pixel_y = (max_y - min_y) / height_pixels

        print(f"Resolution: {meters_per_pixel_x:.2f}m x {meters_per_pixel_y:.2f}m per pixel")

        return x_coords, y_coords
