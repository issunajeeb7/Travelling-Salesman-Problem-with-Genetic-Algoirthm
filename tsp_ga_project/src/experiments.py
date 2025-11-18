"""
Experiments Module
Handles parameter sweeps and multiple experimental runs for TSP GA.
"""

import subprocess
import json
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from itertools import product
from tqdm import tqdm


def run_single(hparams, cities_path='../data/cities_30.csv', output_dir=None):
    """
    Run a single TSP GA experiment with given hyperparameters.
    
    Args:
        hparams (dict): Dictionary of hyperparameters
            - population_size (int)
            - num_generations (int)
            - mutation_probability (float)
            - crossover_type (str)
            - random_seed (int)
        cities_path (str): Path to cities CSV file
        output_dir (str): Output directory for results
    
    Returns:
        dict: Results containing best_length, best_tour, and hparams
    """
    # Create output directory if not specified
    if output_dir is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        output_dir = f'../results/run_{timestamp}'
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Build command
    cmd = [
        'python', 'tsp_ga.py',
        '--cities', cities_path,
        '--population_size', str(hparams['population_size']),
        '--num_generations', str(hparams['num_generations']),
        '--mutation_probability', str(hparams['mutation_probability']),
        '--crossover_type', hparams['crossover_type'],
        '--random_seed', str(hparams['random_seed']),
        '--output_dir', output_dir
    ]
    
    # Run subprocess
    try:
        result = subprocess.run(cmd, 
                              capture_output=True, 
                              text=True, 
                              cwd=os.path.dirname(__file__),
                              timeout=300)  # 5 minute timeout
        
        if result.returncode != 0:
            print(f"Error running GA: {result.stderr}")
            return None
        
        # Load results
        best_tour_path = os.path.join(output_dir, 'best_tour.json')
        with open(best_tour_path, 'r') as f:
            best_tour_data = json.load(f)
        
        return {
            'best_length': best_tour_data['length'],
            'best_tour': best_tour_data['tour'],
            'hparams': hparams,
            'output_dir': output_dir
        }
    
    except subprocess.TimeoutExpired:
        print(f"Timeout running GA with params: {hparams}")
        return None
    except Exception as e:
        print(f"Exception running GA: {e}")
        return None


def sweep(hparam_grid, repeats=3, output_dir='../results/sweep', cities_path='../data/cities_30.csv'):
    """
    Perform hyperparameter grid search with multiple repeats.
    
    Args:
        hparam_grid (dict): Dictionary of hyperparameter lists to sweep over
            Example: {
                'population_size': [30, 60, 100],
                'mutation_probability': [0.05, 0.1, 0.2],
                'crossover_type': ['single_point', 'two_points']
            }
        repeats (int): Number of repetitions per configuration
        output_dir (str): Directory to save sweep results
        cities_path (str): Path to cities CSV file
    
    Returns:
        pd.DataFrame: Summary of all experimental results
    """
    print(f"\n{'='*60}")
    print(f"Starting Hyperparameter Sweep")
    print(f"{'='*60}")
    print(f"Parameter grid: {hparam_grid}")
    print(f"Repeats per configuration: {repeats}")
    print(f"{'='*60}\n")
    
    # Create output directory
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    sweep_dir = os.path.join(output_dir, f'sweep_{timestamp}')
    os.makedirs(sweep_dir, exist_ok=True)
    
    # Generate all parameter combinations
    keys = list(hparam_grid.keys())
    values = list(hparam_grid.values())
    combinations = list(product(*values))
    
    print(f"Total configurations: {len(combinations)}")
    print(f"Total runs: {len(combinations) * repeats}\n")
    
    # Storage for results
    all_results = []
    
    # Default parameters
    default_params = {
        'num_generations': 500,
        'random_seed': 42
    }
    
    # Run experiments
    total_runs = len(combinations) * repeats
    progress_bar = tqdm(total=total_runs, desc="Running experiments")
    
    for combo_idx, combo in enumerate(combinations):
        # Create parameter dictionary
        hparams = default_params.copy()
        for key, value in zip(keys, combo):
            hparams[key] = value
        
        # Run multiple times with different seeds
        for repeat in range(repeats):
            hparams['random_seed'] = 42 + repeat  # Different seed per repeat
            
            # Create run-specific output directory
            run_dir = os.path.join(sweep_dir, 
                                  f'config_{combo_idx}_repeat_{repeat}')
            
            # Run single experiment
            result = run_single(hparams, cities_path, run_dir)
            
            if result is not None:
                result['combo_idx'] = combo_idx
                result['repeat'] = repeat
                all_results.append(result)
            
            progress_bar.update(1)
    
    progress_bar.close()
    
    # Create summary DataFrame
    summary_data = []
    for result in all_results:
        row = result['hparams'].copy()
        row['best_length'] = result['best_length']
        row['combo_idx'] = result['combo_idx']
        row['repeat'] = result['repeat']
        row['output_dir'] = result['output_dir']
        summary_data.append(row)
    
    df_summary = pd.DataFrame(summary_data)
    
    # Save summary CSV
    summary_csv_path = os.path.join(sweep_dir, 'summary.csv')
    df_summary.to_csv(summary_csv_path, index=False)
    print(f"\nSummary saved to: {summary_csv_path}")
    
    # Generate statistics
    stats_path = os.path.join(sweep_dir, 'statistics.csv')
    generate_statistics(df_summary, stats_path, keys)
    
    # Generate heatmaps
    if len(keys) >= 2:
        heatmap_path = os.path.join(sweep_dir, 'heatmap.png')
        generate_heatmap(df_summary, keys[:2], heatmap_path)
    
    print(f"\n{'='*60}")
    print(f"Sweep Completed!")
    print(f"{'='*60}")
    print(f"Results saved to: {sweep_dir}")
    print(f"{'='*60}\n")
    
    return df_summary


