"""Create a clear coastline outline visualization."""

import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from scipy import ndimage

# Load heightmap
img = Image.open('sf_heightmap_stateplane.png')
data = np.array(img, dtype=np.uint16)

# Convert to elevations
min_elev, max_elev = -40.0, 915.0
elevations = (data / 65535.0) * (max_elev - min_elev) + min_elev

# Create land/water mask (threshold at -35 ft to account for fill value)
is_land = elevations > -35

# Find coastline using edge detection
from scipy.ndimage import binary_erosion, binary_dilation
# Erode and dilate to find edges
eroded = binary_erosion(is_land, iterations=2)
dilated = binary_dilation(is_land, iterations=2)
coastline = dilated & ~eroded

# Create visualization
fig, axes = plt.subplots(1, 2, figsize=(16, 8))

# Left: Land mask with coastline overlay
ax1 = axes[0]
# Show elevation as background
ax1.imshow(elevations, cmap='terrain', vmin=-40, vmax=200, alpha=0.7)
# Overlay coastline in red
coastline_overlay = np.zeros((*coastline.shape, 4))
coastline_overlay[coastline] = [1, 0, 0, 1]  # Red
ax1.imshow(coastline_overlay)
ax1.set_title('Coastline Detection\n(Red line = coast)', fontsize=14, fontweight='bold')
ax1.axis('off')

# Right: Binary land/water map
ax2 = axes[1]
# Create RGB image: water=blue, land=green
rgb_map = np.zeros((*is_land.shape, 3))
rgb_map[~is_land] = [0.1, 0.3, 0.6]  # Blue (water)
rgb_map[is_land] = [0.5, 0.7, 0.3]   # Green (land)
# Overlay coastline in white for clarity
rgb_map[coastline] = [1, 1, 0]  # Yellow coastline
ax2.imshow(rgb_map)
ax2.set_title('Land (green) vs Water (blue)\nYellow = Coastline', fontsize=14, fontweight='bold')
ax2.axis('off')

# Add text annotations
fig.text(0.5, 0.02, 'If this shows SF peninsula shape, the heightmap is correct but visually dark due to low elevations',
         ha='center', fontsize=11, style='italic', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

plt.tight_layout(rect=[0, 0.03, 1, 1])
plt.savefig('coastline_clear.png', dpi=200, bbox_inches='tight')
print("Coastline visualization saved to coastline_clear.png")

# Calculate some coastline stats
water_pct = 100 * np.sum(~is_land) / is_land.size
land_pct = 100 * np.sum(is_land) / is_land.size
print(f"\nArea breakdown:")
print(f"  Water: {water_pct:.1f}%")
print(f"  Land: {land_pct:.1f}%")

# Check if we can identify major features
print(f"\nImage dimensions: {data.shape}")
print(f"Resolution: ~6.9m per pixel")
print(f"Total area: ~{data.shape[0] * data.shape[1] * 6.9 * 6.9 / 1e6:.1f} km²")
