# Quick Start Guide - TSP Genetic Algorithm

## Installation

1. **Install Python packages**:
```bash
cd tsp_ga_project
pip install -r requirements.txt
```

Or install individually:
```bash
pip install numpy pygad matplotlib pandas seaborn tqdm
```

## Running the GA

### Basic Run
```bash
cd src
python tsp_ga.py
```

### Custom Parameters
```bash
python tsp_ga.py --population_size 100 --num_generations 1000 --mutation_probability 0.15
```

### All Available Options
```bash
python tsp_ga.py --help
```

## Running Experiments

### Parameter Sweep
```bash
cd src
python experiments.py
```

### Visualize Results
```bash
python visualize_run.py ../results/run_<timestamp>
```

## Running Tests
```bash
cd src
python test_validation.py
```

## Expected Output

Each run creates a folder in `results/` with:
- `best_tour.json` - Tour and length
- `best_tour.png` - Visual map of tour
- `best_fitness_curve.png` - Fitness evolution
- `run_log.json` - Complete log
- `best_length.txt` - Just the best length

## Typical Performance

- **30-city TSP**: 3-8 seconds
- **Tour length**: ~300-400 (varies by parameters)
- **Convergence**: ~200-300 generations

## Troubleshooting

**Import Error for pygad**:
```bash
pip install pygad
```

**Matplotlib display issues**:
The code saves plots to files, no display needed.

**Path issues**:
Make sure to run from the `src/` directory or use absolute paths.

## Example Session

```bash
# Navigate to project
cd tsp_ga_project

# Install dependencies
pip install -r requirements.txt

# Run GA
cd src
python tsp_ga.py --population_size 50 --num_generations 500

# View results
ls ../results/run_*

# Run tests
python test_validation.py

# Run parameter sweep (takes longer)
python experiments.py
```
