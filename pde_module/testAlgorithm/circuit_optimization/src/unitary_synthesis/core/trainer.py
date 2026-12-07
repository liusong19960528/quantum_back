"""Training manager for synthesis models.

This module provides the main training loop and multi-start training
capabilities for all synthesis algorithms, with integrated logging and checkpointing.
"""

from typing import Dict, Any, Optional, List, Callable
import numpy as np
import time
from ...utils.backend import global_device
from .logger import Logger
from .saver import Saver
from .optimizer import Optimizer
from testAlgorithm.settings.basic import check_stop_callback

xp = global_device.lib
_BACKEND = global_device.backend


class TrainManager:
    """Universal training manager for synthesis models.
    
    Handles:
    - Main training loop with automatic logging
    - Multi-start parallel training with color-coded output
    - Early stopping and convergence checking
    - Automatic checkpointing and best model saving
    - Progress logging with TensorBoard support
    - History tracking and CSV export
    
    Args:
        model: Synthesis model (must inherit from BaseSynthesisModel)
        target_unitary: Target unitary matrix
        config: Training configuration
        logger: Optional Logger instance (auto-created if None)
        saver: Optional Saver instance (auto-created if None)
    
    Example:
        >>> trainer = TrainManager(model, target_unitary, {
        ...     'max_iterations': 1000,
        ...     'learning_rate': 0.01,
        ...     'num_restarts': 3,
        ...     'save_checkpoints': True,
        ...     'tensorboard_dir': './runs'
        ... })
        >>> result = trainer.train()
    """
    
    def __init__(self,
                 model: Any,  # BaseSynthesisModel
                 target_unitary: Any,
                 config: Optional[Dict[str, Any]] = None,
                 logger: Optional[Logger] = None,
                 saver: Optional[Saver] = None):
        """Initialize training manager.
        
        Args:
            model: Synthesis model instance
            target_unitary: Target unitary matrix (backend-specific)
            config: Training configuration
            logger: Optional Logger instance
            saver: Optional Saver instance
        """
        self.model = model
        self.target_unitary = target_unitary
        
        # Default configuration
        self.config = {
            'max_iterations': 1000,
            'learning_rate': 0.01,
            'optimizer': 'adam',
            'target_loss': 1e-6,
            'num_restarts': 1,
            'early_stopping_patience': 100,
            'log_interval': 100,
            'checkpoint_interval': 500,
            'save_checkpoints': False,
            'save_circuits': False,
            'circuit_save_interval': 1000,
            'verbose': True,
            'use_colors': True,
            'tensorboard_dir': None,
            'save_root': 'runs',
            'run_id': None,
            **(config if config else {})
        }
        
        # Initialize logger if not provided
        if logger is None and self.config['verbose']:
            self.logger = Logger(
                run_id=self.config['run_id'],
                verbose=True,
                log_interval=self.config['log_interval'],
                use_colors=self.config['use_colors'],
                tensorboard_dir=self.config['tensorboard_dir']
            )
        else:
            self.logger = logger
        
        # Initialize saver if checkpointing is enabled
        if saver is None and self.config['save_checkpoints']:
            self.saver = Saver(
                save_root=self.config['save_root'],
                run_id=self.logger.run_id if self.logger else None,
                backend='auto',
                verbose=self.config['verbose']
            )
            # Save configuration
            self.saver.save_config(self.config)
        else:
            self.saver = saver
        
        self.iteration = 0
        self.best_loss = float('inf')
        self.best_params = None
        self.patience_counter = 0
    
    def train(self, initial_params: Optional[Any] = None) -> Dict[str, Any]:
        """Run training process.
        
        Args:
            initial_params: Optional initial parameters
        
        Returns:
            Dictionary with training results:
            - 'final_params': Final optimized parameters
            - 'final_loss': Final loss value
            - 'loss_history': Loss history
            - 'iterations': Number of iterations
            - 'converged': Whether training converged
        """
        if self.config['num_restarts'] > 1:
            return self._train_multi_start()
        else:
            return self._train_single(initial_params)
    
    def _train_single(self, initial_params: Optional[Any] = None) -> Dict[str, Any]:
        """Single training run with logging and checkpointing.
        
        Args:
            initial_params: Optional initial parameters
        
        Returns:
            Training result dictionary
        """
        # Initialize parameters
        if initial_params is None:
            params = self.model.initialize_params()
        else:
            params = initial_params
        
        # Initialize optimizer
        optimizer = Optimizer(
            method=self.config.get('optimizer', 'adam'),
            learning_rate=self.config['learning_rate']
        )
        
        # Start logging
        if self.logger:
            self.logger.start()
        
        # Training loop
        loss_history = []
        start_time = time.time()
        
        for i in range(self.config['max_iterations']):
            check_stop_callback()
            self.iteration = i
            
            # Compute loss and gradients
            loss, grads = self.model.loss_and_grad(params, self.target_unitary)
            loss_value = float(loss)
            loss_history.append(loss_value)
            
            check_stop_callback()
            # Compute gradient norm for monitoring
            if _BACKEND == 'torch':
                grad_norm = float(xp.norm(grads).item())
            else:
                grad_norm = float(xp.linalg.norm(grads))
            
            # Log metrics
            metrics = {
                'loss': loss_value,
                'grad_norm': grad_norm,
                'learning_rate': self.config['learning_rate']
            }
            
            if self.logger:
                self.logger.log_iteration(i, metrics)
            
            if self.saver:
                self.saver.log_metrics(i, metrics)
            
            # Save checkpoint periodically
            if self.saver and i % self.config['checkpoint_interval'] == 0 and i > 0:
                model_state = {'params': params}
                self.saver.save_checkpoint(model_state, step=i, metrics=metrics)
            
            # Save best model
            if loss_value < self.best_loss:
                self.best_loss = loss_value
                self.best_params = params
                self.patience_counter = 0
                
                if self.saver:
                    model_state = {'params': params}
                    self.saver.save_best(model_state, loss_value, i, metrics)
            else:
                self.patience_counter += 1
            
            check_stop_callback()
            # Save circuit periodically
            if self.config['save_circuits'] and self.saver and i % self.config['circuit_save_interval'] == 0:
                try:
                    circuit = self.model.get_circuit(params)
                    from qiskit import qasm2
                    qasm_str = qasm2.dumps(circuit)
                    self.saver.save_circuit(qasm_str, i)
                except Exception as e:
                    if self.config['verbose']:
                        print(f"Warning: Could not save circuit: {e}")
            
            # Check convergence
            if loss_value < self.config['target_loss']:
                if self.logger:
                    self.logger.finish({'loss': loss_value, 'converged': True})
                break
            
            # Early stopping check
            if self.patience_counter >= self.config['early_stopping_patience']:
                if self.logger:
                    self.logger.finish({'loss': loss_value, 'early_stopped': True})
                break
            
            check_stop_callback()
            # Update parameters
            params = optimizer.step(params, grads)
        
        # Finish logging
        elapsed = time.time() - start_time
        final_metrics = {
            'loss': loss_value,
            'elapsed_time': elapsed,
            'iterations': i + 1
        }
        
        if self.logger:
            self.logger.finish(final_metrics)
        
        # Save final history
        if self.saver:
            self.saver.save_history()
            self.saver.save_history_csv()
            if self.config['verbose']:
                self.saver.summary()
        
        return {
            'final_params': self.best_params if self.best_params is not None else params,
            'final_loss': self.best_loss,
            'loss_history': loss_history,
            'iterations': i + 1,
            'converged': loss_value < self.config['target_loss'],
            'elapsed_time': elapsed
        }
    
    def _train_multi_start(self) -> Dict[str, Any]:
        """Multi-start training with color-coded parallel execution.
        
        Returns:
            Best training result from all restarts
        """
        num_restarts = self.config['num_restarts']
        
        if self.config['verbose']:
            print(f"\n{'='*70}")
            print(f"Running {num_restarts} parallel training runs (multi-start)")
            print(f"{'='*70}\n")
        
        results = []
        loggers = []
        savers = []
        
        # Reset color counter for this group of experiments
        # This ensures colors start from the beginning (Blue, Green, Yellow, ...)
        Logger.reset_color_counter()
        
        for i in range(num_restarts):
            # Create separate logger for each restart with auto-assigned color
            logger = Logger(
                run_id=f"{self.config.get('run_id', 'run')}_{i+1}",
                name=f"Restart-{i+1}",
                verbose=self.config['verbose'],
                log_interval=self.config['log_interval'],
                use_colors=self.config['use_colors'],
                # color_index is auto-assigned by Logger (0, 1, 2, ...)
                tensorboard_dir=self.config['tensorboard_dir']
            )
            loggers.append(logger)
            
            # Create separate saver for each restart if enabled
            if self.config['save_checkpoints']:
                saver = Saver(
                    save_root=self.config['save_root'],
                    run_id=logger.run_id,
                    backend='auto',
                    verbose=False  # Reduce verbosity for multi-start
                )
                saver.save_config({**self.config, 'restart_id': i+1})
                savers.append(saver)
            else:
                savers.append(None)
        
        # Run all restarts
        for i in range(num_restarts):
            # Temporarily replace logger and saver
            original_logger = self.logger
            original_saver = self.saver
            
            self.logger = loggers[i]
            self.saver = savers[i]
            
            # Reset state for new restart
            self.best_loss = float('inf')
            self.best_params = None
            self.patience_counter = 0
            
            # Train with random initialization
            result = self._train_single(initial_params=None)
            result['restart_id'] = i + 1
            results.append(result)
            
            # Restore original logger and saver
            self.logger = original_logger
            self.saver = original_saver
        
        # Select best result
        best_result = min(results, key=lambda r: r['final_loss'])
        best_idx = best_result['restart_id'] - 1
        
        if self.config['verbose']:
            print(f"\n{'='*70}")
            print(f"Multi-start Summary:")
            print(f"{'='*70}")
            for i, result in enumerate(results):
                marker = "🏆" if i == best_idx else "  "
                print(f"{marker} Restart {i+1}: loss={result['final_loss']:.4e}, "
                      f"iterations={result['iterations']}, "
                      f"converged={result['converged']}")
            print(f"\nBest result from Restart-{best_result['restart_id']}: "
                  f"loss={best_result['final_loss']:.4e}")
            print(f"{'='*70}\n")
        
        return best_result


