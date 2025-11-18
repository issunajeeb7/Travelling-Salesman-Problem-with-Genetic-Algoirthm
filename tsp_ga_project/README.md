# TSP Genetic Algorithm with PyGAD

A complete implementation of a Genetic Algorithm (GA) for solving the Traveling Salesman Problem (TSP) using **PyGAD** with permutation-based chromosome encoding.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
- [Project Structure](#project-structure)
- [Usage](#usage)
  - [Running a Single GA Experiment](#running-a-single-ga-experiment)
  - [Parameter Sweep](#parameter-sweep)
  - [Visualizing Results](#visualizing-results)
  - [Running Tests](#running-tests)
- [Algorithm Description](#algorithm-description)
- [Hyperparameters](#hyperparameters)
- [Results](#results)
- [Requirements](#requirements)

---

## 🎯 Overview

This project implements a **Genetic Algorithm** to solve the **Traveling Salesman Problem (TSP)** - a classic NP-hard combinatorial optimization problem. The goal is to find the shortest tour that visits all cities exactly once and returns to the starting city.

The implementation uses:
- **PyGAD** library for genetic algorithm operations
- **Permutation encoding** (no real-valued genes) for valid TSP solutions
- **Swap mutation** for exploring solution space
- **Tournament selection** for parent selection
- Comprehensive parameter sweeps and testing

---

## ✨ Features

- ✅ Permutation-based chromosome encoding (valid TSP tours)
- ✅ Configurable GA parameters (population size, generations, mutation rate, etc.)
- ✅ Tournament parent selection
- ✅ Custom swap mutation for permutations
- ✅ Single-point and two-point crossover support
- ✅ Fitness tracking and visualization
- ✅ Automated parameter sweep experiments
- ✅ Comprehensive unit and integration tests
- ✅ Reproducible results with random seed control

---

## 📦 Installation

### Prerequisites

- Python 3.7 or higher
- pip package manager

### Install Dependencies

```bash
pip install numpy pygad matplotlib pandas seaborn tqdm
```

Or using requirements file:

```bash
pip install -r requirements.txt
```

### Required Packages

- `numpy` - Numerical computations
- `pygad` - Genetic algorithm framework
- `matplotlib` - Plotting and visualization
- `pandas` - Data manipulation and analysis
- `seaborn` - Statistical visualization (heatmaps)
- `tqdm` - Progress bars

---

## 📁 Project Structure

```
tsp_ga_project/
├── src/
│   ├── tsp_ga.py              # Main GA implementation
│   ├── tsp_utils.py           # Utility functions (distance, plotting)
│   ├── experiments.py         # Parameter sweep experiments
│   ├── test_validation.py     # Unit and integration tests
│   ├── visualize_run.py       # Visualization tools
│   └── run_experiments.sh     # Shell script for sweeps
├── data/
│   └── cities_30.csv          # 30-city dataset
├── results/
│   └── run_<timestamp>/       # Results from individual runs
├── README.md                  # This file
└── report.md                  # Technical report
```

---

## 🚀 Usage

### Running a Single GA Experiment

Navigate to the `src/` directory and run:

```bash
cd src
python tsp_ga.py
```

#### With Custom Parameters

```bash
python tsp_ga.py \
    --cities ../data/cities_30.csv \
    --population_size 100 \
    --num_generations 1000 \
    --mutation_probability 0.1 \
    --crossover_type single_point \
    --random_seed 42 \
    --output_dir ../results/my_run
```

#### Available Arguments

- `--cities`: Path to cities CSV file (default: `../data/cities_30.csv`)
- `--population_size`: Number of solutions per population (default: 50)
- `--num_generations`: Number of generations to evolve (default: 500)
- `--mutation_probability`: Probability of mutation (default: 0.1)
- `--crossover_type`: `single_point` or `two_points` (default: `single_point`)
- `--random_seed`: Random seed for reproducibility (default: 42)
- `--output_dir`: Output directory for results (default: auto-generated timestamp)

#### Output Files

Each run creates the following files in the output directory:

- `best_tour.json` - Best tour found (city sequence and length)
- `best_length.txt` - Best tour length
- `best_tour.png` - Visualization of best tour
- `best_fitness_curve.png` - Fitness evolution over generations
- `run_log.json` - Complete run log with fitness history
- `best_fitness_over_time.json` - Generation-by-generation fitness data

---

### Parameter Sweep

Run automated parameter sweep experiments:

```bash
cd src
python experiments.py
```

This will run a grid search over:
- **Population sizes**: 30, 60, 100
- **Mutation probabilities**: 0.05, 0.1, 0.2
- **Crossover types**: single_point, two_points
- **Repeats**: 3 per configuration

Results are saved in `results/sweep_<timestamp>/` including:
- `summary.csv` - All experimental results
- `statistics.csv` - Mean, std, min, max per configuration
- `heatmap.png` - Visualization of parameter effects

---

### Visualizing Results

To visualize a specific run:

```bash
cd src
python visualize_run.py ../results/run_<timestamp>
```

Optional arguments:
- `--cities`: Path to cities CSV (default: `../data/cities_30.csv`)
- `--output`: Output filename (default: `tour_visualized.png`)

---

### Running Tests

Run the complete test suite:

```bash
cd src
python test_validation.py
```

#### Test Categories

**Unit Tests** (`TestTSPUtils`):
- Load cities from CSV
- Distance matrix correctness (shape, symmetry, diagonal, positive values)
- Tour length computation
- Permutation validity
- Plotting functionality

**Integration Tests** (`TestTSPGAIntegration`):
- GA execution and output file creation
- Result validity (valid permutations, fitness values)
- Reproducibility (same seed → same results)
- Performance (30-city TSP completes in < 10 seconds)

---

## 🧬 Algorithm Description

### Chromosome Encoding

- **Representation**: Permutation of city indices [0, 1, 2, ..., n-1]
- **Example**: `[3, 7, 1, 5, 2, 0, 4, 6]` represents visiting cities in that order
- **Constraint**: Each city appears exactly once (valid TSP tour)

### Fitness Function

Since TSP is a **minimization** problem (minimize tour length), but GA maximizes fitness:

```
fitness = 1 / (1 + tour_length)
```

- Shorter tours → Higher fitness
- Tour length never negative → Fitness always positive

### Genetic Operators

1. **Parent Selection**: Tournament selection (K=3)
   - Select K random individuals
   - Choose the best among them

2. **Crossover**: Single-point or Two-point
   - Configured via `--crossover_type`
   - PyGAD ensures valid permutations

3. **Mutation**: Custom Swap Mutation
   - With probability `mutation_probability`
   - Randomly swap two cities in the tour
   - Maintains permutation validity

4. **Survival**: Keep best 2 parents (elitism)

### Algorithm Flow

```
1. Initialize population with random permutations
2. For each generation:
   a. Evaluate fitness of all individuals
   b. Select parents via tournament selection
   c. Create offspring via crossover
   d. Apply swap mutation
   e. Replace population (keep best parents)
   f. Log best solution
3. Return best tour found
```

---

## ⚙️ Hyperparameters

### Population Size (`--population_size`)

- **Range**: 30-100 (typically)
- **Effect**: 
  - Larger → Better exploration, slower convergence
  - Smaller → Faster, may miss good solutions
- **Recommendation**: 50-100 for 30-city TSP

### Number of Generations (`--num_generations`)

- **Range**: 200-1000 (typically)
- **Effect**: More generations → Better solutions (diminishing returns)
- **Recommendation**: 500 provides good balance

### Mutation Probability (`--mutation_probability`)

- **Range**: 0.01-0.3
- **Effect**:
  - Too low → Insufficient exploration
  - Too high → Disruptive, random search
- **Recommendation**: 0.05-0.15

### Crossover Type (`--crossover_type`)

- **Options**: `single_point`, `two_points`
- **Effect**:
  - Single-point: Simpler, faster
  - Two-points: More mixing, potentially better exploration
- **Recommendation**: Try both, often similar performance

### Random Seed (`--random_seed`)

- **Purpose**: Reproducibility
- **Effect**: Same seed → Identical results
- **Recommendation**: Use fixed seed for experiments, vary for production

---

## 📊 Results

Results are stored in `results/` directory with timestamped folders for each run.

### Example Output

```
============================================================
GA Completed!
============================================================
Best Tour Length: 342.17
Best Fitness: 0.002918
Best Tour: [0, 3, 16, 25, 24, 5, 21, 9, 13, 20, 1, 17, ...]
============================================================
```

### Visualization Examples

- **Tour Map**: Shows cities as points with arrows indicating tour path
- **Fitness Curve**: Plot of best fitness vs. generation number
- **Heatmap**: Parameter sweep results showing effect of hyperparameters

---

## 📋 Requirements

Create a `requirements.txt` file:

```
numpy>=1.21.0
pygad>=3.0.0
matplotlib>=3.4.0
pandas>=1.3.0
seaborn>=0.11.0
tqdm>=4.62.0
```

---

## 🧪 Testing

The test suite (`test_validation.py`) includes:

- **12 unit tests** for utility functions
- **4 integration tests** for end-to-end GA execution
- Validates correctness, reproducibility, and performance
- All tests must pass before submission

---

## 📝 Citation

If you use this code, please cite:

```
TSP Genetic Algorithm with PyGAD
Author: [Your Name]
Year: 2025
Repository: [Your Repository URL]
```

---

## 📄 License

This project is for educational purposes.

---

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

---

## 📧 Contact

For questions or issues, please open an issue on the repository.

---

**Happy Optimizing! 🚀**
