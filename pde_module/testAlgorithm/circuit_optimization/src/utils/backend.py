# utils/backend.py
import os


def _auto_detect_backend():
    """Auto-detect available backend in priority order: torch > jax > numpy."""
    try:
        import torch
        return "torch"
    except ImportError:
        pass
    
    try:
        import jax
        return "jax"
    except ImportError:
        pass
    
    return "numpy"


class DeviceManager:
    """Backend and device manager for quantum gate operations.
    
    Supports JAX, PyTorch, and NumPy backends with automatic detection.
    
    Args:
        backend: Backend name ("jax", "torch", "numpy", or "auto" for auto-detection)
        use_gpu: Whether to use GPU if available
    """
    
    def __init__(self, backend="auto", use_gpu=True):
        # Auto-detect if backend is "auto" or None
        if backend == "auto" or backend is None:
            backend = _auto_detect_backend()
        
        self.backend = backend
        self.use_gpu = use_gpu
        self._import_backend()

    def _import_backend(self):
        if self.backend == "torch":
            import torch
            self.lib = torch
            self.device = "cuda" if (self.use_gpu and torch.cuda.is_available()) else "cpu"
        elif self.backend == "jax":
            import jax
            import jax.numpy as jnp
            self.lib = jnp
            self.device = "gpu" if (self.use_gpu and jax.default_backend() == "gpu") else "cpu"
        elif self.backend == "numpy":
            import numpy as np
            self.lib = np
            self.device = "cpu"
        else:
            raise ValueError(f"Unknown backend '{self.backend}'. Supported: 'jax', 'torch', 'numpy', 'auto'")

    def info(self):
        print(f"[Backend] {self.backend}, [Device] {self.device}")


# Global singleton instance
# Priority: environment variable > auto-detection
_backend_env = os.getenv("BACKEND", "auto")
_use_gpu_env = os.getenv("USE_GPU", "1") == "1"

global_device = DeviceManager(backend=_backend_env, use_gpu=_use_gpu_env)

if __name__ == "__main__":
    print("[DeviceManager] self-test start")
    
    # Test auto-detection
    print("\n--- Auto-detection ---")
    try:
        dm_auto = DeviceManager(backend="auto", use_gpu=True)
        dm_auto.info()
    except Exception as e:
        print(f"[Backend] auto-detection failed: {e}")
    
    # Test each backend explicitly
    print("\n--- Explicit backends ---")
    for name in ["jax", "torch", "numpy"]:
        try:
            dm = DeviceManager(backend=name, use_gpu=True)
            dm.info()
        except Exception as e:
            print(f"[Backend] {name} initialization failed: {e}")
    
    print("\n[DeviceManager] self-test done")