__all__ = [
    "TrainManager",
]


if __name__ == "__main__":
    print("[trainer] self-test start\n")
    
    # Create a dummy model for testing
    class DummyModel:
        def initialize_params(self):
            return np.random.randn(10)
        
        def loss_and_grad(self, params, target):
            # Dummy quadratic loss with some noise
            loss = np.sum(params ** 2) + np.random.rand() * 0.01
            grads = 2 * params
            return loss, grads
        
        def get_circuit(self, params):
            # Dummy circuit for testing
            from qiskit import QuantumCircuit
            qc = QuantumCircuit(2)
            qc.h(0)
            qc.cx(0, 1)
            return qc
    
    # Create dummy target
    target = np.eye(4)
    
    # Test 1: Single training with logging
    print("--- Test 1: Single training with logging ---")
    model = DummyModel()
    trainer = TrainManager(model, target, {
        'max_iterations': 30,
        'learning_rate': 0.1,
        'verbose': True,
        'log_interval': 5,
        'use_colors': True
    })
    
    result = trainer.train()
    print(f"\nResult summary:")
    print(f"  Final loss: {result['final_loss']:.4e}")
    print(f"  Iterations: {result['iterations']}")
    print(f"  Converged: {result['converged']}")
    print(f"  Elapsed time: {result['elapsed_time']:.2f}s")
    
    # Test 2: Multi-start training with colors
    print("\n--- Test 2: Multi-start training (color-coded) ---")
    trainer_multi = TrainManager(model, target, {
        'max_iterations': 20,
        'learning_rate': 0.1,
        'num_restarts': 3,
        'verbose': True,
        'log_interval': 5,
        'use_colors': True
    })
    
    result_multi = trainer_multi.train()
    print(f"\nBest result:")
    print(f"  Final loss: {result_multi['final_loss']:.4e}")
    print(f"  From restart: {result_multi['restart_id']}")
    
    # Test 3: Training with checkpointing
    print("\n--- Test 3: Training with checkpointing ---")
    import tempfile
    import shutil
    
    temp_dir = tempfile.mkdtemp(prefix='trainer_test_')
    
    trainer_save = TrainManager(model, target, {
        'max_iterations': 25,
        'learning_rate': 0.1,
        'verbose': True,
        'log_interval': 5,
        'save_checkpoints': True,
        'checkpoint_interval': 10,
        'save_circuits': True,
        'circuit_save_interval': 15,
        'save_root': temp_dir,
        'run_id': 'test_save'
    })
    
    result_save = trainer_save.train()
    print(f"\nCheckpointing test complete")
    print(f"  Save directory: {trainer_save.saver.get_save_dir()}")
    
    # Cleanup
    shutil.rmtree(temp_dir, ignore_errors=True)
    
    print("\n[trainer] self-test done")

