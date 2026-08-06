"""Quick visualization script to better understand the heightmap."""

import numpy as np
from PIL import Image
import matplotlib.pyplot as plt

# Load the heightmap
img = Image.open('sf_heightmap.png')
data = np.array(img, dtype=np.uint16)

# Create visualization
fig, axes = plt.subplots(2, 2, figsize=(12, 10))

# Original preview
axes[0, 0].imshow(data, cmap='gray')
axes[0, 0].set_title('Raw 16-bit Data (Linear)')
axes[0, 0].axis('off')

# Histogram
axes[0, 1].hist(data.flatten(), bins=100, color='blue', alpha=0.7)
axes[0, 1].set_title('Elevation Distribution')
axes[0, 1].set_xlabel('16-bit Value')
axes[0, 1].set_ylabel('Frequency')
axes[0, 1].grid(True, alpha=0.3)

# With better contrast (normalize to actual data range)
vmin, vmax = np.percentile(data, [2, 98])  # Clip extreme values
axes[1, 0].imshow(data, cmap='terrain', vmin=vmin, vmax=vmax)
axes[1, 0].set_title(f'Enhanced Contrast (2-98 percentile)\nRange: {vmin}-{vmax}')
axes[1, 0].axis('off')

# 3D-like view (hillshade)
from matplotlib.colors import LightSource
ls = LightSource(azdeg=315, altdeg=45)
# Normalize to 0-1 for hillshade
data_norm = (data - data.min()) / (data.max() - data.min())
hillshade = ls.hillshade(data_norm, vert_exag=2, dx=1, dy=1)
axes[1, 1].imshow(hillshade, cmap='gray')
axes[1, 1].set_title('Hillshade (3D Relief View)')
axes[1, 1].axis('off')

# Add overall statistics
stats_text = f"""Statistics:
Min: {data.min()}
Max: {data.max()}
Mean: {data.mean():.0f}
Median: {np.median(data):.0f}
Std Dev: {data.std():.0f}"""

fig.text(0.02, 0.02, stats_text, fontsize=10, family='monospace',
         bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

plt.tight_layout()
plt.savefig('heightmap_analysis.png', dpi=150, bbox_inches='tight')
print("Visualization saved to heightmap_analysis.png")

# Print some diagnostics
print(f"\nHeightmap Diagnostics:")
print(f"  Shape: {data.shape}")
print(f"  Range: {data.min()} - {data.max()} (out of 0-65535)")
print(f"  Mean: {data.mean():.1f}")
print(f"  Median: {np.median(data):.1f}")
print(f"  Std Dev: {data.std():.1f}")
print(f"  Unique values: {len(np.unique(data))}")
