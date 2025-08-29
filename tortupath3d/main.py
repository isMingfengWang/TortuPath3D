#!/usr/bin/env python3
"""
TortuPath3D: Tortuosity Calculator for 3D Porous Media

This module provides tools for calculating tortuosity in 3D porous media using
breadth-first search (BFS) algorithms. Tortuosity is calculated as the ratio
of the actual path length through the porous medium to the straight-line distance.

Author: Mingfeng Wang
License: MIT
Version: 1.0.0
"""

import argparse
import csv
import gc
import logging
import math
import os
import time
from collections import deque
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import List, Optional, Tuple, Union

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from mpl_toolkits.mplot3d import Axes3D
from tqdm import tqdm

# Type aliases for better code readability
Point3D = Tuple[int, int, int]
Path3D = List[Point3D]
Direction = str


class TortuosityCalculator:
    """
    A class for calculating tortuosity in 3D porous media using BFS pathfinding.
    
    The calculator finds paths through a 3D binary image representing a porous medium,
    where 1 represents void space (navigable) and 0 represents solid material.
    """
    
    # Movement directions for each axis
    DIRECTIONS = {
        'x': {
            'main': [(1, 0, 0)],
            'perpendicular': [
                (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1),
                (0, -1, -1), (0, -1, 1), (0, 1, -1), (0, 1, 1)
            ],
            'axis_index': 0
        },
        'y': {
            'main': [(0, 1, 0)],
            'perpendicular': [
                (-1, 0, 0), (1, 0, 0), (0, 0, -1), (0, 0, 1),
                (-1, 0, -1), (-1, 0, 1), (1, 0, -1), (1, 0, 1)
            ],
            'axis_index': 1
        },
        'z': {
            'main': [(0, 0, 1)],
            'perpendicular': [
                (-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0),
                (-1, -1, 0), (-1, 1, 0), (1, -1, 0), (1, 1, 0)
            ],
            'axis_index': 2
        }
    }
    
    def __init__(self, verbose: bool = True):
        """
        Initialize the TortuosityCalculator.
        
        Args:
            verbose: Enable verbose logging output
        """
        self.verbose = verbose
        self._setup_logging()
        
    def _setup_logging(self) -> None:
        """Set up logging configuration."""
        level = logging.INFO if self.verbose else logging.WARNING
        logging.basicConfig(
            level=level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
    @staticmethod
    def load_3d_binary_image(file_path: Union[str, Path]) -> npt.NDArray[np.int_]:
        """
        Load a 3D binary image from a .npy file.
        
        Args:
            file_path: Path to the .npy file containing the 3D binary image
            
        Returns:
            3D numpy array representing the binary image
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the loaded data is not a 3D array
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File {file_path} not found")
            
        data = np.load(file_path)
        
        if len(data.shape) != 3:
            raise ValueError(f"Expected 3D array, got {len(data.shape)}D array")
            
        if not np.all(np.isin(data, [0, 1])):
            raise ValueError("Array must be binary (contain only 0s and 1s)")
            
        return data.astype(np.int_)
    
    def select_start_points(
        self, 
        binary_image_3d: npt.NDArray[np.int_], 
        main_direction: Direction, 
        num_points: int,
        save_visualization: bool = True,
        output_dir: Union[str, Path] = "."
    ) -> npt.NDArray[np.int_]:
        """
        Select random starting points from the first slice in the main direction.
        
        Args:
            binary_image_3d: 3D binary image array
            main_direction: Main flow direction ('x', 'y', or 'z')
            num_points: Number of starting points to select
            save_visualization: Whether to save visualization of selected points
            output_dir: Directory to save visualization
            
        Returns:
            Array of 3D starting point coordinates
            
        Raises:
            ValueError: If main_direction is invalid or no valid points found
        """
        if main_direction not in self.DIRECTIONS:
            raise ValueError(f"Invalid direction. Must be one of {list(self.DIRECTIONS.keys())}")
            
        # Extract the starting slice based on main direction
        if main_direction == 'x':
            start_slice = binary_image_3d[0, :, :]
        elif main_direction == 'y':
            start_slice = binary_image_3d[:, 0, :]
        else:  # main_direction == 'z'
            start_slice = binary_image_3d[:, :, 0]
            
        # Find all points with value 1 (void space)
        points_2d = np.argwhere(start_slice == 1)
        
        if len(points_2d) == 0:
            raise ValueError("No valid starting points found in the starting slice")
            
        if len(points_2d) < num_points:
            self.logger.warning(
                f"Only {len(points_2d)} valid points found, "
                f"but {num_points} requested. Using all available points."
            )
            num_points = len(points_2d)
            
        # Randomly select points without replacement
        selected_indices = np.random.choice(len(points_2d), num_points, replace=False)
        start_points_2d = points_2d[selected_indices]
        
        # Convert 2D coordinates to 3D coordinates
        start_points_3d = self._convert_2d_to_3d(start_points_2d, main_direction)
        
        # Save visualization if requested
        if save_visualization:
            self._visualize_start_points(
                start_slice, start_points_2d, main_direction, output_dir
            )
            
        self.logger.info(f"Selected {len(start_points_3d)} starting points")
        return start_points_3d
    
    def _convert_2d_to_3d(
        self, 
        points_2d: npt.NDArray[np.int_], 
        main_direction: Direction
    ) -> npt.NDArray[np.int_]:
        """Convert 2D slice coordinates to 3D coordinates."""
        num_points = len(points_2d)
        
        if main_direction == 'x':
            # For x-direction, start at x=0
            return np.column_stack((np.zeros(num_points), points_2d))
        elif main_direction == 'y':
            # For y-direction, start at y=0
            return np.column_stack((points_2d[:, 0], np.zeros(num_points), points_2d[:, 1]))
        else:  # main_direction == 'z'
            # For z-direction, start at z=0
            return np.column_stack((points_2d, np.zeros(num_points)))
    
    def _visualize_start_points(
        self, 
        start_slice: npt.NDArray[np.int_], 
        start_points_2d: npt.NDArray[np.int_],
        main_direction: Direction,
        output_dir: Union[str, Path]
    ) -> None:
        """Visualize and save the selected starting points."""
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)
        
        plt.figure(figsize=(10, 8))
        plt.imshow(start_slice, cmap='gray', interpolation='none')
        
        # Plot selected points
        for point in start_points_2d:
            plt.plot(point[1], point[0], 'ro', markersize=5, 
                    markerfacecolor='red', markeredgecolor='darkred', alpha=0.7)
            
        plt.title(f'Starting Points in {main_direction.upper()}-direction Slice')
        plt.xlabel('Column Index')
        plt.ylabel('Row Index')
        plt.colorbar(label='Pixel Value')
        
        # Save the visualization
        output_file = output_dir / f'start_points_{main_direction}_direction.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()  # Close to free memory
        
        self.logger.info(f"Start points visualization saved to {output_file}")
    
    @staticmethod
    def _bfs_single_path(
        binary_image_3d: npt.NDArray[np.int_], 
        start_point: npt.NDArray[np.int_], 
        main_direction: Direction
    ) -> Optional[Path3D]:
        """
        Find a single path through the 3D binary image using BFS.
        
        This is a static method to support multiprocessing.
        
        Args:
            binary_image_3d: 3D binary image array
            start_point: Starting point coordinates [x, y, z]
            main_direction: Main direction of flow ('x', 'y', or 'z')
            
        Returns:
            List of coordinates representing the path, or None if no path exists
        """
        shape = binary_image_3d.shape
        start_x, start_y, start_z = start_point.astype(int)
        
        # Get direction information
        direction_info = TortuosityCalculator.DIRECTIONS[main_direction]
        main_moves = direction_info['main']
        perp_moves = direction_info['perpendicular']
        axis_index = direction_info['axis_index']
        
        # Determine target plane
        target_plane = shape[axis_index] - 1
        
        # Initialize BFS
        queue = deque([(start_x, start_y, start_z)])
        visited = {(start_x, start_y, start_z)}
        parent = {}
        
        while queue:
            current_pos = queue.popleft()
            x, y, z = current_pos
            
            # Check if we've reached the target plane
            if current_pos[axis_index] == target_plane:
                # Reconstruct path
                path = []
                pos = current_pos
                while pos != (start_x, start_y, start_z):
                    path.append(pos)
                    pos = parent[pos]
                path.append((start_x, start_y, start_z))
                path.reverse()
                return path
            
            # Explore neighbors (prioritize main direction)
            for moves in [main_moves, perp_moves]:
                for dx, dy, dz in moves:
                    nx, ny, nz = x + dx, y + dy, z + dz
                    new_pos = (nx, ny, nz)
                    
                    # Check bounds and validity
                    if (0 <= nx < shape[0] and 0 <= ny < shape[1] and 0 <= nz < shape[2] and
                        binary_image_3d[nx, ny, nz] == 1 and new_pos not in visited):
                        
                        queue.append(new_pos)
                        visited.add(new_pos)
                        parent[new_pos] = current_pos
        
        return None  # No path found
    
    def calculate_multiple_paths(
        self, 
        binary_image_3d: npt.NDArray[np.int_], 
        main_direction: Direction, 
        num_points: int,
        max_workers: Optional[int] = None,
        output_dir: Union[str, Path] = "."
    ) -> List[Optional[Path3D]]:
        """
        Calculate multiple paths through the 3D binary image using parallel processing.
        
        Args:
            binary_image_3d: 3D binary image array
            main_direction: Main direction of flow ('x', 'y', or 'z')
            num_points: Number of starting points to use
            max_workers: Maximum number of worker processes
            output_dir: Directory for output files
            
        Returns:
            List of paths (each path is a list of 3D coordinates)
        """
        start_time = time.time()
        
        # Select starting points
        start_points_3d = self.select_start_points(
            binary_image_3d, main_direction, num_points, 
            save_visualization=True, output_dir=output_dir
        )
        
        paths = []
        failed_paths = 0
        
        self.logger.info(f"Starting parallel pathfinding with {len(start_points_3d)} points")
        
        # Use multiprocessing for parallel execution
        with ProcessPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_point = {
                executor.submit(
                    self._bfs_single_path, 
                    binary_image_3d, 
                    start_point, 
                    main_direction
                ): start_point 
                for start_point in start_points_3d
            }
            
            # Collect results with progress bar
            for future in tqdm(as_completed(future_to_point), 
                             total=len(future_to_point), 
                             desc="Finding paths"):
                try:
                    path = future.result()
                    paths.append(path)
                    if path is None:
                        failed_paths += 1
                except Exception as exc:
                    self.logger.error(f"Path calculation failed: {exc}")
                    paths.append(None)
                    failed_paths += 1
        
        elapsed_time = time.time() - start_time
        success_rate = (len(paths) - failed_paths) / len(paths) * 100
        
        self.logger.info(
            f"Pathfinding completed in {elapsed_time:.2f}s. "
            f"Success rate: {success_rate:.1f}% ({len(paths) - failed_paths}/{len(paths)})"
        )
        
        return paths
    
    @staticmethod
    def calculate_path_length(path: Optional[Path3D]) -> float:
        """
        Calculate the total length of a 3D path.
        
        Args:
            path: List of 3D coordinates representing the path
            
        Returns:
            Total path length, or 0.0 if path is None or empty
        """
        if path is None or len(path) < 2:
            return 0.0
            
        path_array = np.array(path)
        # Calculate differences between consecutive points
        diffs = np.diff(path_array, axis=0)
        # Calculate Euclidean distances
        distances = np.sqrt(np.sum(diffs**2, axis=1))
        return float(np.sum(distances))
    
    def analyze_tortuosity(
        self, 
        paths: List[Optional[Path3D]], 
        main_direction: Direction,
        binary_image_3d: npt.NDArray[np.int_]
    ) -> dict:
        """
        Analyze tortuosity from calculated paths.
        
        Args:
            paths: List of calculated paths
            main_direction: Main direction of flow
            binary_image_3d: Original 3D binary image
            
        Returns:
            Dictionary containing tortuosity statistics
        """
        # Filter out None paths and calculate lengths
        valid_paths = [path for path in paths if path is not None]
        lengths = [self.calculate_path_length(path) for path in valid_paths]
        
        if not lengths:
            raise ValueError("No valid paths found for tortuosity analysis")
            
        # Calculate straight-line distance
        axis_index = self.DIRECTIONS[main_direction]['axis_index']
        straight_distance = float(binary_image_3d.shape[axis_index] - 1)
        
        # Calculate tortuosity values (path_length / straight_distance)
        tortuosities = [length / straight_distance for length in lengths]
        
        # Calculate statistics
        stats = {
            'num_valid_paths': len(valid_paths),
            'num_failed_paths': len(paths) - len(valid_paths),
            'success_rate': len(valid_paths) / len(paths) * 100,
            'straight_distance': straight_distance,
            'path_lengths': {
                'mean': float(np.mean(lengths)),
                'std': float(np.std(lengths)),
                'min': float(np.min(lengths)),
                'max': float(np.max(lengths)),
                'median': float(np.median(lengths))
            },
            'tortuosities': {
                'mean': float(np.mean(tortuosities)),
                'std': float(np.std(tortuosities)),
                'min': float(np.min(tortuosities)),
                'max': float(np.max(tortuosities)),
                'median': float(np.median(tortuosities))
            }
        }
        
        return stats
    
    def save_results(
        self, 
        stats: dict, 
        file_path: Union[str, Path],
        output_dir: Union[str, Path] = "."
    ) -> None:
        """
        Save tortuosity analysis results to CSV files.
        
        Args:
            stats: Statistics dictionary from analyze_tortuosity
            file_path: Original input file path (for naming output files)
            output_dir: Directory to save output files
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)
        
        base_name = Path(file_path).stem
        
        # Save summary statistics
        summary_file = output_dir / f"{base_name}_tortuosity_summary.csv"
        with open(summary_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Metric', 'Value'])
            
            # Write basic info
            writer.writerow(['Valid Paths', stats['num_valid_paths']])
            writer.writerow(['Failed Paths', stats['num_failed_paths']])
            writer.writerow(['Success Rate (%)', f"{stats['success_rate']:.2f}"])
            writer.writerow(['Straight Distance', f"{stats['straight_distance']:.2f}"])
            writer.writerow(['', ''])  # Empty row
            
            # Write path length statistics
            writer.writerow(['Path Length Statistics', ''])
            for key, value in stats['path_lengths'].items():
                writer.writerow([f'Path Length {key.title()}', f"{value:.4f}"])
            writer.writerow(['', ''])  # Empty row
            
            # Write tortuosity statistics
            writer.writerow(['Tortuosity Statistics', ''])
            for key, value in stats['tortuosities'].items():
                writer.writerow([f'Tortuosity {key.title()}', f"{value:.4f}"])
        
        self.logger.info(f"Tortuosity summary saved to {summary_file}")
    
    def visualize_paths_3d(
        self, 
        paths: List[Optional[Path3D]], 
        binary_image_3d: npt.NDArray[np.int_],
        max_paths_to_plot: int = 10,
        output_dir: Union[str, Path] = "."
    ) -> None:
        """
        Create a 3D visualization of selected paths.
        
        Args:
            paths: List of calculated paths
            binary_image_3d: Original 3D binary image
            max_paths_to_plot: Maximum number of paths to visualize
            output_dir: Directory to save visualization
        """
        valid_paths = [path for path in paths if path is not None]
        
        if not valid_paths:
            self.logger.warning("No valid paths to visualize")
            return
            
        # Limit number of paths for clarity
        paths_to_plot = valid_paths[:max_paths_to_plot]
        
        fig = plt.figure(figsize=(12, 9))
        ax = fig.add_subplot(111, projection='3d')
        
        # Plot paths with different colors
        colors = plt.cm.Set3(np.linspace(0, 1, len(paths_to_plot)))
        
        for i, path in enumerate(paths_to_plot):
            if path:
                path_array = np.array(path)
                ax.plot(path_array[:, 0], path_array[:, 1], path_array[:, 2], 
                       color=colors[i], linewidth=2, alpha=0.8, 
                       label=f'Path {i+1}' if i < 5 else "")
        
        # Set labels and title
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_zlabel('Z')
        ax.set_title(f'3D Visualization of {len(paths_to_plot)} Paths')
        
        # Add legend if not too many paths
        if len(paths_to_plot) <= 5:
            ax.legend()
            
        # Set equal aspect ratio
        max_range = np.array([
            binary_image_3d.shape[0], 
            binary_image_3d.shape[1], 
            binary_image_3d.shape[2]
        ]).max() / 2.0
        
        mid_x = binary_image_3d.shape[0] / 2.0
        mid_y = binary_image_3d.shape[1] / 2.0
        mid_z = binary_image_3d.shape[2] / 2.0
        
        ax.set_xlim(mid_x - max_range, mid_x + max_range)
        ax.set_ylim(mid_y - max_range, mid_y + max_range)
        ax.set_zlim(mid_z - max_range, mid_z + max_range)
        
        # Save the visualization
        output_dir = Path(output_dir)
        output_file = output_dir / '3d_paths_visualization.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.logger.info(f"3D paths visualization saved to {output_file}")


def main():
    """Main function for command-line interface."""
    parser = argparse.ArgumentParser(
        description="TortuPath3D: Calculate tortuosity in 3D porous media",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  tortupath3d data.npy -d y -n 50 -o results/
  tortupath3d data.npy -d z -n 100 --max-workers 8 --visualize
        """
    )
    
    parser.add_argument(
        'input_file', 
        help='Path to the input .npy file containing 3D binary image'
    )
    parser.add_argument(
        '-d', '--direction', 
        choices=['x', 'y', 'z'], 
        default='y',
        help='Main flow direction (default: y)'
    )
    parser.add_argument(
        '-n', '--num-points', 
        type=int, 
        default=50,
        help='Number of starting points to use (default: 50)'
    )
    parser.add_argument(
        '-o', '--output-dir', 
        default='.',
        help='Output directory for results (default: current directory)'
    )
    parser.add_argument(
        '--max-workers', 
        type=int,
        help='Maximum number of worker processes (default: system CPU count)'
    )
    parser.add_argument(
        '--visualize', 
        action='store_true',
        help='Generate 3D visualization of paths'
    )
    parser.add_argument(
        '--seed', 
        type=int,
        help='Random seed for reproducible results'
    )
    parser.add_argument(
        '--verbose', 
        action='store_true',
        help='Enable verbose output'
    )
    
    args = parser.parse_args()
    
    # Set random seed if provided
    if args.seed is not None:
        np.random.seed(args.seed)
        
    # Create calculator instance
    calculator = TortuosityCalculator(verbose=args.verbose)
    
    try:
        # Load 3D binary image
        calculator.logger.info(f"Loading 3D binary image from {args.input_file}")
        binary_image_3d = calculator.load_3d_binary_image(args.input_file)
        calculator.logger.info(f"Loaded image with shape: {binary_image_3d.shape}")
        
        # Calculate paths
        paths = calculator.calculate_multiple_paths(
            binary_image_3d=binary_image_3d,
            main_direction=args.direction,
            num_points=args.num_points,
            max_workers=args.max_workers,
            output_dir=args.output_dir
        )
        
        # Analyze tortuosity
        stats = calculator.analyze_tortuosity(
            paths=paths,
            main_direction=args.direction,
            binary_image_3d=binary_image_3d
        )
        
        # Save results
        calculator.save_results(
            stats=stats,
            file_path=args.input_file,
            output_dir=args.output_dir
        )
        
        # Generate visualization if requested
        if args.visualize:
            calculator.visualize_paths_3d(
                paths=paths,
                binary_image_3d=binary_image_3d,
                output_dir=args.output_dir
            )
        
        # Print summary
        print(f"\n{'='*60}")
        print("TORTUOSITY ANALYSIS SUMMARY")
        print(f"{'='*60}")
        print(f"Input file: {args.input_file}")
        print(f"Image shape: {binary_image_3d.shape}")
        print(f"Flow direction: {args.direction}")
        print(f"Valid paths: {stats['num_valid_paths']}/{stats['num_valid_paths'] + stats['num_failed_paths']}")
        print(f"Success rate: {stats['success_rate']:.1f}%")
        print(f"Mean tortuosity: {stats['tortuosities']['mean']:.4f} ± {stats['tortuosities']['std']:.4f}")
        print(f"Median tortuosity: {stats['tortuosities']['median']:.4f}")
        print(f"Results saved to: {args.output_dir}")
        print(f"{'='*60}")
        
    except Exception as e:
        calculator.logger.error(f"Analysis failed: {e}")
        return 1
    
    finally:
        # Clean up memory
        if 'binary_image_3d' in locals():
            del binary_image_3d
        gc.collect()
    
    return 0


if __name__ == "__main__":
    exit(main())