"""Verify the heightmap orientation is correct."""

import numpy as np
from PIL import Image
import matplotlib.pyplot as plt

# Load the corrected heightmap
img = Image.open('sf_heightmap_correct.png')
data = np.array(img, dtype=np.uint16)

# Convert to elevations
min_elev, max_elev = -40.0, 915.0
elevations = (data / 65535.0) * (max_elev - min_elev) + min_elev

# SF landmarks with their approximate pixel positions (if orientation is correct)
# Based on data extent: lon -122.5177 to -122.3570, lat 37.7000 to 37.8332
landmarks = {
    'Pacific Ocean\n(West)': {'pos': (0.1, 0.5), 'ha': 'left'},
    'SF Bay\n(East)': {'pos': (0.95, 0.5), 'ha': 'right'},
    'Golden Gate\n(North)': {'pos': (0.3, 0.05), 'ha': 'center'},
    'Hunters Point\n(South)': {'pos': (0.75, 0.95), 'ha': 'center'},
    'Twin Peaks\n(Central)': {'pos': (0.4, 0.6), 'ha': 'center'},
}

# Create visualization
fig, axes = plt.subplots(1, 2, figsize=(16, 8))

# Left: Enhanced contrast with cardinal directions
ax1 = axes[0]
vmin, vmax = np.percentile(elevations, [2, 98])
im1 = ax1.imshow(elevations, cmap='terrain', vmin=vmin, vmax=vmax)
ax1.set_title('SF Heightmap - Verify Orientation', fontsize=14, fontweight='bold')

# Add cardinal direction labels
ax1.text(0.5, -0.05, 'WEST ← → EAST', transform=ax1.transAxes,
         ha='center', fontsize=12, fontweight='bold')
ax1.text(-0.05, 0.5, 'NORTH\n↑\n↓\nSOUTH', transform=ax1.transAxes,
         ha='center', va='center', fontsize=12, fontweight='bold', rotation=90)

# Add landmark annotations
for name, props in landmarks.items():
    x = props['pos'][0] * data.shape[1]
    y = props['pos'][1] * data.shape[0]
    ax1.plot(x, y, 'r*', markersize=20, markeredgecolor='white', markeredgewidth=2)
    ax1.text(x, y-50, name, ha=props['ha'], va='bottom', fontsize=10,
             bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7), fontweight='bold')

plt.colorbar(im1, ax=ax1, label='Elevation (feet)', fraction=0.046, pad=0.04)

# Right: Hillshade for 3D relief
ax2 = axes[1]
from matplotlib.colors import LightSource
ls = LightSource(azdeg=315, altdeg=45)
data_norm = (elevations - elevations.min()) / (elevations.max() - elevations.min())
hillshade = ls.hillshade(data_norm, vert_exag=3, dx=1, dy=1)
ax2.imshow(hillshade, cmap='gray')
ax2.set_title('Hillshade (3D Relief)', fontsize=14, fontweight='bold')
ax2.axis('off')

# Add verification checklist
checklist = """Orientation Verification Checklist:
✓ Pacific Ocean should be on the LEFT (west)
✓ SF Bay should be on the RIGHT (east)
✓ Golden Gate area should be at TOP (north)
✓ Hunters Point should be at BOTTOM (south)
✓ Twin Peaks visible in CENTRAL area
✓ Peninsula should point NORTH (upward)"""

fig.text(0.5, 0.01, checklist, ha='center', fontsize=10, family='monospace',
         bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))

plt.tight_layout(rect=[0, 0.08, 1, 1])
plt.savefig('orientation_verification.png', dpi=150, bbox_inches='tight')
print("Orientation verification saved to orientation_verification.png")
print("\nPlease verify:")
print("  - Pacific Ocean (west) is on the LEFT")
print("  - SF Bay (east) is on the RIGHT")
print("  - Golden Gate (north) is at the TOP")
print("  - Map points NORTH (upward)")
