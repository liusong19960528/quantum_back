from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time
from pathlib import Path

class PluginHotReloader:
    def __init__(self, plugin_dir: str, plugin_manager=None):
        self.observer = Observer()
        self.plugin_manager = plugin_manager
        self.event_handler = self.ReloadHandler(plugin_manager)
        self.plugin_dir = plugin_dir

    class ReloadHandler(FileSystemEventHandler):
        def __init__(self, plugin_manager=None):
            self.last_trigger = {}
            self.plugin_manager = plugin_manager
        
        def on_modified(self, event):
            if event.is_directory:
                return
                
            file_path = Path(event.src_path)
            if file_path.suffix not in ['.py', '.pyd']:
                return
                
            # 防抖处理，针对每个文件单独计时
            current_time = time.time()
            if file_path in self.last_trigger and current_time - self.last_trigger[file_path] < 1:
                return
                
            self.last_trigger[file_path] = current_time
            
            plugin_name = file_path.stem.split('.')[0]
            print(f"检测到插件文件修改: {event.src_path}")
            
            if self.plugin_manager:
                self.plugin_manager.reload_plugin(plugin_name)
            else:
                print("警告: 未设置插件管理器，无法执行热重载")
        
        def on_created(self, event):
            """处理新文件创建"""
            if event.is_directory:
                return
                
            file_path = Path(event.src_path)
            if file_path.suffix not in ['.py', '.pyd']:
                return
                
            plugin_name = file_path.stem.split('.')[0]
            print(f"检测到新插件文件: {event.src_path}")
            
            if self.plugin_manager:
                self.plugin_manager.add_plugin(file_path)
            
        def on_deleted(self, event):
            """处理文件删除"""
            if event.is_directory:
                return
                
            file_path = Path(event.src_path)
            if file_path.suffix not in ['.py', '.pyd']:
                return
                
            plugin_name = file_path.stem.split('.')[0]
            print(f"检测到插件文件删除: {event.src_path}")
            
            if self.plugin_manager:
                self.plugin_manager.remove_plugin(plugin_name)

    def start(self):
        print(f"启动插件热重载监控: {self.plugin_dir}")
        self.observer.schedule(self.event_handler, self.plugin_dir, recursive=False)
        self.observer.start()
        
    def stop(self):
        """停止文件监控"""
        print("停止插件热重载监控")
        self.observer.stop()
        self.observer.join()