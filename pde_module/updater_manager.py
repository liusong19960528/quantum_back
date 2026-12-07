import os
import sys
import subprocess
import platform
import time
from typing import Optional
from PySide6.QtCore import QObject, Signal, QThread, QTimer
from PySide6.QtWidgets import QApplication
import psutil
from Dataprocess import g_instance


DEFAULT_CONFIG = {
    "check_delay_ms": 3000,
    "manifest_url": "https://randbatch.com/source/download/qt-repo/com.sciai.qlab/manifest.json",   
    "updater_manifest_url": "https://randbatch.com/source/download/qt-repo/com.sciai.qlab/updater-manifest.json",
}


DEV_CONFIG = {
    "manifest_url": "https://randbatch.com/source/download/qt-repo/com.sciai.qlab/dev/manifest.json",   
    "updater_manifest_url": "https://randbatch.com/source/download/qt-repo/com.sciai.qlab/dev/updater-manifest.json",
    "dev_updater_paths": {
        "Windows": "windowsPackage/updater_package/dev/updater/UnitarylabUpdater.exe",
        "Linux": "windowsPackage/updater_package/dev/updater/UnitarylabUpdater",
        "Darwin": "windowsPackage/updater_package/dev/updater/UnitarylabUpdater.app/Contents/MacOS/UnitarylabUpdater"   
    },
    "exe_path": "windowsPackage/updater_package/dev/app/pdeClient.exe", 
    "install_dir": "windowsPackage/updater_package/dev"
}


def get_updater_path() -> Optional[str]:
    """
    Get the cross-platform path to the updater executable.
    
    Returns:
        str: The full path to the updater executable, or None if not found.
    """
    current_platform = platform.system()

    is_dev_env = _is_development_environment()
    
    if is_dev_env:     
        script_dir = os.path.dirname(os.path.abspath(__file__))
        dev_path = DEV_CONFIG["dev_updater_paths"][current_platform]
        full_dev_path = os.path.join(script_dir, dev_path)
        full_dev_path = os.path.normpath(full_dev_path)
        
        if os.path.exists(full_dev_path):           
            return full_dev_path
        else:         
            return None

    # Production environment: build the updater path
    executable_dir = os.path.dirname(sys.executable)
    # The updater is located in the parent directory of the executable directory
    parent_dir = os.path.dirname(executable_dir)
 
    base_executable = "updater/UnitarylabUpdater.exe"
    

    if current_platform == "Linux":
        base_executable = "updater/UnitarylabUpdater"
    elif current_platform == "Darwin":
        base_executable = "updater/UnitarylabUpdater.app/Contents/MacOS/UnitarylabUpdater"
    
    updater_path = os.path.join(parent_dir, base_executable)
    updater_path = os.path.normpath(updater_path)
    
    if os.path.exists(updater_path):
        print(f"[Updater] Found updater: {updater_path}")
        return updater_path
    else:
        print(f"[Updater] Updater not found: {updater_path}")
        return None


def _is_development_environment() -> bool:
    """
    Check if it is a development environment.
    
    Returns:
        bool: True if it is a development environment, False otherwise.
    """
    # Main judgment: if it is not a compiled environment, it is considered a development environment
    if not getattr(sys, 'frozen', False):
        return True
    
def is_updater_running() -> bool:
    """
    Check if the updater process is already running by searching for our specific process identifier in environment variables.
    
    Returns:
        bool: True if our updater is running, False otherwise.
    """
    try:
        # Check all running processes for our specific updater process identifier in environment variables
        for proc in psutil.process_iter(['name', 'environ']):
            try:
                environ = proc.info.get('environ', {})
                if not environ:
                    continue
                    
                # Check if this is our updater process by looking for our environment variable
                if 'QUANTUM_LAB_UPDATER_ID' in environ:
                    updater_id = environ['QUANTUM_LAB_UPDATER_ID']
                    if updater_id.startswith('quantum-lab-updater-'):                      
                        return True
                    
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
                
    except Exception as e:
        print(f"[Updater] Error checking for running updater: {e}")
        
    return False

class UpdaterConfig:
    """Updater configuration class - simplified version"""
    
    def __init__(self):
        # Use hardcoded default configuration
        self.check_delay_ms = DEFAULT_CONFIG["check_delay_ms"]
        

