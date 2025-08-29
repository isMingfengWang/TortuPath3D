# TortuPath3D

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT) [![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/release/python-380/) [![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A professional-grade tool for calculating tortuosity in 3D porous media using breadth-first search (BFS) pathfinding algorithms. **TortuPath3D** is designed for researchers and engineers working with porous materials, fluid dynamics, and materials characterization.

## What is Tortuosity?

Tortuosity is a measure of how much longer the actual path through a porous medium is compared to the straight-line distance. It's a crucial parameter in:

- **Materials Science**: Characterizing porous materials like foams, filters, and membranes
- **Fluid Dynamics**: Understanding flow resistance and permeability
- **Battery Research**: Analyzing electrode microstructures
- **Geology**: Studying rock porosity and permeability
- **Biomedical Engineering**: Characterizing tissue scaffolds

Mathematically, tortuosity (τ) is defined as:

```
τ = L_actual / L_straight
```

where L_actual is the actual path length and L_straight is the straight-line distance.

## Features

- **Fast Parallel Processing**: Utilizes multiprocessing for efficient path calculations
- **Multiple Flow Directions**: Supports flow analysis in X, Y, or Z directions
- **Comprehensive Statistics**: Provides mean, median, standard deviation, and range statistics
- **Professional Visualizations**: Generates publication-quality plots and 3D visualizations
- **Robust Error Handling**: Comprehensive input validation and error reporting
- **Memory Efficient**: Optimized for large 3D datasets
- **Command-Line Interface**: Easy-to-use CLI for batch processing
- **Reproducible Results**: Support for random seeds for consistent results

## Installation

### From PyPI (recommended)

```bash
pip install tortupath3d
```

### From Source

```bash
git clone https://github.com/yourusername/tortupath3d.git
cd tortupath3d
pip install -e .
```

### Development Installation

```bash
git clone https://github.com/yourusername/tortupath3d.git
cd tortupath3d
pip install -e ".[dev]"
```

## Quick Start

### Command Line Usage

Basic usage:

```bash
tortupath3d your_data.npy -d y -n 50
```

Advanced usage with all options:

```bash
tortupath3d data.npy \
    --direction z \
    --num-points 100 \
    --output-dir results/ \
    --max-workers 8 \
    --visualize \
    --seed 42 \
    --verbose
```

### Python API Usage

```python
from tortupath3d import TortuosityCalculator
import numpy as np

# Initialize calculator
calc = TortuosityCalculator(verbose=True)

# Load your 3D binary image
binary_image = calc.load_3d_binary_image('your_data.npy')

# Calculate paths
paths = calc.calculate_multiple_paths(
    binary_image_3d=binary_image,
    main_direction='y',  # Flow direction
    num_points=50,       # Number of starting points
    output_dir='results/'
)

# Analyze tortuosity
stats = calc.analyze_tortuosity(
    paths=paths,
    main_direction='y',
    binary_image_3d=binary_image
)

# Save results
calc.save_results(stats, 'your_data.npy', 'results/')

# Generate 3D visualization
calc.visualize_paths_3d(paths, binary_image, output_dir='results/')

print(f"Mean tortuosity: {stats['tortuosities']['mean']:.3f}")
```

## Input Data Format

The input should be a 3D binary NumPy array (.npy file) where:

- **1** represents void space (navigable paths)
- **0** represents solid material (obstacles)

Example data preparation:

```python
import numpy as np

# Create example porous medium (random porous structure)
shape = (100, 100, 100)
porosity = 0.3
binary_image = np.random.choice([0, 1], size=shape, p=[1-porosity, porosity])

# Save as .npy file
np.save('example_porous_medium.npy', binary_image)
```

## Output Files

The calculator generates several output files:

1. **`\*_tortuosity_summary.csv`**: Complete statistical analysis
2. **`start_points_\*_direction.png`**: Visualization of starting points
3. **`3d_paths_visualization.png`**: 3D visualization of calculated paths (if requested)

### Sample Output Statistics

```
TORTUOSITY ANALYSIS SUMMARY
============================================================
Input file: example_data.npy
Image shape: (200, 200, 200)
Flow direction: y
Valid paths: 47/50
Success rate: 94.0%
Mean tortuosity: 1.342 ± 0.089
Median tortuosity: 1.331
Results saved to: results/
============================================================
```

## Algorithm Details

The calculator uses an optimized breadth-first search (BFS) algorithm:

1. **Starting Point Selection**: Randomly selects points from the first slice in the flow direction
2. **Path Finding**: Uses BFS with priority for main direction movement
3. **Parallel Processing**: Distributes path calculations across multiple CPU cores
4. **Statistical Analysis**: Computes comprehensive tortuosity statistics

### Movement Strategy

- **Main Direction**: Prioritized movement along the primary flow axis
- **Perpendicular Directions**: Allows movement in perpendicular planes including diagonal moves
- **Path Optimization**: BFS ensures shortest valid paths through the porous medium

## Command Line Options

| Option             | Description                            | Default   |
| ------------------ | -------------------------------------- | --------- |
| `input_file`       | Path to .npy file with 3D binary image | Required  |
| `-d, --direction`  | Main flow direction (x, y, z)          | y         |
| `-n, --num-points` | Number of starting points              | 50        |
| `-o, --output-dir` | Output directory for results           | .         |
| `--max-workers`    | Maximum number of worker processes     | CPU count |
| `--visualize`      | Generate 3D path visualization         | False     |
| `--seed`           | Random seed for reproducible results   | None      |
| `--verbose`        | Enable verbose output                  | False     |

## Performance Considerations

- **Memory Usage**: Scales with image size (O(n³) for n³ voxels)
- **Processing Time**: Depends on porosity and connectivity
- **Parallel Scaling**: Near-linear speedup with available CPU cores
- **Typical Performance**: ~1-5 minutes for 200³ voxel images on modern hardware

### Memory Optimization Tips

For large datasets:

```python
# Process in smaller batches
calc = TortuosityCalculator()
for batch in range(0, total_points, batch_size):
    batch_paths = calc.calculate_multiple_paths(
        binary_image_3d=image[batch:batch+batch_size],
        main_direction='y',
        num_points=min(batch_size, total_points - batch)
    )
```

## Scientific Applications

### Materials Characterization

```python
# Analyze different directions to study anisotropy
directions = ['x', 'y', 'z']
tortuosities = {}

for direction in directions:
    paths = calc.calculate_multiple_paths(binary_image, direction, 100)
    stats = calc.analyze_tortuosity(paths, direction, binary_image)
    tortuosities[direction] = stats['tortuosities']['mean']

# Calculate anisotropy ratio
anisotropy = max(tortuosities.values()) / min(tortuosities.values())
print(f"Anisotropy ratio: {anisotropy:.3f}")
```

### Batch Processing

```python
import glob

# Process multiple samples
for file_path in glob.glob("samples/*.npy"):
    print(f"Processing {file_path}...")
    binary_image = calc.load_3d_binary_image(file_path)
    paths = calc.calculate_multiple_paths(binary_image, 'y', 50)
    stats = calc.analyze_tortuosity(paths, 'y', binary_image)
    calc.save_results(stats, file_path, 'batch_results/')
```

## Contributing

We welcome contributions! Please see our [Contributing Guidelines](https://claude.ai/chat/CONTRIBUTING.md) for details.

### Development Setup

```bash
git clone https://github.com/yourusername/tortupath3d.git
cd tortupath3d
pip install -e ".[dev]"
pre-commit install
```

### Running Tests

```bash
pytest tests/
pytest --cov=tortupath3d tests/
```

## License

This project is licensed under the MIT License - see the [LICENSE](https://claude.ai/chat/LICENSE) file for details.

## Citation

If you use TortuPath3D in your research, please cite:

```bibtex
@software{tortupath3d,
  title={TortuPath3D: A Tool for 3D Tortuosity Analysis in Porous Media},
  author={Mingfeng Wang},
  year={2024},
  url={https://github.com/isMingfengWang/TortuPath3D},
  version={1.0.0}
}
```

## Acknowledgments

- Inspired by the need for efficient tortuosity analysis in materials science
- Built with modern Python scientific computing stack
- Thanks to the open-source community for foundational libraries

## Support

- **Documentation**: [Full documentation](https://tortupath3d.readthedocs.io/)
- **Issues**: [GitHub Issues](https://github.com/yourusername/tortupath3d/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/tortupath3d/discussions)

------

**TortuPath3D** - Navigating complexity in 3D porous media analysis 🔬✨
