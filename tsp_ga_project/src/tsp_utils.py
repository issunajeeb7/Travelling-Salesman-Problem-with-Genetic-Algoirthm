"""
TSP Utilities Module
Contains helper functions for TSP problem: loading cities, computing distances, and visualization.
"""

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd


def load_cities(filepath):
    """
    Load city coordinates from a CSV file.
    
    Args:
        filepath (str): Path to CSV file with columns: id, x, y
    
    Returns:
        np.ndarray: Array of shape (n, 2) containing city coordinates
    """
    df = pd.read_csv(filepath)
    cities = df[['x', 'y']].values
    return cities


def compute_distance_matrix(cities):
    """
    Compute the Euclidean distance matrix between all cities.
    
    Args:
        cities (np.ndarray): Array of shape (n, 2) with city coordinates
    
    Returns:
        np.ndarray: Distance matrix of shape (n, n) where D[i][j] = distance between city i and j
    """
    n = len(cities)
    dist_matrix = np.zeros((n, n))
    
    for i in range(n):
        for j in range(n):
            if i != j:
                # Euclidean distance: sqrt((x2-x1)^2 + (y2-y1)^2)
                dist_matrix[i][j] = np.sqrt(
                    (cities[i][0] - cities[j][0])**2 + 
                    (cities[i][1] - cities[j][1])**2
                )
    
    return dist_matrix


def compute_tour_length(tour, dist_matrix):
    """
    Calculate the total length of a tour (including return to start).
    
    Args:
        tour (list or np.ndarray): Permutation of city indices representing the tour
        dist_matrix (np.ndarray): Distance matrix between cities
    
    Returns:
        float: Total tour length (sum of distances including return to start)
    """
    tour = list(tour)
    total_length = 0.0
    
    # Sum distances between consecutive cities in the tour
    for i in range(len(tour)):
        from_city = tour[i]
        to_city = tour[(i + 1) % len(tour)]  # Wrap around to first city
        total_length += dist_matrix[from_city][to_city]
    
    return total_length


def plot_tour(cities, tour, out_path, title="TSP Tour"):
    """
    Visualize a TSP tour on a 2D map with cities and connecting lines.
    
    Args:
        cities (np.ndarray): Array of shape (n, 2) with city coordinates
        tour (list or np.ndarray): Permutation of city indices representing the tour
        out_path (str): Output path to save the figure
        title (str): Title for the plot
    """
    tour = list(tour)
    
    # Create figure with high resolution
    plt.figure(figsize=(12, 8), dpi=100)
    
    # Plot cities as points
    plt.scatter(cities[:, 0], cities[:, 1], c='red', s=100, zorder=3, label='Cities')
    
    # Add city labels
    for i, (x, y) in enumerate(cities):
        plt.annotate(str(i), (x, y), xytext=(5, 5), textcoords='offset points', fontsize=8)
    
    # Plot tour path with arrows
    for i in range(len(tour)):
        from_idx = tour[i]
        to_idx = tour[(i + 1) % len(tour)]
        
        from_city = cities[from_idx]
        to_city = cities[to_idx]
        
        # Draw arrow from current city to next
        plt.arrow(from_city[0], from_city[1], 
                 to_city[0] - from_city[0], 
                 to_city[1] - from_city[1],
                 head_width=1.5, head_length=2, fc='blue', ec='blue', 
                 alpha=0.6, length_includes_head=True, zorder=2)
    
    plt.xlabel('X Coordinate', fontsize=12)
    plt.ylabel('Y Coordinate', fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    # Save figure
    plt.savefig(out_path, dpi=100, bbox_inches='tight')
    plt.close()
    
    print(f"Tour plot saved to: {out_path}")


if __name__ == "__main__":
    # Test the utilities
    print("Testing TSP Utilities...")
    
    # Load cities
    cities = load_cities("../data/cities_30.csv")
    print(f"Loaded {len(cities)} cities")
    
    # Compute distance matrix
    dist_matrix = compute_distance_matrix(cities)
    print(f"Distance matrix shape: {dist_matrix.shape}")
    
    # Test tour length with a simple tour (0, 1, 2, ..., n-1)
    simple_tour = list(range(len(cities)))
    tour_length = compute_tour_length(simple_tour, dist_matrix)
    print(f"Simple sequential tour length: {tour_length:.2f}")
    
    # Test plotting
    plot_tour(cities, simple_tour, "../results/test_tour.png", "Test Tour")
    print("Utilities test completed!")
