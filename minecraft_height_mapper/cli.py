"""Command-line interface for the heightmap generator."""

import sys
from pathlib import Path

import click

from .analyzer import ContourAnalyzer
from .data_loader import ContourDataLoader
from .geometry import GeometryProcessor
from .interpolator import ContourInterpolator, GridGenerator
from .rasterizer import HeightmapRasterizer, HeightmapValidator


@click.group()
@click.version_option(version="0.1.0")
def main():
    """San Francisco Elevation Heightmap Generator.

    Convert elevation contour data into Minecraft-compatible heightmap PNG.
    """
    pass


@main.command()
@click.option(
    '--input',
    '-i',
    'input_file',
    type=click.Path(exists=True, path_type=Path),
    required=True,
    help='Input CSV file with elevation contours',
)
@click.option(
    '--output',
    '-o',
    'output_file',
    type=click.Path(path_type=Path),
    default='discovery_report.json',
    help='Output JSON file for discovery report',
)
def discover(input_file: Path, output_file: Path):
    """Analyze contour data and generate discovery report.

    This command analyzes the input CSV to discover properties like elevation range,
    contour interval, spatial extent, and data quality.
    """
    try:
        # Load data
        click.echo(f"Loading data from {input_file}...")
        loader = ContourDataLoader(input_file)
        features = loader.load()

        # Analyze
        analyzer = ContourAnalyzer(features)
        discovery = analyzer.analyze(source_file=str(input_file))

        # Save report
        discovery.save(output_file)

        # Print summary
        click.echo("\n=== Discovery Summary ===")
        click.echo(f"Rows: {discovery.row_count}")
        click.echo(f"Elevation range: {discovery.elevation_stats.min_elevation:.1f} to {discovery.elevation_stats.max_elevation:.1f}")
        click.echo(f"Likely unit: {discovery.elevation_stats.likely_unit}")
        click.echo(f"Contour interval: {discovery.elevation_stats.contour_interval:.1f}")
        click.echo(f"Unique elevations: {discovery.elevation_stats.unique_count}")
        click.echo(f"Spatial extent: {discovery.spatial_bounds.width_degrees:.4f}° x {discovery.spatial_bounds.height_degrees:.4f}°")

        click.echo("\nIsoline types:")
        for iso_type, count in discovery.isoline_types.items():
            click.echo(f"  {iso_type}: {count}")

        click.echo(f"\nFull report saved to: {output_file}")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.option(
    '--input',
    '-i',
    'input_file',
    type=click.Path(exists=True, path_type=Path),
    required=True,
    help='Input CSV file with elevation contours',
)
@click.option(
    '--output',
    '-o',
    'output_file',
    type=click.Path(path_type=Path),
    required=True,
    help='Output PNG file for heightmap',
)
@click.option(
    '--width',
    '-w',
    type=int,
    default=4096,
    help='Output image width in pixels (default: 4096)',
)
@click.option(
    '--height',
    '-h',
    'height',
    type=int,
    default=None,
    help='Output image height in pixels (default: auto-calculated to maintain aspect ratio)',
)
@click.option(
    '--sample-density',
    type=float,
    default=10.0,
    help='Contour sampling density in meters (default: 10.0)',
)
@click.option(
    '--smoothing',
    type=float,
    default=1.0,
    help='Gaussian smoothing sigma (0 = no smoothing, default: 1.0)',
)
@click.option(
    '--preview/--no-preview',
    default=True,
    help='Generate 8-bit preview image (default: yes)',
)
@click.option(
    '--source-crs',
    default='EPSG:4326',
    help='Source coordinate system (default: EPSG:4326)',
)
@click.option(
    '--target-crs',
    default='EPSG:26943',
    help='Target projected CRS (default: EPSG:26943 - CA State Plane Zone 3, best for SF Bay Area)',
)
def generate(
    input_file: Path,
    output_file: Path,
    width: int,
    height: int | None,
    sample_density: float,
    smoothing: float,
    preview: bool,
    source_crs: str,
    target_crs: str,
):
    """Generate heightmap PNG from contour data.

    This command processes the elevation contours and generates a 16-bit grayscale
    heightmap PNG suitable for import into WorldPainter or NovoAtlas.
    """
    try:
        # Step 1: Load data
        click.echo(f"[1/7] Loading data from {input_file}...")
        loader = ContourDataLoader(input_file)
        features = loader.load()

        # Step 2: Quick analysis
        click.echo("[2/7] Analyzing data...")
        analyzer = ContourAnalyzer(features)
        discovery = analyzer.analyze()
        click.echo(f"  Elevation range: {discovery.elevation_stats.min_elevation:.1f} to {discovery.elevation_stats.max_elevation:.1f}")
        click.echo(f"  Likely unit: {discovery.elevation_stats.likely_unit}")

        # Step 3: Project to metric CRS
        click.echo(f"[3/7] Projecting geometries ({source_crs} → {target_crs})...")
        geom_processor = GeometryProcessor(source_crs, target_crs)
        projected_features = geom_processor.project_features(features)
        bounds = geom_processor.calculate_projected_bounds(projected_features)
        click.echo(f"  Projected extent: {bounds.width:.1f}m x {bounds.height:.1f}m")

        # Step 4: Sample contour points
        click.echo(f"[4/7] Sampling contour points (density: {sample_density}m)...")
        points, elevations = geom_processor.sample_contour_points(
            projected_features, sample_density
        )

        # Step 5: Build interpolator
        click.echo("[5/7] Building Delaunay triangulation...")
        interpolator = ContourInterpolator(points, elevations)

        # Step 6: Generate grid and interpolate
        click.echo(f"[6/7] Generating {width}x{height or 'auto'} grid and interpolating...")
        x_coords, y_coords = GridGenerator.create_grid(
            bounds.min_x, bounds.max_x, bounds.min_y, bounds.max_y, width, height
        )
        elevation_grid = interpolator.interpolate_grid(
            x_coords,
            y_coords,
            fill_value=discovery.elevation_stats.min_elevation,
        )

        # Step 7: Rasterize and save
        click.echo("[7/7] Generating heightmap PNG...")
        rasterizer = HeightmapRasterizer(
            elevation_grid,
            min_elevation=discovery.elevation_stats.min_elevation,
            max_elevation=discovery.elevation_stats.max_elevation,
        )
        rasterizer.save_png(output_file, smoothing_sigma=smoothing)

        # Generate preview if requested
        if preview:
            preview_path = output_file.with_stem(f"{output_file.stem}_preview")
            click.echo(f"\nGenerating preview: {preview_path}")
            rasterizer.create_preview(preview_path)

        click.echo("\n✓ Heightmap generation complete!")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        import traceback
        traceback.print_exc()
        sys.exit(1)


@main.command()
@click.option(
    '--heightmap',
    type=click.Path(exists=True, path_type=Path),
    required=True,
    help='Heightmap PNG file to validate',
)
def validate(heightmap: Path):
    """Validate a heightmap PNG file.

    Checks if the heightmap has correct properties for WorldPainter/NovoAtlas import.
    """
    try:
        click.echo(f"Validating {heightmap}...")

        results = HeightmapValidator.validate(heightmap)

        if not results['valid']:
            click.echo(f"✗ Validation failed: {results['error']}", err=True)
            sys.exit(1)

        click.echo("✓ File is valid")
        click.echo(f"  Format: {results['format']}")
        click.echo(f"  Mode: {results['mode']}")
        click.echo(f"  Dimensions: {results['width']}x{results['height']}")
        click.echo(f"  Size: {results['size_mb']:.2f} MB")

        if 'warning' in results:
            click.echo(f"\n⚠ Warning: {results['warning']}")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