class UpdaterThread(QThread):
    """Updater thread"""

    def __init__(self, config: 'UpdaterConfig'):
        super().__init__()
        self.config = config

    def run(self):
        """Execute the updater and exit the main program"""      

        try:
            updater_path = get_updater_path()
            
            # If updater path is None, skip the update check
            if updater_path is None:
                print("[Updater] Updater not found, skipping update check")
                return
                
            is_dev_env = _is_development_environment()

            if is_dev_env:
                manifest_url = DEV_CONFIG["manifest_url"]
                updater_manifest_url = DEV_CONFIG["updater_manifest_url"]
                script_dir = os.path.dirname(os.path.abspath(__file__))
                current_exe = os.path.join(script_dir, DEV_CONFIG["exe_path"])
                install_dir = os.path.join(script_dir, DEV_CONFIG["install_dir"])
            else:
                manifest_url = DEFAULT_CONFIG["manifest_url"]
                updater_manifest_url = DEFAULT_CONFIG["updater_manifest_url"]
                current_exe = sys.executable
                executable_dir = os.path.dirname(sys.executable)
                install_dir = os.path.dirname(executable_dir)

            process_id = f"quantum-lab-updater-{int(time.time())}-{os.getpid()}"
            
            cmd = [
                os.path.normpath(updater_path),
                "--manifest", manifest_url,
                "--updater-manifest", updater_manifest_url,
                "--current", g_instance.get_version_info().split()[0], 
                "--pid", str(os.getpid()),
                "--install-dir", install_dir,
                "--exe", current_exe
            ]

            print(f"[Updater] Executing command: {' '.join(cmd)}")
            print(f"[Updater] Process ID: {process_id}")
            
            env = os.environ.copy()
            env['QUANTUM_LAB_UPDATER_ID'] = process_id
            
            # 1. Set creation flags to start the updater process in "detached" mode.
            #    On Windows, DETACHED_PROCESS ensures that the child process runs independently of the parent process.
            creationflags = 0
            if sys.platform == "win32":
                creationflags = subprocess.DETACHED_PROCESS

            # 2. Start the updater process, but do not wait for it to complete.
            subprocess.Popen(
                cmd,
                cwd=os.path.dirname(updater_path),
                creationflags=creationflags,
                close_fds=True,  # On non-Windows systems, this helps prevent file descriptor inheritance
                env=env  # Pass the environment variable containing the process identifier
            )

            print("[Updater] Updater has been started.")

        except FileNotFoundError:
            print("[Updater] Error: Updater program not found, please make sure the updater is installed correctly")
        except Exception as e:
            print(f"[Updater] Execution exception: {e}")

class UpdaterManager(QObject):
    """Updater manager"""
    
    update_available = Signal(str)  # Update available
    update_completed = Signal()     # Update completed
    update_failed = Signal(str)     # Update failed
    no_update_needed = Signal()     # No update needed
    
    def __init__(self, parent=None):
        super().__init__()
        self.config = UpdaterConfig()
        self.update_thread = None
        self._setup_delayed_check()        
    def _setup_delayed_check(self):
        """Set up a delayed update check (to avoid blocking startup)"""
        self.check_timer = QTimer()
        self.check_timer.setSingleShot(True)
        self.check_timer.timeout.connect(self._perform_update_check)
        
    def check_for_updates(self, delay_ms: Optional[int] = None):
        """
        Check for updates.
        
        Args:
            delay_ms: Delay time in milliseconds, if None, the value in the configuration file will be used.
        """
        # Check if updater is already running
        if is_updater_running():
            print("[Updater] Updater is already running, skipping update check")
            return
            
        if self.update_thread and self.update_thread.isRunning():
            return 
            
        # Use the incoming parameter or the default value in the configuration file
        actual_delay = delay_ms if delay_ms is not None else self.config.check_delay_ms
        
        self.check_timer.start(actual_delay)
        
    def _perform_update_check(self):
        """Perform the update check"""      
        try:
            self.update_thread = UpdaterThread(self.config)
            self.update_thread.start()         
        except Exception as e:
            print(f"[Updater] Failed to start update check: {e}")
            self.update_failed.emit(str(e))
        
    def get_config(self) -> UpdaterConfig:
        """Get the configuration"""
        return self.config
        

# Global updater manager instance
_updater_manager = None


def get_updater_manager() -> UpdaterManager:
    """Get the global updater manager instance"""
    global _updater_manager
    if _updater_manager is None:
        _updater_manager = UpdaterManager()
    return _updater_manager


def init_updater_on_startup(delay_ms: Optional[int] = None):
    """
    Initialize the updater check on application startup.
    
    Args:
        delay_ms: Delay time in milliseconds, if None, the value in the configuration file will be used.
    """
    manager = get_updater_manager()
    manager.check_for_updates(delay_ms)
    return manager


