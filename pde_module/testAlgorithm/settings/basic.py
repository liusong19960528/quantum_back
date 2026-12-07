from testAlgorithm.settings.info import *

# 延迟初始化设备管理器，避免在导入时就检测 CUDA（耗时）
# 这样可以将 torch 和 CUDA 的初始化推迟到真正需要时
_device_manager = None
_datetype_manager = None
_device = None
_datetype = None

def _ensure_managers_initialized():
    """确保设备管理器已初始化"""
    global _device_manager, _datetype_manager, _device, _datetype
    if _device_manager is None:
        from testAlgorithm.src.config_manager import DeviceManager, DatetypeManager
        _device_manager = DeviceManager()
        _datetype_manager = DatetypeManager()
        _device = _device_manager.get_device()
        _datetype = _datetype_manager.get_datetype()

# 导出变量，但使用延迟初始化
# 注意：这些变量在首次使用前必须先调用 _ensure_managers_initialized()
device = None
datetype = None

# 日志记录的回调函数
logCallback = None
def set_log_callback(log_callback):
    global logCallback
    logCallback = log_callback

def info_device():
    global device, datetype
    # 在这里初始化设备管理器（延迟初始化）
    _ensure_managers_initialized()
    device = _device
    datetype = _datetype
    
    if device == 'cuda':
        logCallback(0, INFO_DEVICE_GPU)
    elif device == 'cpu':
        logCallback(0, INFO_DEVICE_CPU)

# 中止计算的回调函数
stopCallback = lambda: False
def set_stop_callback(callback):
    global stopCallback
    stopCallback = callback

def check_stop_callback(files=None):
    if stopCallback():
        if files is None:
            raise RuntimeError(ERROR_STOPPED)
        
        if isinstance(files, list):
            for file in files:
                if hasattr(file, 'close'):
                    file.close()
        else:
            if hasattr(files, 'close'):
                files.close()
        raise RuntimeError(ERROR_STOPPED)

def info_run_time(start_time, end_time):
    logCallback(0, TIME_CIRCUIT_EXECUATION)
    run_time = end_time - start_time
    # print in hour-min-second format
    hours, rem = divmod(run_time, 3600)
    minutes, seconds = divmod(rem, 60)
    logCallback(0, f"{int(hours)}h {int(minutes)}m {seconds:.2f}s")
