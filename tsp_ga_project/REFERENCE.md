# 🚀 TSP GA - Quick Reference Card

## Installation (One-time)
```bash
pip install -r requirements.txt
```

## Run GA (Basic)
```bash
cd src
python tsp_ga.py
```

## Run GA (Custom)
```bash
python tsp_ga.py --population_size 100 --num_generations 1000 --mutation_probability 0.15 --crossover_type two_points
```

## Run Parameter Sweep
```bash
python experiments.py
```

## Run Tests
```bash
python test_validation.py
```

## Visualize Results
```bash
python visualize_run.py ../results/run_<timestamp>
```

## Key Parameters

| Parameter | Flag | Default | Range | Effect |
|-----------|------|---------|-------|--------|
| Population Size | `--population_size` | 50 | 30-100 | More = better exploration |
| Generations | `--num_generations` | 500 | 200-1000 | More = better solution |
| Mutation Prob | `--mutation_probability` | 0.1 | 0.05-0.2 | Balance exploration |
| Crossover | `--crossover_type` | single_point | SP/TP | Mixing strategy |
| Random Seed | `--random_seed` | 42 | any int | Reproducibility |

## Output Files

Each run creates in `results/run_<timestamp>/`:
- `best_tour.json` - Solution and metrics
- `best_tour.png` - Visual map
- `best_fitness_curve.png` - Evolution graph
- `run_log.json` - Complete log
- `best_length.txt` - Tour length

## Common Commands

```bash
# Quick test (fast)
python tsp_ga.py --num_generations 50

# Quality run (balanced)
python tsp_ga.py --population_size 60 --num_generations 500

# Best quality (slow)
python tsp_ga.py --population_size 100 --num_generations 1000

# Reproducible run
python tsp_ga.py --random_seed 123

# Save to specific folder
python tsp_ga.py --output_dir ../results/my_experiment
```

## Troubleshooting

**Error: No module named 'pygad'**
```bash
pip install pygad
```

**Error: File not found**
- Make sure you're in the `src/` directory
- Use absolute paths if needed

**Slow execution**
- Reduce `--num_generations`
- Reduce `--population_size`

**Poor results**
- Increase `--num_generations` (try 1000)
- Increase `--population_size` (try 100)
- Adjust `--mutation_probability` (try 0.05 or 0.15)

## Expected Performance

- **30 cities**: 3-8 seconds
- **Tour length**: ~300-400 units
- **Convergence**: ~200-300 generations

## File Structure

```
tsp_ga_project/
├── src/           # Source code
├── data/          # City coordinates
├── results/       # Output from runs
├── README.md      # Full documentation
└── report.md      # Technical report
```

## Quick Start Sequence

```bash
# 1. Install
pip install -r requirements.txt

# 2. Test
cd src
python test_validation.py

# 3. Run
python tsp_ga.py

# 4. Check results
ls ../results/
```

## Help

```bash
python tsp_ga.py --help
```

## More Info

- **README.md**: Complete documentation
- **report.md**: Technical details
- **QUICKSTART.md**: Installation guide
- **PROJECT_SUMMARY.md**: Overview
