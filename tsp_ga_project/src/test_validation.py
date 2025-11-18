"""
Test Validation Module
Unit and integration tests for TSP GA implementation.
"""

import unittest
import numpy as np
import os
import json
import time
import subprocess
from tsp_utils import load_cities, compute_distance_matrix, compute_tour_length, plot_tour


class TestTSPUtils(unittest.TestCase):
    """Unit tests for TSP utility functions."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        cls.cities_path = '../data/cities_30.csv'
        cls.cities = load_cities(cls.cities_path)
        cls.dist_matrix = compute_distance_matrix(cls.cities)
    
    def test_load_cities(self):
        """Test loading cities from CSV."""
        cities = load_cities(self.cities_path)
        
        # Check shape
        self.assertEqual(cities.shape[0], 30, "Should load 30 cities")
        self.assertEqual(cities.shape[1], 2, "Should have 2 coordinates per city")
        
        # Check data type
        self.assertTrue(isinstance(cities, np.ndarray), "Should return numpy array")
        
        # Check value ranges
        self.assertTrue(np.all(cities >= 0), "All coordinates should be >= 0")
        self.assertTrue(np.all(cities <= 100), "All coordinates should be <= 100")
        
        print("✓ test_load_cities passed")
    
    def test_distance_matrix_shape(self):
        """Test distance matrix has correct shape."""
        n_cities = len(self.cities)
        
        self.assertEqual(self.dist_matrix.shape, (n_cities, n_cities),
                        "Distance matrix should be square")
        
        print("✓ test_distance_matrix_shape passed")
    
    def test_distance_matrix_symmetry(self):
        """Test distance matrix is symmetric."""
        # Check if matrix is symmetric
        is_symmetric = np.allclose(self.dist_matrix, self.dist_matrix.T)
        self.assertTrue(is_symmetric, "Distance matrix should be symmetric")
        
        print("✓ test_distance_matrix_symmetry passed")
    
    def test_distance_matrix_diagonal(self):
        """Test distance matrix diagonal is zero."""
        diagonal = np.diag(self.dist_matrix)
        self.assertTrue(np.allclose(diagonal, 0), 
                       "Distance from city to itself should be 0")
        
        print("✓ test_distance_matrix_diagonal passed")
    
    def test_distance_matrix_positive(self):
        """Test all distances are positive (except diagonal)."""
        # Create mask for off-diagonal elements
        n = len(self.dist_matrix)
        mask = ~np.eye(n, dtype=bool)
        
        off_diagonal = self.dist_matrix[mask]
        self.assertTrue(np.all(off_diagonal > 0),
                       "All off-diagonal distances should be positive")
        
        print("✓ test_distance_matrix_positive passed")
    
    def test_tour_length_simple(self):
        """Test tour length calculation with simple sequential tour."""
        tour = list(range(len(self.cities)))
        length = compute_tour_length(tour, self.dist_matrix)
        
        # Should be a finite positive number
        self.assertTrue(length > 0, "Tour length should be positive")
        self.assertTrue(np.isfinite(length), "Tour length should be finite")
        
        print(f"✓ test_tour_length_simple passed (length: {length:.2f})")
    
    def test_tour_length_reversed(self):
        """Test that reversed tour has same length."""
        tour = list(range(len(self.cities)))
        reversed_tour = list(reversed(tour))
        
        length1 = compute_tour_length(tour, self.dist_matrix)
        length2 = compute_tour_length(reversed_tour, self.dist_matrix)
        
        # Should be equal (within numerical precision)
        self.assertAlmostEqual(length1, length2, places=5,
                              msg="Reversed tour should have same length")
        
        print("✓ test_tour_length_reversed passed")
    
    def test_permutation_validity(self):
        """Test that random permutations are valid tours."""
        np.random.seed(42)
        
        for _ in range(10):
            tour = np.random.permutation(len(self.cities)).tolist()
            
            # Check it's a valid permutation
            self.assertEqual(len(tour), len(self.cities),
                           "Tour should have all cities")
            self.assertEqual(len(set(tour)), len(self.cities),
                           "Tour should have unique cities")
            self.assertEqual(set(tour), set(range(len(self.cities))),
                           "Tour should contain all city indices")
            
            # Check length computation works
            length = compute_tour_length(tour, self.dist_matrix)
            self.assertTrue(length > 0, "Tour length should be positive")
            self.assertTrue(np.isfinite(length), "Tour length should be finite")
        
        print("✓ test_permutation_validity passed")
    
    def test_plot_tour(self):
        """Test that tour plotting creates output file."""
        tour = list(range(len(self.cities)))
        output_path = '../results/test_plot.png'
        
        # Ensure results directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Plot tour
        plot_tour(self.cities, tour, output_path, "Test Tour")
        
        # Check file was created
        self.assertTrue(os.path.exists(output_path),
                       "Plot file should be created")
        
        # Check file size is reasonable (> 1KB)
        file_size = os.path.getsize(output_path)
        self.assertGreater(file_size, 1000,
                          "Plot file should be non-trivial size")
        
        print(f"✓ test_plot_tour passed (file size: {file_size} bytes)")


class TestTSPGAIntegration(unittest.TestCase):
    """Integration tests for TSP GA."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        cls.cities_path = '../data/cities_30.csv'
        cls.test_output_dir = '../results/test_run'
    
    def test_ga_execution(self):
        """Test that GA runs and produces output files."""
        print("\nRunning GA integration test (this may take 10-30 seconds)...")
        
        cmd = [
            'python', 'tsp_ga.py',
            '--cities', self.cities_path,
            '--population_size', '30',
            '--num_generations', '100',
            '--mutation_probability', '0.1',
            '--crossover_type', 'single_point',
            '--random_seed', '42',
            '--output_dir', self.test_output_dir
        ]
        
        start_time = time.time()
        
        result = subprocess.run(cmd,
                              capture_output=True,
                              text=True,
                              cwd=os.path.dirname(__file__),
                              timeout=60)
        
        elapsed_time = time.time() - start_time
        
        # Check execution was successful
        self.assertEqual(result.returncode, 0,
                        f"GA should execute successfully. Error: {result.stderr}")
        
        print(f"  GA completed in {elapsed_time:.2f} seconds")
        
        # Check output files exist
        expected_files = [
            'best_tour.json',
            'best_length.txt',
            'best_fitness_curve.png',
            'best_tour.png',
            'run_log.json',
            'best_fitness_over_time.json'
        ]
        
        for filename in expected_files:
            filepath = os.path.join(self.test_output_dir, filename)
            self.assertTrue(os.path.exists(filepath),
                          f"Output file {filename} should exist")
        
        print("✓ test_ga_execution passed - all output files created")
    
    def test_ga_results_valid(self):
        """Test that GA results are valid."""
        # Load best tour
        best_tour_path = os.path.join(self.test_output_dir, 'best_tour.json')
        with open(best_tour_path, 'r') as f:
            tour_data = json.load(f)
        
        best_tour = tour_data['tour']
        tour_length = tour_data['length']
        fitness = tour_data['fitness']
        
        # Check tour is valid permutation
        self.assertEqual(len(best_tour), 30, "Tour should have 30 cities")
        self.assertEqual(len(set(best_tour)), 30, "Tour should have unique cities")
        self.assertEqual(set(best_tour), set(range(30)),
                        "Tour should contain all city indices")
        
        # Check tour length is positive and finite
        self.assertTrue(tour_length > 0, "Tour length should be positive")
        self.assertTrue(np.isfinite(tour_length), "Tour length should be finite")
        
        # Check fitness is positive and finite
        self.assertTrue(fitness > 0, "Fitness should be positive")
        self.assertTrue(np.isfinite(fitness), "Fitness should be finite")
        
        # Verify fitness calculation
        expected_fitness = 1.0 / (1.0 + tour_length)
        self.assertAlmostEqual(fitness, expected_fitness, places=6,
                              msg="Fitness should match formula: 1/(1+length)")
        
        print(f"✓ test_ga_results_valid passed (length: {tour_length:.2f}, fitness: {fitness:.6f})")
    
    def test_ga_reproducibility(self):
        """Test that GA with same seed produces identical results."""
        print("\nTesting reproducibility (this may take 20-60 seconds)...")
        
        output_dir1 = '../results/test_repro_1'
        output_dir2 = '../results/test_repro_2'
        
        common_args = [
            'python', 'tsp_ga.py',
            '--cities', self.cities_path,
            '--population_size', '30',
            '--num_generations', '100',
            '--mutation_probability', '0.1',
            '--crossover_type', 'single_point',
            '--random_seed', '123'
        ]
        
        # Run 1
        cmd1 = common_args + ['--output_dir', output_dir1]
        result1 = subprocess.run(cmd1, capture_output=True, text=True,
                               cwd=os.path.dirname(__file__), timeout=60)
        self.assertEqual(result1.returncode, 0, "First run should succeed")
        
        # Run 2
        cmd2 = common_args + ['--output_dir', output_dir2]
        result2 = subprocess.run(cmd2, capture_output=True, text=True,
                               cwd=os.path.dirname(__file__), timeout=60)
        self.assertEqual(result2.returncode, 0, "Second run should succeed")
        
        # Load both results
        with open(os.path.join(output_dir1, 'best_tour.json'), 'r') as f:
            tour1 = json.load(f)
        
        with open(os.path.join(output_dir2, 'best_tour.json'), 'r') as f:
            tour2 = json.load(f)
        
        # Check tours are identical
        self.assertEqual(tour1['tour'], tour2['tour'],
                        "Same seed should produce identical tours")
        self.assertAlmostEqual(tour1['length'], tour2['length'], places=10,
                              msg="Same seed should produce identical lengths")
        
        print(f"✓ test_ga_reproducibility passed (both runs produced length: {tour1['length']:.2f})")
    
    def test_ga_performance(self):
        """Test that GA completes within reasonable time."""
        print("\nTesting performance (30-city TSP should finish < 10 seconds)...")
        
        output_dir = '../results/test_performance'
        
        cmd = [
            'python', 'tsp_ga.py',
            '--cities', self.cities_path,
            '--population_size', '50',
            '--num_generations', '200',
            '--mutation_probability', '0.1',
            '--crossover_type', 'single_point',
            '--random_seed', '42',
            '--output_dir', output_dir
        ]
        
        start_time = time.time()
        result = subprocess.run(cmd, capture_output=True, text=True,
                              cwd=os.path.dirname(__file__), timeout=15)
        elapsed_time = time.time() - start_time
        
        self.assertEqual(result.returncode, 0, "GA should execute successfully")
        self.assertLess(elapsed_time, 10.0,
                       f"GA should complete in < 10 seconds (took {elapsed_time:.2f}s)")
        
        print(f"✓ test_ga_performance passed ({elapsed_time:.2f} seconds)")


def run_all_tests():
    """Run all tests and print summary."""
    print(f"\n{'='*60}")
    print(f"TSP GA Test Suite")
    print(f"{'='*60}\n")
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add tests
    suite.addTests(loader.loadTestsFromTestCase(TestTSPUtils))
    suite.addTests(loader.loadTestsFromTestCase(TestTSPGAIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"Test Summary")
    print(f"{'='*60}")
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"{'='*60}\n")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