def generate_statistics(df_summary, output_path, group_keys):
    """
    Generate statistical summary of sweep results.
    
    Args:
        df_summary (pd.DataFrame): Summary DataFrame
        output_path (str): Path to save statistics CSV
        group_keys (list): Keys to group by for statistics
    """
    # Compute mean, std, min, max for each configuration
    stats = df_summary.groupby(group_keys)['best_length'].agg([
        ('mean', 'mean'),
        ('std', 'std'),
        ('min', 'min'),
        ('max', 'max'),
        ('count', 'count')
    ]).reset_index()
    
    stats.to_csv(output_path, index=False)
    print(f"Statistics saved to: {output_path}")
    
    # Print best configuration
    best_config_idx = stats['mean'].idxmin()
    best_config = stats.iloc[best_config_idx]
    
    print(f"\n{'='*60}")
    print(f"Best Configuration:")
    print(f"{'='*60}")
    for key in group_keys:
        print(f"{key}: {best_config[key]}")
    print(f"Mean tour length: {best_config['mean']:.2f}")
    print(f"Std tour length: {best_config['std']:.2f}")
    print(f"Min tour length: {best_config['min']:.2f}")
    print(f"Max tour length: {best_config['max']:.2f}")
    print(f"{'='*60}\n")


def generate_heatmap(df_summary, keys, output_path):
    """
    Generate heatmap of mean tour lengths for two parameters.
    
    Args:
        df_summary (pd.DataFrame): Summary DataFrame
        keys (list): Two keys to plot on heatmap axes
        output_path (str): Path to save heatmap
    """
    # Compute mean tour length for each combination
    pivot_data = df_summary.groupby(keys)['best_length'].mean().reset_index()
    pivot_table = pivot_data.pivot(index=keys[0], columns=keys[1], values='best_length')
    
    # Create heatmap
    plt.figure(figsize=(12, 8), dpi=100)
    sns.heatmap(pivot_table, annot=True, fmt='.2f', cmap='YlOrRd', 
                cbar_kws={'label': 'Mean Tour Length'})
    plt.title(f'Mean Tour Length Heatmap\n{keys[0]} vs {keys[1]}', 
              fontsize=14, fontweight='bold')
    plt.xlabel(keys[1], fontsize=12)
    plt.ylabel(keys[0], fontsize=12)
    plt.tight_layout()
    
    plt.savefig(output_path, dpi=100, bbox_inches='tight')
    plt.close()
    
    print(f"Heatmap saved to: {output_path}")


if __name__ == "__main__":
    # Example: Run parameter sweep
    hparam_grid = {
        'population_size': [30, 60, 100],
        'mutation_probability': [0.05, 0.1, 0.2],
        'crossover_type': ['single_point', 'two_points']
    }
    
    df_results = sweep(hparam_grid, repeats=3)
    
    print("\nFirst few results:")
    print(df_results.head(10))
