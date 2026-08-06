"""Analyze contour data to discover properties and statistics."""

import json
from collections import Counter
from dataclasses import asdict, dataclass
from math import gcd
from pathlib import Path
from typing import Any

import numpy as np

from .data_loader import ContourFeature


@dataclass
class SpatialBounds:
    """Spatial extent of the dataset."""

    min_lon: float
    max_lon: float
    min_lat: float
    max_lat: float

    @property
    def width_degrees(self) -> float:
        """Width in degrees."""
        return self.max_lon - self.min_lon

    @property
    def height_degrees(self) -> float:
        """Height in degrees."""
        return self.max_lat - self.min_lat


@dataclass
class ElevationStats:
    """Statistical summary of elevation values."""

    min_elevation: float
    max_elevation: float
    mean_elevation: float
    median_elevation: float
    std_elevation: float
    unique_count: int
    contour_interval: float
    likely_unit: str


@dataclass
class DataDiscovery:
    """Complete data discovery report."""

    source_file: str
    row_count: int
    elevation_stats: ElevationStats
    spatial_bounds: SpatialBounds
    isoline_types: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            'source_file': self.source_file,
            'row_count': self.row_count,
            'elevation_stats': asdict(self.elevation_stats),
            'spatial_bounds': asdict(self.spatial_bounds),
            'isoline_types': self.isoline_types,
        }

    def save(self, filepath: Path | str) -> None:
        """Save discovery report to JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
        print(f"Discovery report saved to {filepath}")


class ContourAnalyzer:
    """Analyze contour data to discover properties."""

    def __init__(self, features: list[ContourFeature]):
        """Initialize with loaded contour features."""
        self.features = features

    def analyze(self, source_file: str = "") -> DataDiscovery:
        """Run complete data discovery analysis."""
        print("Analyzing contour data...")

        elevation_stats = self._analyze_elevations()
        spatial_bounds = self._calculate_bounds()
        isoline_types = self._count_isoline_types()

        return DataDiscovery(
            source_file=source_file,
            row_count=len(self.features),
            elevation_stats=elevation_stats,
            spatial_bounds=spatial_bounds,
            isoline_types=isoline_types,
        )

    def _analyze_elevations(self) -> ElevationStats:
        """Analyze elevation values."""
        elevations = np.array([f.elevation for f in self.features])

        # Basic statistics
        min_elev = float(np.min(elevations))
        max_elev = float(np.max(elevations))
        mean_elev = float(np.mean(elevations))
        median_elev = float(np.median(elevations))
        std_elev = float(np.std(elevations))

        # Unique elevations and contour interval
        unique_elevations = sorted(set(elevations))
        unique_count = len(unique_elevations)

        # Calculate contour interval (GCD of differences)
        if len(unique_elevations) > 1:
            differences = [
                abs(unique_elevations[i + 1] - unique_elevations[i])
                for i in range(len(unique_elevations) - 1)
            ]
            # Convert to integers for GCD (multiply by 10 to handle decimals)
            int_diffs = [int(d * 10) for d in differences if d > 0]
            if int_diffs:
                contour_interval = gcd(*int_diffs) / 10.0
            else:
                contour_interval = 0.0
        else:
            contour_interval = 0.0

        # Guess units (feet vs meters)
        # Mt. Davidson is ~925 feet or ~282 meters
        if max_elev > 800:
            likely_unit = "feet"
        elif max_elev > 200 and max_elev < 400:
            likely_unit = "meters"
        else:
            likely_unit = "unknown (possibly feet)"

        return ElevationStats(
            min_elevation=min_elev,
            max_elevation=max_elev,
            mean_elevation=mean_elev,
            median_elevation=median_elev,
            std_elevation=std_elev,
            unique_count=unique_count,
            contour_interval=contour_interval,
            likely_unit=likely_unit,
        )

    def _calculate_bounds(self) -> SpatialBounds:
        """Calculate spatial extent from all geometries."""
        all_coords = []
        for feature in self.features:
            coords = list(feature.geometry.coords)
            all_coords.extend(coords)

        lons = [c[0] for c in all_coords]
        lats = [c[1] for c in all_coords]

        return SpatialBounds(
            min_lon=min(lons),
            max_lon=max(lons),
            min_lat=min(lats),
            max_lat=max(lats),
        )

    def _count_isoline_types(self) -> dict[str, int]:
        """Count occurrences of each isoline type."""
        types = [f.isoline_type for f in self.features]
        return dict(Counter(types))
