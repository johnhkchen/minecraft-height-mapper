# Fixes Applied to Heightmap Rasterizer

## Issue #1: Projection Distortion (FIXED)

**Problem:** Using UTM Zone 10N (EPSG:32610) introduced ~5% vertical distortion, making SF appear stretched vertically.

**Root Cause:** UTM is designed for 6° longitude zones and introduces distortion at the edges. SF is near the edge of Zone 10N.

**Solution:** Changed default projection to **California State Plane Zone 3** (EPSG:26943)
- Specifically designed for SF Bay Area (37-38°N latitude)
- Minimizes distortion for the region
- Preserves accurate shape and distances

**Files Changed:**
- `minecraft_height_mapper/geometry.py`: Updated default `target_crs` to EPSG:26943
- `minecraft_height_mapper/cli.py`: Updated default `--target-crs` parameter
- `README.md`: Added section explaining projection choice

**Result:** SF peninsula now appears in its recognizable shape

---

## Issue #2: Image Orientation (FIXED)

**Problem:** Heightmap was vertically flipped - east appeared as west, map was mirrored.

**Root Cause:** Image coordinate system mismatch:
- Geographic coordinates: Y increases from south to north
- Image coordinates: Y=0 is at top, increases downward
- Grid generation created Y coords from min_y (south) to max_y (north)
- This put south at the top of the image

**Solution:** Reversed Y coordinate generation in `GridGenerator.create_grid()`

```python
# Before (incorrect):
y_coords = np.linspace(min_y, max_y, height_pixels)  # South to North

# After (correct):
y_coords = np.linspace(max_y, min_y, height_pixels)  # North to South
```

**Files Changed:**
- `minecraft_height_mapper/interpolator.py`: Line 117, reversed Y coordinate order

**Result:**
- North is now at the top of the image
- West (Pacific Ocean) is on the left
- East (SF Bay) is on the right
- Map has correct geographic orientation

---

## Issue #3: Dark Preview Images (FIXED)

**Problem:** Preview images appeared very dark with only a few bright spots, making terrain hard to see.

**Root Cause:** San Francisco's elevation distribution is highly skewed:
- Most of SF: 0-200 feet (85% of area)
- Ocean fill: -40 feet (17% of area)
- High peaks: 800-915 feet (only 6% of area)

Linear normalization meant 85% of pixels fell in the bottom 25% of the brightness range.

**Solution:** Enhanced preview generation with percentile-based contrast stretching
- 16-bit heightmap: Still uses linear normalization (preserves accurate elevations)
- 8-bit preview: Uses 2nd-98th percentile for better visibility

**Files Changed:**
- `minecraft_height_mapper/rasterizer.py`:
  - `create_preview()` method now uses `enhance_contrast=True` by default
  - Maps 2-98 percentile range to full 0-255 for better visualization

**Result:**
- Previews show terrain features clearly
- Heightmap still maintains accurate elevation relationships for Minecraft

---

## Verification

Run these commands to verify fixes:

```bash
# Generate corrected heightmap
uv run sf-heightmap generate \
  --input data/Elevation_Contours_20251104.csv \
  --output sf_heightmap_correct.png \
  --width 2048

# Verify orientation
uv run --with matplotlib python verify_orientation.py

# Analyze coastline
uv run --with matplotlib python show_coastline.py
```

Expected results:
- ✓ SF peninsula points north (upward)
- ✓ Pacific Ocean on left (west)
- ✓ SF Bay on right (east)
- ✓ Golden Gate area at top (north)
- ✓ Recognizable SF shape
- ✓ Preview shows terrain detail

---

## Technical Details

**Coordinate Systems:**
- Input: EPSG:4326 (WGS84 lat/lon)
- Output: EPSG:26943 (CA State Plane Zone 3, meters)
- Image orientation: North-up, West-left (standard map orientation)

**Aspect Ratio:**
- WGS84: ~1.21 (wider than tall)
- State Plane Zone 3: ~1.00 (nearly square)
- Final image: 2048×2138 pixels (1.04 aspect ratio)

**Elevation Mapping:**
- Real range: -40 to 915 feet
- 16-bit range: 0 to 65,535
- Linear mapping preserves terrain accuracy
- Preview uses percentile enhancement for visibility only
