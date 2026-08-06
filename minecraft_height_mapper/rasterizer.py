"""Rasterize elevation data and generate 16-bit PNG heightmaps."""

from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter


class HeightmapRasterizer:
    """Convert elevation grid to heightmap image."""

    def __init__(
        self,
        elevations: np.ndarray,
        min_elevation: float | None = None,
        max_elevation: float | None = None,
    ):
        """
        Initialize rasterizer with elevation grid.

        Args:
            elevations: 2D array of elevation values
            min_elevation: Minimum elevation for normalization (default: array min)
            max_elevation: Maximum elevation for normalization (default: array max)
        """
        self.elevations = elevations
        self.min_elevation = min_elevation if min_elevation is not None else float(np.min(elevations))
        self.max_elevation = max_elevation if max_elevation is not None else float(np.max(elevations))

    def normalize_to_16bit(self) -> np.ndarray:
        """
        Normalize elevation values to 16-bit range (0-65535).

        Returns:
            2D array of uint16 values
        """
        print(f"Normalizing elevations: {self.min_elevation:.2f} to {self.max_elevation:.2f}")

        # Linear normalization (preserves true elevation relationships)
        normalized = (self.elevations - self.min_elevation) / (
            self.max_elevation - self.min_elevation
        )

        # Clip to valid range
        normalized = np.clip(normalized, 0.0, 1.0)

        # Scale to 16-bit range
        scaled = (normalized * 65535).astype(np.uint16)

        return scaled

    def apply_smoothing(self, sigma: float = 1.0) -> None:
        """
        Apply Gaussian smoothing to reduce artifacts.

        Args:
            sigma: Standard deviation for Gaussian kernel
        """
        if sigma > 0:
            print(f"Applying Gaussian smoothing (sigma={sigma})...")
            self.elevations = gaussian_filter(self.elevations, sigma=sigma)

    def save_png(self, filepath: Path | str, smoothing_sigma: float = 0.0) -> None:
        """
        Save heightmap as 16-bit grayscale PNG.

        Args:
            filepath: Output file path
            smoothing_sigma: Sigma for optional Gaussian smoothing (0 = no smoothing)
        """
        # Apply smoothing if requested
        if smoothing_sigma > 0:
            self.apply_smoothing(smoothing_sigma)

        # Normalize to 16-bit
        heightmap_16bit = self.normalize_to_16bit()

        # Create PIL Image
        # PIL expects mode 'I;16' for 16-bit grayscale
        image = Image.fromarray(heightmap_16bit, mode='I;16')

        # Save as PNG
        filepath = Path(filepath)
        image.save(filepath, format='PNG')

        print(f"Heightmap saved to {filepath}")
        print(f"  Dimensions: {heightmap_16bit.shape[1]}x{heightmap_16bit.shape[0]} pixels")
        print(f"  Elevation range: {self.min_elevation:.2f} to {self.max_elevation:.2f}")
        print(f"  File size: {filepath.stat().st_size / 1024 / 1024:.2f} MB")

    def create_preview(self, filepath: Path | str, max_size: int = 1024, enhance_contrast: bool = True) -> None:
        """
        Create a smaller 8-bit preview image for visualization.

        Args:
            filepath: Output file path
            max_size: Maximum dimension in pixels
            enhance_contrast: Use percentile-based contrast stretching for better visibility
        """
        if enhance_contrast:
            # Use 2nd and 98th percentiles to enhance contrast while preserving terrain shape
            vmin, vmax = np.percentile(self.elevations, [2, 98])
            print(f"  Preview contrast: using {vmin:.1f} to {vmax:.1f} ft (2-98 percentile)")

            # Normalize using enhanced range
            normalized = (self.elevations - vmin) / (vmax - vmin)
            normalized = np.clip(normalized, 0.0, 1.0)
        else:
            # Standard linear normalization
            normalized = (self.elevations - self.min_elevation) / (
                self.max_elevation - self.min_elevation
            )
            normalized = np.clip(normalized, 0.0, 1.0)

        preview_8bit = (normalized * 255).astype(np.uint8)

        # Create image
        image = Image.fromarray(preview_8bit, mode='L')

        # Resize if needed
        if max(image.size) > max_size:
            image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)

        # Save
        filepath = Path(filepath)
        image.save(filepath, format='PNG')
        print(f"Preview saved to {filepath}")


class HeightmapValidator:
    """Validate heightmap image properties."""

    @staticmethod
    def validate(filepath: Path | str) -> dict:
        """
        Validate a heightmap PNG file.

        Args:
            filepath: Path to PNG file

        Returns:
            Dictionary with validation results
        """
        filepath = Path(filepath)

        if not filepath.exists():
            return {'valid': False, 'error': 'File does not exist'}

        try:
            with Image.open(filepath) as img:
                results = {
                    'valid': True,
                    'width': img.width,
                    'height': img.height,
                    'mode': img.mode,
                    'format': img.format,
                    'size_mb': filepath.stat().st_size / 1024 / 1024,
                }

                # Check if 16-bit
                if img.mode not in ('I', 'I;16', 'I;16B', 'I;16L'):
                    results['warning'] = f"Image mode is {img.mode}, expected 16-bit (mode 'I')"

                # Check dimensions
                if img.width < 256 or img.height < 256:
                    results['warning'] = "Image dimensions are quite small for a heightmap"

                return results

        except Exception as e:
            return {'valid': False, 'error': str(e)}
