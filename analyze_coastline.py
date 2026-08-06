"""Analyze the heightmap to see if SF peninsula shape is visible."""

import numpy as np
from PIL import Image
import matplotlib.pyplot as plt

# Load the State Plane heightmap
img = Image.open('sf_heightmap_stateplane.png')
data = np.array(img, dtype=np.uint16)

print(f"Heightmap shape: {data.shape}")
print(f"Value range: {data.min()} to {data.max()}")

# Convert back to elevation (reverse the normalization)
# Original range: -40 to 915 feet
min_elev = -40.0
max_elev = 915.0
elevations = (data / 65535.0) * (max_elev - min_elev) + min_elev

print(f"\nElevation statistics:")
print(f"  Min: {elevations.min():.1f} ft")
print(f"  Max: {elevations.max():.1f} ft")
print(f"  Mean: {elevations.mean():.1f} ft")
print(f"  Median: {np.median(elevations):.1f} ft")

# Count pixels at different elevation ranges
ocean_pixels = np.sum(elevations < -35)  # Likely ocean (fill value)
sea_level = np.sum((elevations >= -35) & (elevations < 20))
low_land = np.sum((elevations >= 20) & (elevations < 100))
hills = np.sum((elevations >= 100) & (elevations < 400))
high_peaks = np.sum(elevations >= 400)

total = data.size
print(f"\nElevation distribution:")
print(f"  Ocean/Bay (< -35 ft): {ocean_pixels:,} pixels ({100*ocean_pixels/total:.1f}%)")
print(f"  Sea level (-35 to 20 ft): {sea_level:,} pixels ({100*sea_level/total:.1f}%)")
print(f"  Low land (20-100 ft): {low_land:,} pixels ({100*low_land/total:.1f}%)")
print(f"  Hills (100-400 ft): {hills:,} pixels ({100*hills/total:.1f}%)")
print(f"  High peaks (400+ ft): {high_peaks:,} pixels ({100*high_peaks/total:.1f}%)")

# Create multi-panel visualization
fig, axes = plt.subplots(2, 3, figsize=(18, 12))

# 1. Raw heightmap
axes[0, 0].imshow(data, cmap='gray')
axes[0, 0].set_title('Raw 16-bit Heightmap')
axes[0, 0].axis('off')

# 2. Enhanced contrast (percentile-based)
vmin, vmax = np.percentile(elevations, [2, 98])
axes[0, 1].imshow(elevations, cmap='terrain', vmin=vmin, vmax=vmax)
axes[0, 1].set_title(f'Enhanced Contrast\n({vmin:.0f} to {vmax:.0f} ft)')
axes[0, 1].axis('off')

# 3. Ocean vs Land mask
land_mask = elevations > -35  # Above likely ocean fill value
axes[0, 2].imshow(land_mask, cmap='RdYlGn')
axes[0, 2].set_title('Land Mask\n(Green = Land, Red = Water)')
axes[0, 2].axis('off')

# 4. Elevation zones (color-coded)
elevation_zones = np.zeros_like(elevations)
elevation_zones[elevations < -35] = 0  # Ocean
elevation_zones[(elevations >= -35) & (elevations < 50)] = 1  # Sea level
elevation_zones[(elevations >= 50) & (elevations < 200)] = 2  # Low hills
elevation_zones[(elevations >= 200) & (elevations < 500)] = 3  # Hills
elevation_zones[elevations >= 500] = 4  # Peaks

from matplotlib.colors import ListedColormap
colors = ['#003366', '#90EE90', '#FFD700', '#FF8C00', '#8B4513']
cmap = ListedColormap(colors)
im = axes[1, 0].imshow(elevation_zones, cmap=cmap)
axes[1, 0].set_title('Elevation Zones')
axes[1, 0].axis('off')

# Add colorbar
cbar = plt.colorbar(im, ax=axes[1, 0], orientation='horizontal', pad=0.05, fraction=0.046)
cbar.set_ticks([0.4, 1.2, 2, 2.8, 3.6])
cbar.set_ticklabels(['Ocean', 'Sea Level', 'Low Hills', 'Hills', 'Peaks'])

# 5. Contour overlay
axes[1, 1].imshow(elevations, cmap='gray')
contour_levels = [0, 100, 200, 400, 600, 800]
CS = axes[1, 1].contour(elevations, levels=contour_levels, colors='red', linewidths=0.5, alpha=0.7)
axes[1, 1].clabel(CS, inline=True, fontsize=8)
axes[1, 1].set_title('Heightmap with Elevation Contours')
axes[1, 1].axis('off')

# 6. Hillshade (3D relief)
from matplotlib.colors import LightSource
ls = LightSource(azdeg=315, altdeg=45)
data_norm = (elevations - elevations.min()) / (elevations.max() - elevations.min())
hillshade = ls.hillshade(data_norm, vert_exag=3, dx=1, dy=1)
axes[1, 2].imshow(hillshade, cmap='gray')
axes[1, 2].set_title('Hillshade (3D Relief)\nVert. Exag: 3x')
axes[1, 2].axis('off')

plt.tight_layout()
plt.savefig('coastline_analysis.png', dpi=150, bbox_inches='tight')
print("\nVisualization saved to coastline_analysis.png")

# Check specific regions
print("\n" + "="*70)
print("Checking if peninsula shape is visible...")
print("\nIf 'Land Mask' shows the SF peninsula + Treasure Island,")
print("then the data is correct but just very dark in the main heightmap.")
