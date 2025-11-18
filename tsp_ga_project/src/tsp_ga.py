"""
TSP Genetic Algorithm using PyGAD
Solves the Traveling Salesman Problem using permutation-based chromosome encoding.
"""

import numpy as np
import pygad
import json
import os
import argparse
from datetime import datetime
import matplotlib.pyplot as plt
from tsp_utils import load_cities, compute_distance_matrix, compute_tour_length, plot_tour


class TSP_GA:
    """
    Traveling Salesman Problem solver using Genetic Algorithm with PyGAD.
    Uses permutation encoding to represent tours.
    """
    
    def __init__(self, cities, dist_matrix, 
                 population_size=50,
                 num_generations=500,
                 mutation_probability=0.1,
                 crossover_type="single_point",
                 random_seed=42):
        """
        Initialize TSP GA solver.
        
        Args:
            cities (np.ndarray): City coordinates
            dist_matrix (np.ndarray): Distance matrix between cities
            population_size (int): Number of solutions per population
            num_generations (int): Number of generations to evolve
            mutation_probability (float): Probability of mutation
            crossover_type (str): Type of crossover ("single_point" or "two_points")
            random_seed (int): Random seed for reproducibility
        """
        self.cities = cities
        self.dist_matrix = dist_matrix
        self.n_cities = len(cities)
        self.population_size = population_size
        self.num_generations = num_generations
        self.mutation_probability = mutation_probability
        self.crossover_type = crossover_type
        self.random_seed = random_seed
        
        # Storage for tracking progress
        self.best_fitness_history = []
        self.best_solution_history = []
        self.generation_count = 0
        
        # Set random seed
        np.random.seed(random_seed)
    
    def fitness_function(self, ga_instance, solution, solution_idx):
        """
        Fitness function for TSP - minimization problem.
        Fitness = 1 / (1 + tour_length)
        
        Args:
            ga_instance: PyGAD instance
            solution: Chromosome (permutation of city indices)
            solution_idx: Index of solution in population
        
        Returns:
            float: Fitness value (higher is better)
        """
        # Compute tour length
        tour_length = compute_tour_length(solution, self.dist_matrix)
        
        # Convert to fitness (maximization): smaller tour length = higher fitness
        fitness = 1.0 / (1.0 + tour_length)
        
        return fitness
    
    def on_generation(self, ga_instance):
        """
        Callback function called after each generation.
        Logs best fitness and solution.
        
        Args:
            ga_instance: PyGAD instance
        """
        self.generation_count += 1
        
        # Get best solution in current generation
        best_solution, best_fitness, _ = ga_instance.best_solution()
        best_tour_length = compute_tour_length(best_solution, self.dist_matrix)
        
        # Store history
        self.best_fitness_history.append(float(best_fitness))
        self.best_solution_history.append(best_solution.tolist())
        
        # Print progress every 50 generations
        if self.generation_count % 50 == 0 or self.generation_count == 1:
            print(f"Generation {self.generation_count}: Best Fitness = {best_fitness:.6f}, "
                  f"Tour Length = {best_tour_length:.2f}")
    
    def custom_mutation(self, offspring, ga_instance):
        """
        Custom swap mutation for permutation encoding.
        Randomly swaps two genes in the chromosome.
        
        Args:
            offspring (np.ndarray): Current offspring population
            ga_instance: PyGAD instance
        
        Returns:
            np.ndarray: Mutated offspring
        """
        for idx in range(offspring.shape[0]):
            # Apply mutation with given probability
            if np.random.random() < self.mutation_probability:
                # Randomly select two positions to swap
                pos1, pos2 = np.random.choice(self.n_cities, size=2, replace=False)
                
                # Perform swap
                offspring[idx, pos1], offspring[idx, pos2] = \
                    offspring[idx, pos2], offspring[idx, pos1]
        
        return offspring
    
    def run(self):
        """
        Run the genetic algorithm to solve TSP.
        
        Returns:
            dict: Results containing best solution, fitness, and tour length
        """
        print(f"\n{'='*60}")
        print(f"Starting TSP Genetic Algorithm")
        print(f"{'='*60}")
        print(f"Number of cities: {self.n_cities}")
        print(f"Population size: {self.population_size}")
        print(f"Generations: {self.num_generations}")
        print(f"Mutation probability: {self.mutation_probability}")
        print(f"Crossover type: {self.crossover_type}")
        print(f"Random seed: {self.random_seed}")
        print(f"{'='*60}\n")
        
        # Create PyGAD instance with permutation encoding
        # Calculate num_parents_mating (typically 50% of population)
        num_parents_mating = max(2, int(self.population_size * 0.5))
        
        ga_instance = pygad.GA(
            num_generations=self.num_generations,
            num_parents_mating=num_parents_mating,
            sol_per_pop=self.population_size,
            num_genes=self.n_cities,
            gene_type=int,
            gene_space=range(self.n_cities),
            allow_duplicate_genes=False,  # Ensures valid permutations
            fitness_func=self.fitness_function,
            on_generation=self.on_generation,
            mutation_type=self.custom_mutation,
            crossover_type=self.crossover_type,
            parent_selection_type="tournament",
            K_tournament=3,
            keep_parents=2,
            random_seed=self.random_seed
        )
        
        # Run GA
        ga_instance.run()
        
        # Get best solution
        best_solution, best_fitness, _ = ga_instance.best_solution()
        best_tour_length = compute_tour_length(best_solution, self.dist_matrix)
        
        print(f"\n{'='*60}")
        print(f"GA Completed!")
        print(f"{'='*60}")
        print(f"Best Tour Length: {best_tour_length:.2f}")
        print(f"Best Fitness: {best_fitness:.6f}")
        print(f"Best Tour: {best_solution.tolist()}")
        print(f"{'='*60}\n")
        
        return {
            'best_solution': best_solution.tolist(),
            'best_fitness': float(best_fitness),
            'best_tour_length': float(best_tour_length),
            'fitness_history': self.best_fitness_history,
            'solution_history': self.best_solution_history
        }


