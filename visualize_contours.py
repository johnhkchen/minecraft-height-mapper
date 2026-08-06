"""Visualize the actual contour geometries to diagnose shape issues."""

import matplotlib.pyplot as plt
from minecraft_height_mapper.data_loader import ContourDataLoader

# Load the data
print("Loading contours...")
loader = ContourDataLoader('data/Elevation_Contours_20251104.csv')
features = loader.load()

# Create figure
fig, axes = plt.subplots(1, 2, figsize=(16, 8))

# Plot 1: All contours in original CRS (WGS84)
print("Plotting original geometries...")
ax1 = axes[0]
for i, feature in enumerate(features):
    if i % 100 == 0:
        print(f"  Plotting {i}/{len(features)}...")
    coords = list(feature.geometry.coords)
    lons = [c[0] for c in coords]
    lats = [c[1] for c in coords]
    # Color by elevation
    color = plt.cm.terrain(feature.elevation / 915.0)
    ax1.plot(lons, lats, linewidth=0.5, alpha=0.3, color=color)

ax1.set_xlabel('Longitude')
ax1.set_ylabel('Latitude')
ax1.set_title('All Contour Lines (WGS84)\nColored by Elevation')
ax1.set_aspect('equal')
ax1.grid(True, alpha=0.3)

# Plot 2: Sample of contours with elevation labels
print("Plotting elevation samples...")
ax2 = axes[1]
elevations_to_show = [0, 100, 200, 400, 600, 800]
for elev in elevations_to_show:
    # Find contours at this elevation
    matching = [f for f in features if abs(f.elevation - elev) < 2]
    for feature in matching:
        coords = list(feature.geometry.coords)
        lons = [c[0] for c in coords]
        lats = [c[1] for c in coords]
        ax2.plot(lons, lats, linewidth=1.0, alpha=0.7, label=f'{elev} ft')

ax2.set_xlabel('Longitude')
ax2.set_ylabel('Latitude')
ax2.set_title('Sample Contours by Elevation')
ax2.set_aspect('equal')
ax2.grid(True, alpha=0.3)
ax2.legend(loc='upper right')

plt.tight_layout()
plt.savefig('contour_visualization.png', dpi=150, bbox_inches='tight')
print("\nVisualization saved to contour_visualization.png")

# Print spatial extent
all_coords = []
for feature in features:
    all_coords.extend(list(feature.geometry.coords))

lons = [c[0] for c in all_coords]
lats = [c[1] for c in all_coords]

print(f"\nSpatial Extent:")
print(f"  Longitude: {min(lons):.6f} to {max(lons):.6f} ({max(lons) - min(lons):.6f}°)")
print(f"  Latitude: {min(lats):.6f} to {max(lats):.6f} ({max(lats) - min(lats):.6f}°)")
print(f"  Aspect ratio (lon/lat): {(max(lons) - min(lons)) / (max(lats) - min(lats)):.2f}")
