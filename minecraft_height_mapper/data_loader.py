"""Load and parse elevation contour data from CSV with WKT geometries."""

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

from shapely import wkt
from shapely.geometry import LineString


@dataclass
class ContourFeature:
    """Represents a single contour line feature."""

    objectid: int
    elevation: float
    geometry: LineString
    isoline_type: str
    shape_length: float


class ContourDataLoader:
    """Load elevation contour data from CSV files."""

    def __init__(self, filepath: Path | str):
        """Initialize the loader with a CSV file path."""
        self.filepath = Path(filepath)
        self._validate_file()

    def _validate_file(self) -> None:
        """Validate that the file exists and is readable."""
        if not self.filepath.exists():
            raise FileNotFoundError(f"File not found: {self.filepath}")
        if not self.filepath.is_file():
            raise ValueError(f"Path is not a file: {self.filepath}")

    def load(self) -> list[ContourFeature]:
        """Load all contour features from the CSV file."""
        features = list(self.iter_features())
        print(f"Loaded {len(features)} contour features")
        return features

    def iter_features(self) -> Iterator[ContourFeature]:
        """Iterate over contour features, parsing WKT geometries."""
        with open(self.filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            # Validate expected columns
            expected_cols = {'OBJECTID', 'ELEVATION', 'the_geom', 'ISOLINE_TY', 'SHAPE__Len'}
            if not expected_cols.issubset(reader.fieldnames or []):
                raise ValueError(f"CSV missing expected columns. Found: {reader.fieldnames}")

            for row_num, row in enumerate(reader, start=2):  # start=2 because header is row 1
                try:
                    feature = self._parse_row(row)
                    yield feature
                except Exception as e:
                    print(f"Warning: Failed to parse row {row_num}: {e}")
                    continue

    def _parse_row(self, row: dict) -> ContourFeature:
        """Parse a single CSV row into a ContourFeature."""
        # Parse geometry from WKT
        geom_wkt = row['the_geom']
        geometry = wkt.loads(geom_wkt)

        if not isinstance(geometry, LineString):
            raise ValueError(f"Expected LineString, got {type(geometry).__name__}")

        # Remove comma separators from numeric fields before parsing
        objectid_str = row['OBJECTID'].replace(',', '')
        elevation_str = row['ELEVATION'].replace(',', '')
        shape_len_str = row['SHAPE__Len'].replace(',', '')

        return ContourFeature(
            objectid=int(objectid_str),
            elevation=float(elevation_str),
            geometry=geometry,
            isoline_type=row['ISOLINE_TY'],
            shape_length=float(shape_len_str)
        )
