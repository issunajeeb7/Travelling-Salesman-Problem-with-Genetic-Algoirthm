"""
Visualize Run Module
Load and visualize the best tour from a completed GA run.
"""

import json
import os
import argparse
from tsp_utils import load_cities, compute_distance_matrix, compute_tour_length, plot_tour


def visualize_run(run_dir, cities_path='../data/cities_30.csv', output_name='tour_visualized.png'):
    """
    Load and visualize the best tour from a run directory.
    
    Args:
        run_dir (str): Path to run directory containing best_tour.json
        cities_path (str): Path to cities CSV file
        output_name (str): Name of output visualization file
    """
    print(f"\n{'='*60}")
    print(f"Visualizing Run")
    print(f"{'='*60}")
    print(f"Run directory: {run_dir}")
    print(f"Cities file: {cities_path}")
    print(f"{'='*60}\n")
    
    # Load best tour
    best_tour_path = os.path.join(run_dir, 'best_tour.json')
    
    if not os.path.exists(best_tour_path):
        print(f"Error: best_tour.json not found in {run_dir}")
        return
    
    with open(best_tour_path, 'r') as f:
        tour_data = json.load(f)
    
    best_tour = tour_data['tour']
    tour_length = tour_data['length']
    
    print(f"Loaded tour with length: {tour_length:.2f}")
    print(f"Tour: {best_tour}\n")
    
    # Load cities
    cities = load_cities(cities_path)
    
    # Verify tour
    dist_matrix = compute_distance_matrix(cities)
    computed_length = compute_tour_length(best_tour, dist_matrix)
    
    print(f"Verification - Computed tour length: {computed_length:.2f}")
    
    if abs(computed_length - tour_length) > 0.01:
        print(f"Warning: Length mismatch! Stored: {tour_length:.2f}, Computed: {computed_length:.2f}")
    else:
        print("✓ Tour length verified!\n")
    
    # Create visualization
    output_path = os.path.join(run_dir, output_name)
    plot_tour(cities, best_tour, output_path, 
              f"TSP Tour Visualization (Length: {tour_length:.2f})")
    
    print(f"\n{'='*60}")
    print(f"Visualization Complete!")
    print(f"{'='*60}")
    print(f"Output saved to: {output_path}")
    print(f"{'='*60}\n")


def main():
    """Main function to visualize a run from command line."""
    parser = argparse.ArgumentParser(description='Visualize TSP GA Run Results')
    parser.add_argument('run_dir', type=str,
                       help='Path to run directory containing best_tour.json')
    parser.add_argument('--cities', type=str, default='../data/cities_30.csv',
                       help='Path to cities CSV file')
    parser.add_argument('--output', type=str, default='tour_visualized.png',
                       help='Output filename for visualization')
    
    args = parser.parse_args()
    
    visualize_run(args.run_dir, args.cities, args.output)


if __name__ == "__main__":
    main()