def save_results(results, output_dir):
    """
    Save GA results to files.
    
    Args:
        results (dict): Results from GA run
        output_dir (str): Directory to save results
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Save best tour
    with open(os.path.join(output_dir, 'best_tour.json'), 'w') as f:
        json.dump({
            'tour': results['best_solution'],
            'length': results['best_tour_length'],
            'fitness': results['best_fitness']
        }, f, indent=2)
    
    # Save best length
    with open(os.path.join(output_dir, 'best_length.txt'), 'w') as f:
        f.write(f"{results['best_tour_length']:.2f}\n")
    
    # Save run log
    with open(os.path.join(output_dir, 'run_log.json'), 'w') as f:
        json.dump(results, f, indent=2)
    
    # Save fitness history
    with open(os.path.join(output_dir, 'best_fitness_over_time.json'), 'w') as f:
        json.dump({
            'generations': list(range(1, len(results['fitness_history']) + 1)),
            'fitness': results['fitness_history']
        }, f, indent=2)
    
    print(f"Results saved to: {output_dir}")


def plot_fitness_curve(fitness_history, output_path):
    """
    Plot the fitness evolution over generations.
    
    Args:
        fitness_history (list): List of best fitness values per generation
        output_path (str): Path to save the plot
    """
    plt.figure(figsize=(12, 8), dpi=100)
    
    generations = list(range(1, len(fitness_history) + 1))
    plt.plot(generations, fitness_history, linewidth=2, color='blue', label='Best Fitness')
    
    plt.xlabel('Generation', fontsize=12)
    plt.ylabel('Fitness (1 / (1 + Tour Length))', fontsize=12)
    plt.title('Fitness Evolution Over Generations', fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    
    plt.savefig(output_path, dpi=100, bbox_inches='tight')
    plt.close()
    
    print(f"Fitness curve saved to: {output_path}")


def main():
    """Main function to run TSP GA from command line."""
    parser = argparse.ArgumentParser(description='TSP Genetic Algorithm Solver')
    parser.add_argument('--cities', type=str, default='../data/cities_30.csv',
                       help='Path to cities CSV file')
    parser.add_argument('--population_size', type=int, default=50,
                       help='Population size')
    parser.add_argument('--num_generations', type=int, default=500,
                       help='Number of generations')
    parser.add_argument('--mutation_probability', type=float, default=0.1,
                       help='Mutation probability')
    parser.add_argument('--crossover_type', type=str, default='single_point',
                       choices=['single_point', 'two_points'],
                       help='Crossover type')
    parser.add_argument('--random_seed', type=int, default=42,
                       help='Random seed for reproducibility')
    parser.add_argument('--output_dir', type=str, default=None,
                       help='Output directory (default: results/run_<timestamp>)')
    
    args = parser.parse_args()
    
    # Create output directory with timestamp
    if args.output_dir is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        args.output_dir = f'../results/run_{timestamp}'
    
    # Load cities and compute distance matrix
    print("Loading cities...")
    cities = load_cities(args.cities)
    dist_matrix = compute_distance_matrix(cities)
    
    # Initialize and run GA
    tsp_ga = TSP_GA(
        cities=cities,
        dist_matrix=dist_matrix,
        population_size=args.population_size,
        num_generations=args.num_generations,
        mutation_probability=args.mutation_probability,
        crossover_type=args.crossover_type,
        random_seed=args.random_seed
    )
    
    results = tsp_ga.run()
    
    # Save results
    save_results(results, args.output_dir)
    
    # Plot fitness curve
    fitness_curve_path = os.path.join(args.output_dir, 'best_fitness_curve.png')
    plot_fitness_curve(results['fitness_history'], fitness_curve_path)
    
    # Plot best tour
    tour_plot_path = os.path.join(args.output_dir, 'best_tour.png')
    plot_tour(cities, results['best_solution'], tour_plot_path, 
              f"Best TSP Tour (Length: {results['best_tour_length']:.2f})")
    
    print("\n✓ TSP GA completed successfully!")


if __name__ == "__main__":
    main()
