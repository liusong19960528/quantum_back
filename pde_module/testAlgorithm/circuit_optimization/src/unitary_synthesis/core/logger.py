"""Logging and monitoring utilities.

This module provides logging capabilities for training progress with optional
color highlighting and TensorBoard integration.
"""

from typing import Dict, Any, Optional, List
import time
import uuid
import os


# ANSI color codes for terminal output
class Colors:
    """ANSI color codes for terminal output."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    MAGENTA = '\033[35m'
    YELLOW = '\033[33m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    
    # Color palette for different runs
    RUN_COLORS = [
        '\033[94m',   # Blue
        '\033[92m',   # Green
        '\033[93m',   # Yellow
        '\033[95m',   # Magenta
        '\033[96m',   # Cyan
        '\033[91m',   # Red
        '\033[97m',   # White
        '\033[35m',   # Purple
    ]
    
    @staticmethod
    def disable():
        """Disable all colors."""
        Colors.HEADER = ''
        Colors.OKBLUE = ''
        Colors.OKCYAN = ''
        Colors.OKGREEN = ''
        Colors.WARNING = ''
        Colors.FAIL = ''
        Colors.MAGENTA = ''
        Colors.YELLOW = ''
        Colors.ENDC = ''
        Colors.BOLD = ''
        Colors.UNDERLINE = ''
        Colors.RUN_COLORS = [''] * 8


class Logger:
    """Logger for training progress with multi-run support, colors, and TensorBoard.
    
    Features:
    - Console output with run identification
    - Each run gets a unique color for easy visual distinction
    - Loss history tracking
    - Timing information
    - Support for parallel experiments via run_id
    - Optional TensorBoard integration
    
    Args:
        run_id: Unique identifier for this run (auto-generated if None)
        verbose: Whether to print to console
        log_interval: Logging frequency (iterations)
        name: Optional name/description for this run
        use_colors: Enable ANSI color codes (default: True)
        color_index: Index for run color (auto-assigned if None)
        tensorboard_dir: Directory for TensorBoard logs (None to disable)
    
    Example:
        >>> # Single run with colors
        >>> logger = Logger(verbose=True, log_interval=100, use_colors=True)
        >>> logger.log_iteration(0, {'loss': 0.5})
        
        >>> # Multiple parallel runs with different colors
        >>> logger1 = Logger(run_id='exp1', name='Baseline', color_index=0)  # Blue
        >>> logger2 = Logger(run_id='exp2', name='Improved', color_index=1)  # Green
    """
    
    _color_counter = 0  # Class variable to auto-assign colors
    _active_loggers = []  # Track active loggers for color management
    
    def __init__(self, 
                 run_id: Optional[str] = None,
                 verbose: bool = True,
                 log_interval: int = 100,
                 name: Optional[str] = None,
                 use_colors: bool = True,
                 color_index: Optional[int] = None,
                 tensorboard_dir: Optional[str] = None):
        """Initialize logger.
        
        Args:
            run_id: Unique identifier for this run (auto-generated if None)
            verbose: Enable console output
            log_interval: Iterations between logs
            name: Optional descriptive name for this run
            use_colors: Enable ANSI color codes for terminal output
            color_index: Index for run color (auto-assigned if None, recommended for parallel runs)
            tensorboard_dir: Directory for TensorBoard logs (None to disable)
        """
        self.run_id = run_id or self._generate_run_id()
        self.name = name
        self.verbose = verbose
        self.log_interval = log_interval
        self.use_colors = use_colors
        self.start_time = None
        self.history = []
        
        # Assign color for this run
        if color_index is None:
            # Auto-assign next available color
            self.color_index = Logger._color_counter % len(Colors.RUN_COLORS)
            Logger._color_counter += 1
        else:
            # Use specified color index
            self.color_index = color_index % len(Colors.RUN_COLORS)
        
        self.run_color = Colors.RUN_COLORS[self.color_index] if use_colors else ''
        
        # Register this logger
        Logger._active_loggers.append(self)
        
        # Disable colors if requested
        if not use_colors:
            Colors.disable()
        
        # Initialize TensorBoard writer if requested
        self.tensorboard_writer = None
        if tensorboard_dir is not None:
            self._init_tensorboard(tensorboard_dir)
    
    def _init_tensorboard(self, tensorboard_dir: str):
        """Initialize TensorBoard writer.
        
        Args:
            tensorboard_dir: Base directory for TensorBoard logs
        """
        try:
            from torch.utils.tensorboard import SummaryWriter
            
            # Create log directory for this run
            log_dir = os.path.join(tensorboard_dir, self.run_id)
            os.makedirs(log_dir, exist_ok=True)
            
            self.tensorboard_writer = SummaryWriter(log_dir=log_dir)
            
            if self.verbose:
                print(f"{Colors.OKCYAN}TensorBoard logging enabled: {log_dir}{Colors.ENDC}")
        except ImportError:
            if self.verbose:
                print(f"{Colors.WARNING}Warning: TensorBoard not available (torch not installed){Colors.ENDC}")
            self.tensorboard_writer = None
    
    @staticmethod
    def _generate_run_id() -> str:
        """Generate a unique run ID.
        
        Returns:
            Unique identifier string (timestamp + short UUID)
        """
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        short_uuid = str(uuid.uuid4())[:8]
        return f"{timestamp}_{short_uuid}"
    
    @classmethod
    def reset_color_counter(cls):
        """Reset color counter for a new group of experiments.
        
        Useful when starting a new set of parallel experiments to ensure
        colors start from the beginning of the palette.
        """
        cls._color_counter = 0
    
    @classmethod
    def get_active_loggers(cls) -> List['Logger']:
        """Get list of active loggers.
        
        Returns:
            List of Logger instances
        """
        return cls._active_loggers.copy()
    
    def _format_prefix(self) -> str:
        """Format log prefix with run identification and unique color.
        
        Returns:
            Formatted prefix string with run-specific color
        """
        if self.name:
            prefix = f"[{self.run_id}|{self.name}]"
        else:
            prefix = f"[{self.run_id}]"
        
        if self.use_colors:
            return f"{Colors.BOLD}{self.run_color}{prefix}{Colors.ENDC}"
        return prefix
    
    def start(self):
        """Mark training start."""
        self.start_time = time.time()
        if self.verbose:
            prefix = self._format_prefix()
            separator = f"{Colors.BOLD}{'=' * 70}{Colors.ENDC}" if self.use_colors else "=" * 70
            start_msg = f"{Colors.OKGREEN}Training started{Colors.ENDC}" if self.use_colors else "Training started"
            print(separator)
            print(f"{prefix} {start_msg}")
            print(separator)
    
    def log_iteration(self, iteration: int, metrics: Dict[str, Any]):
        """Log iteration metrics to console and TensorBoard.
        
        Args:
            iteration: Current iteration number
            metrics: Dictionary of metrics to log
        """
        # Store with run_id for multi-run tracking
        record = {
            'run_id': self.run_id,
            'iteration': iteration,
            **metrics
        }
        if self.name:
            record['name'] = self.name
        
        self.history.append(record)
        
        # Log to TensorBoard if available
        if self.tensorboard_writer is not None:
            for key, value in metrics.items():
                if isinstance(value, (int, float)):
                    self.tensorboard_writer.add_scalar(key, value, iteration)
        
        # Console logging
        if self.verbose and iteration % self.log_interval == 0:
            prefix = self._format_prefix()
            loss = metrics.get('loss', 0)
            
            # Format loss
            loss_str = f"{loss:.2e}"
            
            # Format additional metrics if present
            extra_metrics = []
            for key, value in metrics.items():
                if key != 'loss':
                    if isinstance(value, float):
                        extra_metrics.append(f"{key}={value:.2e}")
                    else:
                        extra_metrics.append(f"{key}={value}")
            
            if extra_metrics:
                extra_str = ", " + ", ".join(extra_metrics)
            else:
                extra_str = ""
            
            print(f"{prefix} Iter {iteration:5d}: loss={loss_str}{extra_str}")
    
    def finish(self, final_metrics: Optional[Dict[str, Any]] = None):
        """Log training completion and close TensorBoard writer.
        
        Args:
            final_metrics: Final metrics (optional)
        """
        if self.verbose:
            prefix = self._format_prefix()
            elapsed = time.time() - self.start_time if self.start_time else 0
            
            separator = f"{Colors.BOLD}{'=' * 70}{Colors.ENDC}" if self.use_colors else "=" * 70
            complete_msg = f"{Colors.OKGREEN}Training completed in {elapsed:.2f}s{Colors.ENDC}" if self.use_colors else f"Training completed in {elapsed:.2f}s"
            
            print(separator)
            print(f"{prefix} {complete_msg}")
            if final_metrics:
                final_loss = final_metrics.get('loss', 'N/A')
                if isinstance(final_loss, float):
                    loss_str = f"{final_loss:.2e}"
                else:
                    loss_str = str(final_loss)
                print(f"{prefix} Final loss: {loss_str}")
            print(separator)
        
        # Close TensorBoard writer
        if self.tensorboard_writer is not None:
            self.tensorboard_writer.close()
    
    def get_history(self) -> List[Dict[str, Any]]:
        """Get full training history.
        
        Returns:
            List of metric dictionaries (each includes run_id)
        """
        return self.history


__all__ = [
    "Logger",
]


if __name__ == "__main__":
    print(f"{Colors.BOLD}[logger] self-test start{Colors.ENDC}\n")
    
    # Test 1: Multiple parallel runs with DIFFERENT COLORS
    print(f"{Colors.BOLD}--- Test 1: Multiple parallel runs (different colors) ---{Colors.ENDC}")
    print("Each run will have its own color for easy visual distinction\n")
    
    # Create 4 loggers with different colors
    logger_exp1 = Logger(run_id='exp1', name='Baseline', verbose=True, log_interval=3, color_index=0)  # Blue
    logger_exp2 = Logger(run_id='exp2', name='Improved', verbose=True, log_interval=3, color_index=1)  # Green
    logger_exp3 = Logger(run_id='exp3', name='Advanced', verbose=True, log_interval=3, color_index=2)  # Yellow
    logger_exp4 = Logger(run_id='exp4', name='Optimal', verbose=True, log_interval=3, color_index=3)  # Magenta
    
    print(f"Logger colors assigned:")
    print(f"  exp1 (Baseline): Blue")
    print(f"  exp2 (Improved): Green")
    print(f"  exp3 (Advanced): Yellow")
    print(f"  exp4 (Optimal): Magenta\n")
    
    logger_exp1.start()
    logger_exp2.start()
    logger_exp3.start()
    logger_exp4.start()
    
    # Simulate parallel training (interleaved logs)
    for i in range(12):
        logger_exp1.log_iteration(i, {'loss': 1.0 / (i + 1), 'acc': 0.5 + i * 0.02})
        logger_exp2.log_iteration(i, {'loss': 0.8 / (i + 1), 'acc': 0.6 + i * 0.025})
        logger_exp3.log_iteration(i, {'loss': 0.6 / (i + 1), 'acc': 0.7 + i * 0.02})
        logger_exp4.log_iteration(i, {'loss': 0.4 / (i + 1), 'acc': 0.8 + i * 0.015})
    
    logger_exp1.finish({'loss': 0.083})
    logger_exp2.finish({'loss': 0.067})
    logger_exp3.finish({'loss': 0.050})
    logger_exp4.finish({'loss': 0.033})
    
    # Test 2: Auto-assigned colors
    print(f"\n{Colors.BOLD}--- Test 2: Auto-assigned colors ---{Colors.ENDC}")
    print("Colors are automatically assigned when not specified\n")
    
    logger_auto1 = Logger(name='Auto1', verbose=True, log_interval=2)
    logger_auto2 = Logger(name='Auto2', verbose=True, log_interval=2)
    
    logger_auto1.start()
    logger_auto2.start()
    
    for i in range(6):
        logger_auto1.log_iteration(i, {'loss': 0.5 / (i + 1)})
        logger_auto2.log_iteration(i, {'loss': 0.3 / (i + 1)})
    
    logger_auto1.finish()
    logger_auto2.finish()
    
    # Test 3: TensorBoard integration
    print(f"\n{Colors.BOLD}--- Test 3: TensorBoard integration ---{Colors.ENDC}")
    import tempfile
    tb_dir = tempfile.mkdtemp(prefix='logger_test_')
    print(f"TensorBoard directory: {tb_dir}\n")
    
    logger_tb1 = Logger(
        run_id='tb_run1', 
        name='TB-Exp1', 
        verbose=True, 
        log_interval=2,
        color_index=0,
        tensorboard_dir=tb_dir
    )
    logger_tb2 = Logger(
        run_id='tb_run2', 
        name='TB-Exp2', 
        verbose=True, 
        log_interval=2,
        color_index=1,
        tensorboard_dir=tb_dir
    )
    
    logger_tb1.start()
    logger_tb2.start()
    
    for i in range(8):
        logger_tb1.log_iteration(i, {'loss': 0.5 / (i + 1), 'metric1': i * 0.1})
        logger_tb2.log_iteration(i, {'loss': 0.3 / (i + 1), 'metric1': i * 0.15})
    
    logger_tb1.finish({'loss': 0.063})
    logger_tb2.finish({'loss': 0.038})
    
    print(f"\nTensorBoard logs saved to: {tb_dir}")
    print(f"Run: tensorboard --logdir {tb_dir}")
    
    # Cleanup
    import shutil
    shutil.rmtree(tb_dir, ignore_errors=True)
    
    print(f"\n{Colors.BOLD}{Colors.OKGREEN}[logger] self-test done{Colors.ENDC}")

