"""Experiment saving and checkpointing utilities.

This module provides tools for saving experiment results, checkpoints,
and metadata during training.
"""

import os
import json
import numpy as np
import time
import shutil
from typing import Dict, Any, Optional, List
from pathlib import Path


class Saver:
    """Experiment Saver for checkpointing, best model tracking, and metadata.

    Features:
    - Automatic experiment directory creation (based on run_id)
    - Model/circuit states, optimizer states, config, and metrics saving
    - Best model tracking with automatic saving
    - Backend-agnostic (supports PyTorch, JAX, NumPy)
    - History logging and CSV export
    - Checkpoint cleanup (keep only N best/recent)
    
    Args:
        save_root: Root directory for all experiments (default: "runs")
        run_id: Unique identifier for this run (auto-generated if None)
        backend: Backend for saving ('torch', 'numpy', 'jax', 'auto')
        keep_best_n: Number of best checkpoints to keep (None = keep all)
        keep_recent_n: Number of recent checkpoints to keep (None = keep all)
        verbose: Enable console output
    
    Example:
        >>> saver = Saver(run_id='exp001', backend='torch')
        >>> saver.save_config({'lr': 0.01, 'batch_size': 32})
        >>> saver.save_checkpoint(model_state, step=100, metrics={'loss': 0.5})
        >>> saver.save_best(model_state, loss=0.3, step=100)
    """

    def __init__(self, 
                 save_root: str = "runs", 
                 run_id: Optional[str] = None,
                 backend: str = 'auto',
                 keep_best_n: Optional[int] = 5,
                 keep_recent_n: Optional[int] = 3,
                 verbose: bool = True):
        """Initialize Saver.
        
        Args:
            save_root: Root directory for experiments
            run_id: Unique run identifier (auto-generated if None)
            backend: Backend for saving ('torch', 'numpy', 'jax', 'auto')
            keep_best_n: Number of best checkpoints to keep
            keep_recent_n: Number of recent checkpoints to keep
            verbose: Enable console output
        """
        self.run_id = run_id or self._generate_run_id()
        self.save_dir = os.path.join(save_root, self.run_id)
        self.backend = self._detect_backend() if backend == 'auto' else backend
        self.keep_best_n = keep_best_n
        self.keep_recent_n = keep_recent_n
        self.verbose = verbose
        
        # Create directories
        os.makedirs(self.save_dir, exist_ok=True)
        os.makedirs(os.path.join(self.save_dir, 'checkpoints'), exist_ok=True)
        os.makedirs(os.path.join(self.save_dir, 'circuits'), exist_ok=True)
        
        # Tracking
        self.best_loss = float("inf")
        self.best_checkpoints = []  # List of (loss, step, path)
        self.recent_checkpoints = []  # List of (step, path)
        self.history = []  # Training history
        
        if self.verbose:
            print(f"[Saver] Initialized: {self.save_dir}")
            print(f"[Saver] Backend: {self.backend}")
    
    @staticmethod
    def _generate_run_id() -> str:
        """Generate unique run ID with timestamp."""
        import uuid
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        short_uuid = str(uuid.uuid4())[:8]
        return f"{timestamp}_{short_uuid}"
    
    @staticmethod
    def _detect_backend() -> str:
        """Auto-detect available backend."""
        try:
            import torch
            return 'torch'
        except ImportError:
            pass
        
        try:
            import jax
            return 'jax'
        except ImportError:
            pass
        
        return 'numpy'

    def save_config(self, config: Dict[str, Any]):
        """Save experiment configuration.
        
        Args:
            config: Configuration dictionary (hyperparams, model info, etc.)
        """
        # Add metadata
        config_with_meta = {
            'run_id': self.run_id,
            'timestamp': time.strftime("%Y-%m-%d %H:%M:%S"),
            'backend': self.backend,
            **config
        }
        
        path = os.path.join(self.save_dir, "config.json")
        with open(path, "w") as f:
            json.dump(config_with_meta, f, indent=2)
        
        if self.verbose:
            print(f"[Saver] Config saved: {path}")
    
    def _save_state(self, state: Dict[str, Any], path: str):
        """Save state dict using appropriate backend.
        
        Args:
            state: State dictionary to save
            path: File path
        """
        if self.backend == 'torch':
            import torch
            torch.save(state, path)
        elif self.backend == 'jax':
            # JAX: save as NumPy arrays
            import pickle
            with open(path, 'wb') as f:
                pickle.dump(state, f)
        else:  # numpy
            np.savez(path, **state)
    
    def _load_state(self, path: str) -> Dict[str, Any]:
        """Load state dict using appropriate backend.
        
        Args:
            path: File path
        
        Returns:
            Loaded state dictionary
        """
        if self.backend == 'torch':
            import torch
            return torch.load(path)
        elif self.backend == 'jax':
            import pickle
            with open(path, 'rb') as f:
                return pickle.load(f)
        else:  # numpy
            data = np.load(path, allow_pickle=True)
            return dict(data)

    def save_checkpoint(self, 
                       model_state: Dict[str, Any], 
                       optimizer_state: Optional[Dict[str, Any]] = None, 
                       step: Optional[int] = None, 
                       metrics: Optional[Dict[str, Any]] = None):
        """Save checkpoint.
        
        Args:
            model_state: Model/ansatz state dictionary
            optimizer_state: Optimizer state (optional)
            step: Training step number (optional)
            metrics: Additional metrics to save (optional)
        """
        filename = f"checkpoint_{step:06d}.pt" if step is not None else "checkpoint_latest.pt"
        path = os.path.join(self.save_dir, 'checkpoints', filename)
        
        checkpoint = {
            "step": step,
            "model": model_state,
            "optimizer": optimizer_state,
            "metrics": metrics,
            "timestamp": time.time(),
        }
        
        self._save_state(checkpoint, path)
        
        # Track recent checkpoints
        if step is not None:
            self.recent_checkpoints.append((step, path))
            self._cleanup_recent_checkpoints()
        
        if self.verbose:
            print(f"[Saver] Checkpoint saved: {filename}")

    def save_best(self, 
                  model_state: Dict[str, Any], 
                  loss: float, 
                  step: int, 
                  metrics: Optional[Dict[str, Any]] = None):
        """Save best model if loss improves.
        
        Args:
            model_state: Model/ansatz state dictionary
            loss: Current loss value
            step: Training step number
            metrics: Additional metrics (optional)
        """
        if loss < self.best_loss:
            self.best_loss = loss
            
            # Save as best checkpoint
            path = os.path.join(self.save_dir, "best_checkpoint.pt")
            checkpoint = {
                "step": step,
                "best_loss": loss,
                "model": model_state,
                "metrics": metrics,
                "timestamp": time.time(),
            }
            self._save_state(checkpoint, path)
            
            # Track best checkpoints for cleanup
            self.best_checkpoints.append((loss, step, path))
            self.best_checkpoints.sort(key=lambda x: x[0])  # Sort by loss
            self._cleanup_best_checkpoints()
            
            if self.verbose:
                print(f"[Saver] 🏆 New best model (loss={loss:.4e}, step={step})")
            
            return True
        return False
    
    def _cleanup_best_checkpoints(self):
        """Remove old best checkpoints, keep only top N."""
        if self.keep_best_n is not None and len(self.best_checkpoints) > self.keep_best_n:
            # Remove checkpoints beyond keep_best_n
            to_remove = self.best_checkpoints[self.keep_best_n:]
            for loss, step, path in to_remove:
                if os.path.exists(path) and 'best_checkpoint' not in path:
                    os.remove(path)
            self.best_checkpoints = self.best_checkpoints[:self.keep_best_n]
    
    def _cleanup_recent_checkpoints(self):
        """Remove old checkpoints, keep only recent N."""
        if self.keep_recent_n is not None and len(self.recent_checkpoints) > self.keep_recent_n:
            # Remove oldest checkpoints
            to_remove = self.recent_checkpoints[:-self.keep_recent_n]
            for step, path in to_remove:
                if os.path.exists(path):
                    os.remove(path)
            self.recent_checkpoints = self.recent_checkpoints[-self.keep_recent_n:]

    def save_circuit(self, circuit_qasm: str, step: int, name: Optional[str] = None):
        """Save circuit as QASM file.
        
        Args:
            circuit_qasm: QASM string
            step: Training step number
            name: Optional descriptive name (default: use step)
        """
        if name:
            filename = f"circuit_{name}_step{step:06d}.qasm"
        else:
            filename = f"circuit_step{step:06d}.qasm"
        
        path = os.path.join(self.save_dir, 'circuits', filename)
        with open(path, "w") as f:
            f.write(circuit_qasm)
        
        if self.verbose:
            print(f"[Saver] Circuit saved: {filename}")
    
    def log_metrics(self, step: int, metrics: Dict[str, Any]):
        """Log metrics to history.
        
        Args:
            step: Training step
            metrics: Metrics dictionary
        """
        record = {
            'step': step,
            'timestamp': time.time(),
            **metrics
        }
        self.history.append(record)
    
    def save_history(self, filename: str = "history.json"):
        """Save training history to JSON file.
        
        Args:
            filename: Output filename (default: history.json)
        """
        path = os.path.join(self.save_dir, filename)
        with open(path, 'w') as f:
            json.dump(self.history, f, indent=2)
        
        if self.verbose:
            print(f"[Saver] History saved: {filename}")
    
    def save_history_csv(self, filename: str = "history.csv"):
        """Save training history to CSV file.
        
        Args:
            filename: Output filename (default: history.csv)
        """
        if not self.history:
            return
        
        import csv
        path = os.path.join(self.save_dir, filename)
        
        # Get all unique keys
        keys = set()
        for record in self.history:
            keys.update(record.keys())
        keys = sorted(keys)
        
        with open(path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(self.history)
        
        if self.verbose:
            print(f"[Saver] History CSV saved: {filename}")
    
    def load_checkpoint(self, checkpoint_name: str = "best_checkpoint.pt") -> Dict[str, Any]:
        """Load checkpoint.
        
        Args:
            checkpoint_name: Checkpoint filename (default: best_checkpoint.pt)
        
        Returns:
            Loaded checkpoint dictionary
        """
        path = os.path.join(self.save_dir, checkpoint_name)
        if not os.path.exists(path):
            path = os.path.join(self.save_dir, 'checkpoints', checkpoint_name)
        
        if not os.path.exists(path):
            raise FileNotFoundError(f"Checkpoint not found: {checkpoint_name}")
        
        checkpoint = self._load_state(path)
        
        if self.verbose:
            step = checkpoint.get('step', 'unknown')
            print(f"[Saver] Loaded checkpoint: {checkpoint_name} (step={step})")
        
        return checkpoint
    
    def is_best(self, loss: float) -> bool:
        """Check if current loss is the best so far.
        
        Args:
            loss: Current loss value
        
        Returns:
            True if this is the best loss
        """
        return loss < self.best_loss
    
    def get_save_dir(self) -> str:
        """Get the save directory path.
        
        Returns:
            Absolute path to save directory
        """
        return os.path.abspath(self.save_dir)
    
    def summary(self):
        """Print summary of saved files."""
        print(f"\n{'='*60}")
        print(f"Experiment Summary: {self.run_id}")
        print(f"{'='*60}")
        print(f"Save directory: {self.get_save_dir()}")
        print(f"Best loss: {self.best_loss:.4e}")
        print(f"Checkpoints saved: {len(self.recent_checkpoints)}")
        print(f"History records: {len(self.history)}")
        
        # List files
        config_path = os.path.join(self.save_dir, "config.json")
        if os.path.exists(config_path):
            print(f"✓ Config: config.json")
        
        best_path = os.path.join(self.save_dir, "best_checkpoint.pt")
        if os.path.exists(best_path):
            print(f"✓ Best checkpoint: best_checkpoint.pt")
        
        circuits_dir = os.path.join(self.save_dir, 'circuits')
        if os.path.exists(circuits_dir):
            n_circuits = len(os.listdir(circuits_dir))
            print(f"✓ Circuits: {n_circuits} files")
        
        print(f"{'='*60}\n")


__all__ = [
    "Saver",
]


if __name__ == "__main__":
    print("[saver] self-test start\n")
    
    import tempfile
    import shutil
    
    # Create temporary directory for testing
    test_root = tempfile.mkdtemp(prefix='saver_test_')
    print(f"Test directory: {test_root}\n")
    
    # Test 1: Basic saver initialization
    print("--- Test 1: Saver initialization ---")
    saver = Saver(save_root=test_root, run_id='test_exp001', backend='numpy', verbose=True)
    print(f"Run ID: {saver.run_id}")
    print(f"Backend: {saver.backend}")
    print(f"Save dir: {saver.get_save_dir()}\n")
    
    # Test 2: Save config
    print("--- Test 2: Save configuration ---")
    config = {
        'learning_rate': 0.01,
        'num_qubits': 4,
        'ansatz_type': 'ring',
        'optimizer': 'adam'
    }
    saver.save_config(config)
    
    # Test 3: Save checkpoints
    print("\n--- Test 3: Save checkpoints ---")
    for step in [0, 100, 200, 300, 400]:
        model_state = {'angles': np.random.rand(10)}
        metrics = {'loss': 1.0 / (step + 1), 'acc': 0.5 + step * 0.001}
        saver.save_checkpoint(model_state, step=step, metrics=metrics)
        saver.log_metrics(step, metrics)
    
    # Test 4: Save best models
    print("\n--- Test 4: Save best models ---")
    for step, loss in [(50, 0.5), (150, 0.3), (250, 0.15), (350, 0.08), (450, 0.05)]:
        model_state = {'angles': np.random.rand(10)}
        metrics = {'loss': loss, 'acc': 0.9}
        was_best = saver.save_best(model_state, loss, step, metrics)
        print(f"  Step {step}: loss={loss:.2f}, was_best={was_best}")
    
    # Test 5: Save circuits
    print("\n--- Test 5: Save circuits ---")
    test_qasm = """OPENQASM 2.0;
include "qelib1.inc";
qreg q[2];
h q[0];
cx q[0], q[1];
"""
    saver.save_circuit(test_qasm, step=100, name='bell_state')
    saver.save_circuit(test_qasm, step=200)
    
    # Test 6: Save history
    print("\n--- Test 6: Save history ---")
    saver.save_history()
    saver.save_history_csv()
    
    # Test 7: Load checkpoint
    print("\n--- Test 7: Load checkpoint ---")
    try:
        checkpoint = saver.load_checkpoint("best_checkpoint.pt")
        print(f"Loaded checkpoint:")
        print(f"  Step: {checkpoint['step']}")
        print(f"  Best loss: {checkpoint['best_loss']:.4e}")
        print(f"  Has model: {'model' in checkpoint}")
    except Exception as e:
        print(f"Error loading: {e}")
    
    # Test 8: Summary
    print("\n--- Test 8: Experiment summary ---")
    saver.summary()
    
    # Test 9: Test auto-backend detection
    print("\n--- Test 9: Auto-backend detection ---")
    saver_auto = Saver(save_root=test_root, run_id='test_auto', backend='auto', verbose=False)
    print(f"Auto-detected backend: {saver_auto.backend}")
    
    # Test 10: Test checkpoint cleanup
    print("\n--- Test 10: Checkpoint cleanup ---")
    saver_cleanup = Saver(
        save_root=test_root, 
        run_id='test_cleanup',
        keep_best_n=2,
        keep_recent_n=2,
        verbose=True
    )
    
    # Create many checkpoints
    for step in range(10):
        model_state = {'angles': np.random.rand(5)}
        loss = 1.0 / (step + 1)
        saver_cleanup.save_checkpoint(model_state, step=step)
        saver_cleanup.save_best(model_state, loss, step)
    
    print(f"\nAfter cleanup:")
    print(f"  Recent checkpoints kept: {len(saver_cleanup.recent_checkpoints)}")
    print(f"  Best checkpoints tracked: {len(saver_cleanup.best_checkpoints)}")
    
    # Cleanup test directory
    print(f"\nCleaning up test directory...")
    shutil.rmtree(test_root, ignore_errors=True)
    
    print("\n[saver] self-test done")
