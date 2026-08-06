# Heightmap Diagnostics & Explanation

## What You Were Seeing

The original preview image looked "off" with very bright spots and mostly dark terrain. **This was actually correct**, but visually confusing due to how the data is distributed.

## The Root Cause

San Francisco's elevation distribution is highly skewed:

```
Elevation Statistics (from discovery):
  Min: -40 feet (below sea level)
  Max: 915 feet (Mt. Davidson peak)
  Mean: ~231 feet
  Median: ~190 feet

Most of the city: 0-200 feet (sea level to low hills)
High peaks: 800-915 feet (Twin Peaks, Mt. Davidson)
```

When linearly mapped to a 16-bit range (0-65535):
- **0-200 feet → 0-14,000** (only ~21% of the brightness range)
- **915 feet → 65,535** (full white)

This creates a heightmap where:
- ✓ **Most pixels are dark** (correctly representing low elevations)
- ✓ **A few bright spots** (correctly representing hills)
- ✓ **Looks weird visually** but is **geometrically accurate** for Minecraft

## The Fix

### For the 16-bit Heightmap (Minecraft import)
**No change needed** - the linear mapping is correct and preserves true terrain elevations.

### For the 8-bit Preview (visual inspection)
Now uses **percentile-based contrast stretching**:
- Maps the 2nd-98th percentile range to full 0-255 brightness
- Makes terrain features more visible
- Does NOT affect the actual heightmap used in Minecraft

## Before vs After

**Original Preview:**
- Range: -40 to 915 ft → 0 to 255 (linear)
- Result: Very dark with bright spots

**Enhanced Preview:**
- Range: -40 to 570 ft → 0 to 255 (2-98 percentile)
- Result: Better contrast, easier to see terrain details
- **16-bit heightmap unchanged**

## Verification

Run the visualization script to see the data distribution:

```bash
uv run --with matplotlib python visualize_heightmap.py
```

This creates `heightmap_analysis.png` showing:
1. Raw heightmap data
2. Histogram of elevation values
3. Enhanced contrast view
4. Hillshade (3D relief) view

## Why This Matters for Minecraft

When imported into WorldPainter or NovoAtlas:
1. The tool reads the **16-bit values** (not the preview)
2. Each 16-bit value maps to a Minecraft Y-level
3. The linear relationship is preserved: higher pixel value = higher terrain
4. Dark preview ≠ wrong heightmap; it just reflects SF's actual topography

## The Bright Spots Are Real

Those bright areas in the original preview represent actual SF hills:
- Twin Peaks (~925 feet)
- Mt. Davidson (~928 feet) - highest point
- Mt. Sutro (~834 feet)
- Nob Hill, Russian Hill, Telegraph Hill (~300-400 feet)

Most of SF is genuinely low-elevation (Sunset, Richmond, SOMA, Mission Bay, etc.).

## Recommendations

1. **Use the enhanced preview** for visual inspection
2. **Trust the 16-bit PNG** for Minecraft import
3. **Validate with hillshade** view to see 3D relief
4. **Test in WorldPainter** to verify terrain looks correct

## Technical Notes

**Why not histogram equalization everywhere?**
- Histogram equalization would make previews look great
- But it would **distort elevation relationships**
- Example: 100ft and 200ft elevations might get same brightness
- Result: Flat terrain in Minecraft where there should be slopes

**Linear normalization pros:**
- ✓ Preserves elevation ratios
- ✓ Accurate terrain heights in Minecraft
- ✓ Slopes and gradients are correct
- ✗ Previews look dark for low-elevation terrain

**Solution:**
- Linear for heightmap (accuracy)
- Enhanced contrast for preview (visibility)
- Best of both worlds
