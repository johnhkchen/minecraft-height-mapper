"""Compare the contour coverage vs expected SF peninsula extent."""

import matplotlib.pyplot as plt
from minecraft_height_mapper.data_loader import ContourDataLoader

# Load contours
print("Loading contours...")
loader = ContourDataLoader('data/Elevation_Contours_20251104.csv')
features = loader.load()

# Get all coordinates
all_coords = []
for feature in features:
    all_coords.extend(list(feature.geometry.coords))

lons = [c[0] for c in all_coords]
lats = [c[1] for c in all_coords]

# SF Peninsula reference coordinates (approximate)
sf_landmarks = {
    'Golden Gate Bridge': (-122.4783, 37.8199),
    'Transamerica Pyramid': (-122.4028, 37.7952),
    'Ocean Beach': (-122.5107, 37.7694),
    'Hunters Point': (-122.3733, 37.7272),
    'Treasure Island': (-122.3711, 37.8253),
    'Twin Peaks': (-122.4477, 37.7544),
    'AT&T Park': (-122.3892, 37.7786),
}

# Create plot
fig, ax = plt.subplots(figsize=(12, 10))

# Plot all contour points (small dots)
ax.scatter(lons, lats, c='blue', s=0.1, alpha=0.3, label='Contour data')

# Plot landmarks
for name, (lon, lat) in sf_landmarks.items():
    ax.plot(lon, lat, 'r*', markersize=15, markeredgecolor='black', markeredgewidth=0.5)
    ax.text(lon, lat, f'  {name}', fontsize=9, va='center')

# Show extent of contour data
data_extent = [min(lons), max(lons), min(lats), max(lats)]
ax.plot([data_extent[0], data_extent[1], data_extent[1], data_extent[0], data_extent[0]],
        [data_extent[2], data_extent[2], data_extent[3], data_extent[3], data_extent[2]],
        'g-', linewidth=2, label='Contour data extent')

ax.set_xlabel('Longitude', fontsize=12)
ax.set_ylabel('Latitude', fontsize=12)
ax.set_title('Contour Data Coverage vs SF Landmarks', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)
ax.legend(loc='upper right')
ax.set_aspect('equal')

plt.tight_layout()
plt.savefig('coverage_comparison.png', dpi=150, bbox_inches='tight')
print("Coverage comparison saved to coverage_comparison.png")

print(f"\nData extent:")
print(f"  Longitude: {min(lons):.4f} to {max(lons):.4f}")
print(f"  Latitude: {min(lats):.4f} to {max(lats):.4f}")

print(f"\nLandmarks coverage:")
for name, (lon, lat) in sf_landmarks.items():
    in_bounds = (min(lons) <= lon <= max(lons)) and (min(lats) <= lat <= max(lats))
    status = "✓ Included" if in_bounds else "✗ Outside extent"
    print(f"  {name}: {status}")
