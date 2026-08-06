"""Compare different projections to find best fit for SF."""

from pyproj import Transformer
import numpy as np

# SF bounding box from data
min_lon, max_lon = -122.517742, -122.356979
min_lat, max_lat = 37.699982, 37.833249

print("Original extent (WGS84):")
print(f"  Longitude: {min_lon:.6f} to {max_lon:.6f} ({max_lon - min_lon:.6f}°)")
print(f"  Latitude: {min_lat:.6f} to {max_lat:.6f} ({max_lat - min_lat:.6f}°)")
print(f"  Aspect ratio (lon/lat): {(max_lon - min_lon) / (max_lat - min_lat):.3f}")

# Test different projections
projections = {
    'UTM Zone 10N': 'EPSG:32610',
    'CA State Plane Zone 3 (meters)': 'EPSG:26943',
    'CA State Plane Zone 3 (feet)': 'EPSG:2227',
    'Web Mercator': 'EPSG:3857',
}

print("\n" + "="*70)
for name, epsg in projections.items():
    try:
        transformer = Transformer.from_crs('EPSG:4326', epsg, always_xy=True)

        # Transform corners
        min_x, min_y = transformer.transform(min_lon, min_lat)
        max_x, max_y = transformer.transform(max_lon, max_lat)

        width = max_x - min_x
        height = max_y - min_y
        aspect = height / width

        print(f"\n{name} ({epsg}):")
        print(f"  X range: {min_x:.1f} to {max_x:.1f} ({width:.1f}m)")
        print(f"  Y range: {min_y:.1f} to {max_y:.1f} ({height:.1f}m)")
        print(f"  Aspect ratio (height/width): {aspect:.3f}")
        print(f"  For 2048px width → {int(2048 * aspect)}px height")

    except Exception as e:
        print(f"\n{name}: ERROR - {e}")

print("\n" + "="*70)
print("\nRecommendation:")
print("For San Francisco, use CA State Plane Zone 3 (EPSG:26943 or EPSG:2227)")
print("This projection is specifically designed for the Bay Area and minimizes distortion.")
