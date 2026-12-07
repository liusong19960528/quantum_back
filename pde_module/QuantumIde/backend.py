import sys
import io
import traceback
import subprocess
import json
import threading
import os
import shutil
import bdb
import platform
from pathlib import Path
from typing import List
from PySide6.QtCore import QObject, Slot, Signal, QTimer, QCoreApplication, QThread, QMutex
from PySide6.QtWidgets import QFileDialog, QApplication


class PythonInterpreterWorker(QThread):
    finished = Signal(dict)
    error = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.mutex = QMutex()
    
    def run(self):       
        try:
            self.mutex.lock()
            environments = self.get_conda_environments()
            self.mutex.unlock()
            self.finished.emit(environments)
        except Exception as e:
            self.mutex.unlock()
            self.error.emit(str(e))
    
    def get_python_version(self, python_path):      
        try:
            result = subprocess.run(
                [python_path, '--version'],
                capture_output=True, text=True, check=True, encoding='utf-8',
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            )
            output = result.stdout.strip()
            version = output.split(' ')[1]
            return version
        except (subprocess.CalledProcessError, IndexError, FileNotFoundError) as e:       
            return '未知版本'

    def get_conda_environments(self):      
        conda_envs = {}
        
        # 查找conda可执行文件
        conda_executable = self._find_conda_executable()
        if not conda_executable:
            print("未找到 conda 可执行文件")
            return conda_envs
            
        try:
            # 在macOS上，需要通过shell执行conda命令以加载环境变量
            if platform.system() == "Darwin":
                # 使用bash -l -c来加载用户的shell配置
                result = subprocess.run(
                    ['bash', '-l', '-c', f'"{conda_executable}" env list --json'],
                    capture_output=True, text=True, encoding='utf-8',
                    timeout=10
                )
            else:
                result = subprocess.run(
                    [conda_executable, 'env', 'list', '--json'],
                    capture_output=True, text=True, check=True, encoding='utf-8',
                    creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0,
                    timeout=10
                )
            
            if result.returncode != 0:
                print(f"conda命令执行失败: {result.stderr}")
                return conda_envs
                
            data = json.loads(result.stdout)
            env_paths = data.get('envs', [])
            python_executable_name = "python.exe" if platform.system() == "Windows" else "bin/python"
            
            for env_path_str in env_paths:
                env_path = Path(env_path_str)
                env_name = env_path.name
                
                if "envs" not in str(env_path.parent):
                    env_name = "base"

                python_path = env_path / python_executable_name
                if python_path.exists():
                    version = self.get_python_version(str(python_path))
                    conda_envs[env_name] = {'path': str(python_path), 'version': version}
                    
        except subprocess.TimeoutExpired:
            print("conda命令执行超时")
        except Exception as e:
            print(f"检测 Conda 环境时出错: {e}")
            import traceback
            traceback.print_exc()
            
        return conda_envs
    
    def _find_conda_executable(self):
        """查找conda可执行文件的路径，支持打包环境"""
        # 首先尝试在PATH中查找
        conda_path = shutil.which("conda")
        if conda_path:
            return conda_path
        
        # 在macOS和Linux上，尝试常见的conda安装位置
        if platform.system() in ["Darwin", "Linux"]:
            home_dir = os.path.expanduser("~")
            possible_locations = [
                # Anaconda安装位置
                os.path.join(home_dir, "anaconda3", "bin", "conda"),
                os.path.join(home_dir, "anaconda", "bin", "conda"),
                # Miniconda安装位置
                os.path.join(home_dir, "miniconda3", "bin", "conda"),
                os.path.join(home_dir, "miniconda", "bin", "conda"),
                # Homebrew安装的conda
                "/usr/local/anaconda3/bin/conda",
                "/usr/local/miniconda3/bin/conda",
                "/opt/anaconda3/bin/conda",
                "/opt/miniconda3/bin/conda",
                # Apple Silicon Mac的Homebrew路径
                "/opt/homebrew/anaconda3/bin/conda",
                "/opt/homebrew/miniconda3/bin/conda",
            ]
            
            for location in possible_locations:
                if os.path.exists(location) and os.access(location, os.X_OK):
                    print(f"找到 conda: {location}")
                    return location
            
            # 尝试从shell配置文件中查找conda初始化脚本
            conda_from_shell = self._find_conda_from_shell_config()
            if conda_from_shell:
                return conda_from_shell
        
        # Windows系统的常见位置
        elif platform.system() == "Windows":
            user_profile = os.environ.get('USERPROFILE', '')
            possible_locations = [
                os.path.join(user_profile, "anaconda3", "Scripts", "conda.exe"),
                os.path.join(user_profile, "miniconda3", "Scripts", "conda.exe"),
                os.path.join(user_profile, "AppData", "Local", "anaconda3", "Scripts", "conda.exe"),
                os.path.join(user_profile, "AppData", "Local", "miniconda3", "Scripts", "conda.exe"),
                "C:\\ProgramData\\anaconda3\\Scripts\\conda.exe",
                "C:\\ProgramData\\miniconda3\\Scripts\\conda.exe",
            ]
            
            for location in possible_locations:
                if os.path.exists(location):
                    print(f"找到 conda: {location}")
                    return location
        
        return None
    
    def _find_conda_from_shell_config(self):
        """从shell配置文件中查找conda路径"""
        home_dir = os.path.expanduser("~")
        config_files = ['.bash_profile', '.bashrc', '.zshrc', '.profile']
        
        for config_file in config_files:
            config_path = os.path.join(home_dir, config_file)
            if os.path.exists(config_path):
                try:
                    with open(config_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        # 查找conda初始化代码
                        import re
                        # 匹配类似 __conda_setup="$('/path/to/conda' 'shell.bash' 'hook')"
                        match = re.search(r'["\']([^"\']*conda)["\'].*shell', content)
                        if match:
                            conda_path = match.group(1)
                            if os.path.exists(conda_path) and os.access(conda_path, os.X_OK):
                                print(f"从 {config_file} 找到 conda: {conda_path}")
                                return conda_path
                except Exception as e:
                    print(f"读取 {config_file} 失败: {e}")
                    continue
        
        return None


class Backend(QObject):
    outputReady = Signal(str)
    errorReady = Signal(str)
    completionReady = Signal(list)
    debugStopped = Signal(str, int, str)
    debugFinished = Signal()
    debugStarted = Signal()
    pythonInterpreter = Signal(dict)
    pythonPathEmpty = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.lsp_process = None
        self.lsp_request_id = 0
        self.document_uri = "file:///temp_document.py"
        self.document_version = 0
        self.last_completion_request = 0
        self._debugger = None
        self._debug_thread = None
        self._debug_process = None
        self._debug_running = False
        self._debug_filename = "temp_document.py"
        
        # 项目相关属性
        self.project_root = os.getcwd()
        self.tracked_files = {}  # {file_uri: version}
        self._symbol_cache = {}  # 缓存项目符号
        self._last_symbol_scan = 0  # 上次扫描时间
        
        # 代码补全缓存机制以提高性能
        self._class_members_cache = {}  # 类成员缓存
        self._module_file_cache = {}   # 模块文件路径缓存
        self._last_cache_clear = 0     # 最后一次清理缓存的时间
        
        self._python_worker = None
        self.python_path = ""


        self.start_lsp_server()
        QCoreApplication.instance().aboutToQuit.connect(self.stop_lsp_server)
        QCoreApplication.instance().aboutToQuit.connect(self._cleanup_threads)


    def _debug_worker(self, code: str, breakpoints: List[int], file_path: str = ""):
        """调试工作线程，使用用户选择的Python解释器进行调试"""
        self._debug_running = True
        self._debug_process = None
        
        try:
            # 检查Python解释器路径
            if not self.python_path or not self.python_path.strip():
                self.errorReady.emit("请先设置Python解释器路径")
                return
            
            python_executable = self.python_path.strip()
            if not os.path.exists(python_executable):
                self.errorReady.emit(f"Python解释器路径不存在: {python_executable}")
                return
            
            # 验证Python解释器是否有效
            try:
                # 在Windows上，确保我们执行的是Python解释器而不是文本编辑器
                test_command = [python_executable, "--version"]
                test_result = subprocess.run(
                    test_command,
                    capture_output=True,
                    text=True,
                    timeout=10,  # 增加超时时间
                    encoding='utf-8',
                    errors='replace',
                    creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
                )
                if test_result.returncode != 0:
                    error_msg = f"Python解释器验证失败: {test_result.stderr}"
                    if "is not recognized" in test_result.stderr or "cannot find" in test_result.stderr:
                        error_msg += "\n提示: 请确保选择的是Python可执行文件 (python.exe)，而不是Python脚本文件"
                    self.errorReady.emit(error_msg)
                    return
                
                python_version = test_result.stdout.strip()
                self.outputReady.emit(f"[调试] 使用Python解释器: {python_version}")
                
                # 额外验证：检查是否能导入必要的模块
                test_imports = subprocess.run(
                    [python_executable, "-c", "import sys, json, threading, bdb; print('modules_ok')"],
                    capture_output=True,
                    text=True,
                    timeout=10,
                    encoding='utf-8',
                    errors='replace',
                    creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
                )
                
                if test_imports.returncode != 0 or "modules_ok" not in test_imports.stdout:
                    self.errorReady.emit(f"Python环境验证失败，缺少必要模块: {test_imports.stderr}")
                    return
                    
            except subprocess.TimeoutExpired:
                self.errorReady.emit("Python解释器响应超时，请检查解释器路径是否正确")
                return
            except Exception as e:
                self.errorReady.emit(f"无法验证Python解释器: {str(e)}")
                return
            
            # 确定要调试的文件路径
            if file_path and file_path.strip():
                target_file_path = file_path
                self._debug_filename = os.path.basename(target_file_path)
            else:
                filename = self._debug_filename or "temp_document.py"
                target_file_path = filename if os.path.isabs(filename) else os.path.join(os.getcwd(), filename)
            
            # 内嵌调试服务器代码 - 避免外部文件被IDE检测
            debug_server_code = '''
import sys,json,traceback,bdb,os,threading,io
from typing import Dict,Any,List

class DebugServer(bdb.Bdb):
    def __init__(self):
        super().__init__()
        self.resume_event=threading.Event()
        self.pending_command=None
        self.current_frame=None
        self.last_command=None
        self.output_buffer=io.StringIO()
        self.project_root=""
        self.debug_filename=""
        self.debug_stdout=None
        
    def send_message(self,msg_type:str,data:Dict[str,Any]):
        message={"type":msg_type,"data":data}
        try:
            json_str=json.dumps(message,ensure_ascii=False)
            output_line=f"DEBUG_MSG:{json_str}"
            stdout_to_use=self.debug_stdout if self.debug_stdout else sys.stdout
            stdout_to_use.write(output_line+"\\n")
            stdout_to_use.flush()
        except Exception as e:
            error_msg=json.dumps({"type":"error","data":{"message":str(e)}},ensure_ascii=False)
            stdout_to_use=self.debug_stdout if self.debug_stdout else sys.stdout
            stdout_to_use.write(f"DEBUG_MSG:{error_msg}\\n")
            stdout_to_use.flush()
    
    def clear_resume(self):
        self.resume_event.clear()
        self.pending_command=None
    
    def wait_for_command(self,frame):
        self.current_frame=frame
        self.resume_event.wait()
        cmd=self.pending_command
        self.last_command=cmd
        self.clear_resume()
        if cmd=="continue":self.set_continue()
        elif cmd=="step":self.set_step()
        elif cmd=="next":self.set_next(frame)
        elif cmd=="return":self.set_return(frame)
        elif cmd=="quit":self.set_quit()
    
    def _normalize_debug_filename(self,filename):
        if not filename:return filename
        try:
            normalized=filename.replace("\\\\","/")
            if self.project_root:
                project_abs=os.path.abspath(self.project_root).replace("\\\\","/")
                file_abs=os.path.abspath(filename).replace("\\\\","/")
                if file_abs.startswith(project_abs):
                    return os.path.relpath(filename,self.project_root).replace("\\\\","/")
            try:
                cwd=os.getcwd().replace("\\\\","/")
                file_abs=os.path.abspath(filename).replace("\\\\","/")
                if file_abs.startswith(cwd):
                    return os.path.relpath(filename,cwd).replace("\\\\","/")
            except:pass
            return normalized
        except:return filename
    
    def user_line(self,frame):
        code=frame.f_code
        filename=code.co_filename
        should_stop=False
        last_command=getattr(self,"last_command",None)
        if last_command=="step":
            if filename and filename.endswith(".py"):
                if not any(pattern in filename.lower() for pattern in ["<frozen","<built-in","site-packages/pip","site-packages/setuptools"]):
                    should_stop=True
        else:
            if self.debug_filename and self.debug_filename in filename:should_stop=True
            elif filename and self.project_root in filename:should_stop=True
            elif filename and os.getcwd() in filename:should_stop=True
            elif filename and filename.endswith(".py") and os.path.exists(filename):should_stop=True
            elif filename and filename.endswith(".py"):
                try:
                    abs_filename=os.path.abspath(filename)
                    project_abs=os.path.abspath(self.project_root)
                    cwd_abs=os.path.abspath(os.getcwd())
                    if abs_filename.startswith(project_abs) or abs_filename.startswith(cwd_abs) or os.path.exists(abs_filename):
                        should_stop=True
                except:pass
        if not should_stop:return
        normalized_filename=self._normalize_debug_filename(filename)
        try:
            variables=[]
            for k,v in frame.f_locals.items():
                try:
                    text=repr(v)
                    if len(text)>500:text=text[:500]+" …"
                    vtype=type(v).__name__
                except:
                    text="<unrepr>"
                    vtype="unknown"
                variables.append({"name":k,"type":vtype,"value":text})
            self.send_message("debug_stopped",{"filename":normalized_filename,"line":frame.f_lineno,"variables":variables})
        except:
            self.send_message("debug_stopped",{"filename":normalized_filename,"line":frame.f_lineno,"variables":[]})
        self.wait_for_command(frame)

    def user_return(self,frame,value):pass
    
    def user_exception(self,frame,exc_info):
        etype,evalue,etb=exc_info
        msg="".join(traceback.format_exception(etype,evalue,etb))
        self.send_message("error",{"message":msg})
        try:
            variables=[]
            for k,v in frame.f_locals.items():
                try:
                    vtype=type(v).__name__
                    text=repr(v)
                    if len(text)>500:text=text[:500]+" …"
                except:
                    vtype="unknown"
                    text="<unrepr>"
                variables.append({"name":k,"type":vtype,"value":text})
            self.send_message("debug_stopped",{"filename":frame.f_code.co_filename,"line":frame.f_lineno,"variables":variables})
        except:pass
        self.wait_for_command(frame)

def main():
    try:
        print("DEBUG_MSG:"+json.dumps({"type":"debug","data":{"message":"调试服务器启动中..."}},ensure_ascii=False),flush=True)
    except:pass
    try:
        if hasattr(sys.stdout,"reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
            sys.stdin.reconfigure(encoding="utf-8")
    except:pass
    debug_server=DebugServer()
    try:
        try:
            print("DEBUG_MSG:"+json.dumps({"type":"debug","data":{"message":"等待初始化数据..."}},ensure_ascii=False),flush=True)
        except:pass
        init_line=sys.stdin.readline().strip()
        if not init_line:return
        try:
            print("DEBUG_MSG:"+json.dumps({"type":"debug","data":{"message":f"收到初始化数据: {init_line[:100]}..."}},ensure_ascii=False),flush=True)
        except:pass
        init_data=json.loads(init_line)
        code=init_data["code"]
        breakpoints=init_data["breakpoints"]
        file_path=init_data.get("file_path","")
        project_root=init_data.get("project_root","")
        debug_server.project_root=project_root
        debug_server.debug_filename=os.path.basename(file_path) if file_path else "temp_document.py"
        if project_root and os.path.exists(project_root):os.chdir(project_root)
        if project_root not in sys.path:sys.path.insert(0,project_root)
        if file_path and file_path.strip():target_file_path=file_path
        else:
            filename=debug_server.debug_filename or "temp_document.py"
            target_file_path=filename if os.path.isabs(filename) else os.path.join(os.getcwd(),filename)
        debug_server.clear_all_breaks()
        for ln in sorted(set(int(l) for l in breakpoints if int(l)>0)):
            try:
                debug_server.set_break(target_file_path,ln)
                debug_server.set_break(debug_server.debug_filename,ln)
                if os.path.isabs(target_file_path):
                    rel_path=os.path.relpath(target_file_path,os.getcwd())
                    debug_server.set_break(rel_path,ln)
            except:pass
        def command_listener():
            while True:
                try:
                    line=sys.stdin.readline()
                    if not line:break
                    line=line.strip()
                    if not line:continue
                    try:
                        command_data=json.loads(line)
                        command=command_data.get("command")
                        if command in ["continue","step","next","return","quit","stop"]:
                            if command=="stop":command="quit"
                            #debug_server.send_message("debug",{"message":f"收到调试命令: {command}"})
                            debug_server.pending_command=command
                            debug_server.resume_event.set()
                            if command=="quit":break
                    except json.JSONDecodeError as e:
                        debug_server.send_message("error",{"message":f"JSON解析错误: {str(e)}, 输入: {line}"})
                        continue
                except UnicodeDecodeError as e:
                    debug_server.send_message("error",{"message":f"命令编码错误: {str(e)}"})
                    continue
                except Exception as e:
                    debug_server.send_message("error",{"message":f"命令处理错误: {str(e)}"})
                    break
        command_thread=threading.Thread(target=command_listener,daemon=True)
        command_thread.start()
        old_stdout,old_stderr=sys.stdout,sys.stderr
        redirected_output=io.StringIO()
        debug_server.debug_stdout=old_stdout
        sys.stdout=redirected_output
        sys.stderr=redirected_output
        try:
            compiled=compile(code,target_file_path,"exec")
            global_ns={"__file__":target_file_path,"__name__":"__main__","__package__":None}
            local_ns=global_ns
            def _target():exec(compiled,global_ns,local_ns)
            debug_server.send_message("debug_started",{})
            debug_server.set_step()
            debug_server.runcall(_target)
        except bdb.BdbQuit:pass
        except Exception as e:debug_server.send_message("error",{"message":traceback.format_exc()})
        finally:
            sys.stdout=old_stdout
            sys.stderr=old_stderr
            output=redirected_output.getvalue()
            if output:debug_server.send_message("output",{"message":output})
            debug_server.send_message("debug_finished",{})
        command_thread.join(timeout=1.0)
    except Exception as e:
        try:
            error_msg=json.dumps({"type":"error","data":{"message":f"调试服务器错误: {str(e)}"}},ensure_ascii=False)
            if hasattr(debug_server,"debug_stdout") and debug_server.debug_stdout:
                stdout_to_use=debug_server.debug_stdout
            else:stdout_to_use=sys.stdout
            stdout_to_use.write(f"DEBUG_MSG:{error_msg}\\n")
            stdout_to_use.flush()
        except Exception as inner_e:
            import sys as sys_module
            try:
                sys_module.stderr.write(f"Critical error: {str(e)}\\nInner error: {str(inner_e)}\\n")
                sys_module.stderr.flush()
            except:pass

if __name__=="__main__":main()
'''
            
            # 启动调试服务器进程
            env = os.environ.copy()
            env["PYTHONIOENCODING"] = "utf-8"
            env["PYTHONUTF8"] = "1"
            
            # 添加项目根目录到PYTHONPATH环境变量
            project_root = self.project_root
            exec_dir = os.path.dirname(target_file_path) if target_file_path else project_root
            
            python_path_list = []
            if "PYTHONPATH" in env:
                python_path_list = env["PYTHONPATH"].split(os.pathsep)
            
            # 添加项目根目录和执行目录
            if project_root not in python_path_list:
                python_path_list.insert(0, project_root)
            if exec_dir not in python_path_list:
                python_path_list.insert(0, exec_dir)
            
            env["PYTHONPATH"] = os.pathsep.join(python_path_list)
            
            # 构建启动命令 - 使用内嵌代码避免外部文件
            debug_command = [python_executable, "-c", debug_server_code]
            
            self.outputReady.emit(f"[调试] 启动内嵌调试服务器")
            
            # 启动调试服务器
            self._debug_process = subprocess.Popen(
                debug_command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=project_root,
                env=env,
                text=True,
                encoding='utf-8',
                errors='replace',
                bufsize=1,
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            )
            
            # 发送初始化数据
            init_data = {
                "code": code,
                "breakpoints": breakpoints,
                "file_path": target_file_path,
                "project_root": project_root
            }
            
            init_json = json.dumps(init_data, ensure_ascii=False) + "\n"
            self._debug_process.stdin.write(init_json)
            self._debug_process.stdin.flush()
            
            # 检查进程是否立即退出（可能由于编码或其他错误）
            import time
            time.sleep(0.2)  # 稍长等待时间，确保进程有时间启动
            if self._debug_process.poll() is not None:
                # 进程已经退出，读取错误信息
                exit_code = self._debug_process.returncode
                stderr_output = ""
                stdout_output = ""
                
                try:
                    if self._debug_process.stderr:
                        stderr_output = self._debug_process.stderr.read()
                except Exception as e:
                    stderr_output = f"无法读取错误输出: {str(e)}"
                
                try:
                    if self._debug_process.stdout:
                        stdout_output = self._debug_process.stdout.read()
                except Exception as e:
                    stdout_output = f"无法读取标准输出: {str(e)}"
                
                error_message = f"调试进程启动失败 (退出码: {exit_code})"
                error_message += f"\n命令: {python_executable} -c [内嵌调试服务器代码]"
                error_message += f"\n工作目录: {project_root}"
                if stderr_output:
                    error_message += f"\n标准错误: {stderr_output}"
                if stdout_output:
                    error_message += f"\n标准输出: {stdout_output}"
                
                # 特别检查常见的错误情况
                if exit_code == 1 and "No module named" in stderr_output:
                    error_message += "\n\n可能的解决方案："
                    error_message += "\n1. 检查Python解释器路径是否正确"
                    error_message += "\n2. 确认Python环境中已安装必要的模块"
                elif "Permission denied" in stderr_output or "Access is denied" in stderr_output:
                    error_message += "\n\n可能的解决方案："
                    error_message += "\n1. 检查Python解释器的执行权限"
                    error_message += "\n2. 以管理员身份运行程序"
                elif exit_code == 9009 or "is not recognized as an internal or external command" in stderr_output:
                    error_message += "\n\n问题诊断："
                    error_message += "\n- Python解释器路径可能指向了错误的文件"
                    error_message += "\n- 建议重新选择正确的Python可执行文件 (python.exe)"
                    error_message += "\n- 避免选择Python脚本文件 (.py)"
                elif "SyntaxError" in stderr_output:
                    error_message += "\n\n问题诊断："
                    error_message += "\n- 内嵌调试服务器代码可能存在语法错误"
                    error_message += "\n- 请确保Python解释器路径正确设置"
                    error_message += "\n- 检查Python版本兼容性"
                
                self.errorReady.emit(error_message)
                return
            else:
                self.outputReady.emit("[调试] 调试服务器启动成功")
            
            # 监听调试服务器的输出
            def read_debug_output():
                try:
                    while self._debug_process and self._debug_process.poll() is None:
                        try:
                            line = self._debug_process.stdout.readline()
                            if not line:
                                break
                            
                            line = line.strip()
                            if line.startswith("DEBUG_MSG:"):
                                try:
                                    msg_json = line[10:]  # 去掉 "DEBUG_MSG:" 前缀
                                    message = json.loads(msg_json)
                                    self._handle_debug_message(message)
                                except json.JSONDecodeError as e:
                                    self.errorReady.emit(f"JSON解析失败: {str(e)}")
                                except Exception as e:
                                    self.errorReady.emit(f"解析调试消息失败: {str(e)}")
                            else:
                                # 其他输出作为普通输出处理
                                if line:
                                    self.outputReady.emit(line)
                        except UnicodeDecodeError as e:
                            self.errorReady.emit(f"编码错误: {str(e)}")
                            continue
                        except Exception as e:
                            self.errorReady.emit(f"读取行失败: {str(e)}")
                            continue
                    
                    # 调试进程结束后，读取stderr中的错误信息
                    if self._debug_process and self._debug_process.stderr:
                        try:
                            stderr_output = self._debug_process.stderr.read()
                            if stderr_output and stderr_output.strip():
                                self.errorReady.emit(stderr_output.strip())
                        except UnicodeDecodeError as e:
                            self.errorReady.emit(f"读取错误输出时编码错误: {str(e)}")
                        except Exception as e:
                            self.errorReady.emit(f"读取错误输出失败: {str(e)}")
                    
                    # 发送调试结束信号（仅当调试仍在运行时）
                    if self._debug_running:
                        self.debugFinished.emit()
                    
                except Exception as e:
                    if self._debug_running:
                        self.errorReady.emit(f"读取调试输出失败: {str(e)}")
                        self.debugFinished.emit()
                finally:
                    # 确保调试状态被重置
                    self._debug_running = False
                    self._debugger = None
                    if self._debug_process:
                        self._debug_process = None
            
            # 启动输出读取线程
            output_thread = threading.Thread(target=read_debug_output, daemon=True)
            output_thread.start()
            
            # 不在这里等待调试进程，而是让输出读取线程来处理进程生命周期
                    
        except Exception as e:
            self.errorReady.emit(f"启动调试失败: {str(e)}")
            # 如果启动失败，清理状态
            self._debug_running = False
            self._debugger = None
            if self._debug_process:
                try:
                    self._debug_process.terminate()
                    self._debug_process.wait(timeout=2)
                except Exception:
                    pass
                self._debug_process = None
            self.debugFinished.emit()
    
    def _handle_debug_message(self, message):
        """处理调试服务器发送的消息"""
        msg_type = message.get("type")
        data = message.get("data", {})
        
        if msg_type == "debug_started":
            self.debugStarted.emit()
        elif msg_type == "debug_stopped":
            filename = data.get("filename", "")
            line = data.get("line", 0)
            variables = data.get("variables", [])
            variables_json = json.dumps(variables, ensure_ascii=False)
            self.debugStopped.emit(filename, line, variables_json)
        elif msg_type == "output":
            message_text = data.get("message", "")
            if message_text:
                self.outputReady.emit(message_text)
        elif msg_type == "error":
            message_text = data.get("message", "")
            if message_text:
                self.errorReady.emit(message_text)
        elif msg_type == "debug_finished":
            # 调试服务器主动结束，清理状态
            self._debug_running = False
            self._debugger = None
            if self._debug_process:
                self._debug_process = None
            self.debugFinished.emit()
        elif msg_type == "debug":
            # 调试信息，用于诊断
            message_text = data.get("message", "")
            if message_text:
                self.outputReady.emit(f"[调试] {message_text}")
    
    def _send_debug_command(self, command: str):
        """向调试服务器发送命令"""
        if self._debug_process and self._debug_process.stdin:
            try:
                command_data = {"command": command}
                command_json = json.dumps(command_data, ensure_ascii=False) + "\n"
                self._debug_process.stdin.write(command_json)
                self._debug_process.stdin.flush()              
            except Exception as e:
                self.errorReady.emit(f"error: {str(e)}")

    @Slot(str, list, str, bool, list)
    def startDebugWithDependencies(self, code: str, breakpoints: list, file_path: str = "", is_dirty: bool = False, all_files: list = []):
        """启动调试，支持多文件依赖
        Args:
            code: 主文件代码
            breakpoints: 断点列表
            file_path: 主文件路径
            is_dirty: 主文件是否有未保存修改
            all_files: 所有打开的文件信息列表 [{path: str, content: str, isDirty: bool}]
        """
        if self._debug_running:
            self.errorReady.emit('调试已在进行中')
            return
        if not self.python_path or not self.python_path.strip() or not os.path.exists(self.python_path):
            self.pythonPathEmpty.emit(True)
            self.errorReady.emit(self.tr("Please set a valid Python interpreter path first"))
            return
        try:
            # 首先保存所有有修改的文件
            if all_files:
                self.saveAllFiles(all_files)
            
            # 如果主文件有未保存的修改，也要保存
            if is_dirty and file_path and file_path.strip():
                target_dir = os.path.dirname(file_path)
                if target_dir and not os.path.exists(target_dir):
                    os.makedirs(target_dir, exist_ok=True)
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(code)
            
            # 启动调试
            self._debug_thread = threading.Thread(target=self._debug_worker, args=(code, breakpoints, file_path), daemon=True)
            self._debug_thread.start()
            self.debugStarted.emit()
            
        except Exception as e:
            self.errorReady.emit(f"启动调试失败: {str(e)}")

    @Slot()
    def debugContinue(self):
        """继续执行调试"""
        self._send_debug_command('continue')

    @Slot()
    def debugStepOver(self):
        """单步跳过"""
        self._send_debug_command('next')

    @Slot()
    def debugStepIn(self):
        """单步步入"""
        self._send_debug_command('step')

    @Slot()
    def debugStepOut(self):
        """单步跳出"""
        self._send_debug_command('return')

    @Slot()
    def debugStop(self):
        """停止调试"""
        self._send_debug_command('stop')

    def start_lsp_server(self):
        try:
            self.lsp_process = subprocess.Popen(
                ['pylsp'],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                bufsize=0,
                text=False,
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            )
            threading.Thread(target=self._read_lsp_output, daemon=True).start()
            threading.Thread(target=self._read_lsp_stderr, daemon=True).start()
            QTimer.singleShot(100, self._send_lsp_initialize)
        except FileNotFoundError:
            self.lsp_process = None
        except Exception:
            self.lsp_process = None

    def stop_lsp_server(self):
        if self.lsp_process:
            self.lsp_process.terminate()
            try:
                self.lsp_process.wait(timeout=2)
            except Exception:
                pass

    def _send_lsp_request(self, method, params):
        if not self.lsp_process:
            return
        self.lsp_request_id += 1
        request = {"jsonrpc": "2.0", "id": self.lsp_request_id, "method": method, "params": params}
        body = json.dumps(request).encode('utf-8')
        header = f"Content-Length: {len(body)}\r\n\r\n".encode('utf-8')
        self.lsp_process.stdin.write(header + body)
        self.lsp_process.stdin.flush()

    def _send_lsp_notification(self, method, params):
        if not self.lsp_process:
            return
        notification = {"jsonrpc": "2.0", "method": method, "params": params}
        body = json.dumps(notification).encode('utf-8')
        header = f"Content-Length: {len(body)}\r\n\r\n".encode('utf-8')
        self.lsp_process.stdin.write(header + body)
        self.lsp_process.stdin.flush()

    def _read_lsp_output(self):
        buffer = b""
        while self.lsp_process and self.lsp_process.stdout:
            try:
                chunk = self.lsp_process.stdout.read(1024)
                if not chunk:
                    break
                buffer += chunk
                while True:
                    header_end = buffer.find(b'\r\n\r\n')
                    if header_end == -1:
                        break
                    header_section = buffer[:header_end].decode('utf-8')
                    content_start = header_end + 4
                    length = None
                    for line in header_section.split('\r\n'):
                        if line.startswith('Content-Length:'):
                            length = int(line.split(':')[1].strip())
                            break
                    if length is None:
                        buffer = buffer[content_start:]
                        continue
                    if len(buffer) < content_start + length:
                        break
                    body_bytes = buffer[content_start:content_start + length]
                    buffer = buffer[content_start + length]
                    try:
                        body = body_bytes.decode('utf-8')
                        response = json.loads(body)
                        self._handle_lsp_response(response)
                    except Exception:
                        pass
            except Exception:
                break

    def _handle_lsp_response(self, response):
        try:
            if 'id' in response and 'result' in response:
                result = response.get('result')
                if result and 'items' in result:
                    suggestions = []
                    for item in result['items']:
                        label = item.get('label', '')
                        if label.strip():
                            suggestions.append(label)
                    if suggestions:
                        self.completionReady.emit(suggestions)
                        return
                self._provide_current_fallback_completion()
            elif 'error' in response:
                self._provide_current_fallback_completion()
        except Exception:
            self._provide_current_fallback_completion()

    def _provide_current_fallback_completion(self):
        if hasattr(self, '_current_completion_context'):
            text, line, column = self._current_completion_context
            self._provide_fallback_completion(text, line, column)
        else:
            self.completionReady.emit([])

    def _read_lsp_stderr(self):
        while self.lsp_process and self.lsp_process.stderr:
            try:
                line = self.lsp_process.stderr.readline().decode('utf-8')
                if not line:
                    break
            except IOError:
                break

    def _send_lsp_initialize(self):
        # 设置正确的项目根路径
        root_uri = f"file:///{self.project_root.replace(os.sep, '/')}"
        params = {
            "processId": None,
            "rootUri": root_uri,
            "workspaceFolders": [{"uri": root_uri, "name": os.path.basename(self.project_root)}],
            "capabilities": {
                "textDocument": {
                    "completion": {
                        "completionItem": {
                            "snippetSupport": True,
                            "documentationFormat": ["markdown", "plaintext"]
                        }
                    },
                    "definition": {"linkSupport": True},
                    "references": {},
                    "hover": {"contentFormat": ["markdown", "plaintext"]}
                },
                "workspace": {
                    "workspaceFolders": True,
                    "configuration": True
                }
            }
        }
        self._send_lsp_request("initialize", params)
        self._send_lsp_notification("initialized", {})
        
        # 初始化时打开临时文档
        self._send_lsp_notification("textDocument/didOpen", {
            "textDocument": {
                "uri": self.document_uri,
                "languageId": "python",
                "version": 0,
                "text": ""
            }
        })
        
        # 扫描并注册项目中的所有Python文件
        self._register_project_files()

    def _register_project_files(self):
        """扫描项目目录并向LSP注册所有Python文件"""
        if not self.lsp_process:
            return
        
        try:
            for root, dirs, files in os.walk(self.project_root):
                # 排除常见的非代码目录
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'node_modules', 'venv', 'env']]
                
                for file in files:
                    if file.endswith('.py'):
                        file_path = os.path.join(root, file)
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()
                            
                            file_uri = f"file:///{file_path.replace(os.sep, '/')}"
                            self.tracked_files[file_uri] = 1
                            
                            # 向LSP注册文件
                            self._send_lsp_notification("textDocument/didOpen", {
                                "textDocument": {
                                    "uri": file_uri,
                                    "languageId": "python",
                                    "version": 1,
                                    "text": content
                                }
                            })
                        except Exception as e:
                            # 忽略读取失败的文件
                            pass
        except Exception as e:
            # 忽略扫描失败
            pass

    @Slot(list)
    def saveAllFiles(self, files_data):
        """保存所有打开的文件
        files_data: 包含文件信息的列表，每个元素包含 {path: str, content: str, isDirty: bool}
        """
        try:
            saved_count = 0
            for file_info in files_data:
                file_path = file_info.get('path', '')
                content = file_info.get('content', '')
                is_dirty = file_info.get('isDirty', False)
                
                if is_dirty and file_path and file_path.strip():
                    # 确保目录存在
                    target_dir = os.path.dirname(file_path)
                    if target_dir and not os.path.exists(target_dir):
                        os.makedirs(target_dir, exist_ok=True)
                    # 保存文件
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(content)
                    saved_count += 1
            
            if saved_count > 0:
                self.outputReady.emit(f"已保存 {saved_count} 个文件")
        except Exception as e:
            self.errorReady.emit(f"保存文件失败: {str(e)}")

    @Slot(str, str, bool, list)
    def runCodeWithDependencies(self, code: str, file_path: str = "", is_dirty: bool = False, all_files: list = []):
        """运行代码，支持多文件依赖
        Args:
            code: 主文件代码
            file_path: 主文件路径
            is_dirty: 主文件是否有未保存修改
            all_files: 所有打开的文件信息列表 [{path: str, content: str, isDirty: bool}]
        """
        try:
            # 首先保存所有有修改的文件
            if all_files:
                self.saveAllFiles(all_files)
            
            # 如果主文件有未保存的修改，也要保存
            if is_dirty and file_path and file_path.strip():
                target_file_path = file_path
                target_dir = os.path.dirname(target_file_path)
                if target_dir and not os.path.exists(target_dir):
                    os.makedirs(target_dir, exist_ok=True)
                with open(target_file_path, "w", encoding="utf-8") as f:
                    f.write(code)
            elif file_path and file_path.strip():
                # 文件已保存且提供了路径，直接使用该文件
                target_file_path = file_path
            else:
                # 没有提供文件路径，使用临时文件
                base_dir = os.getcwd()
                filename = getattr(self, "_debug_filename", "temp_document.py")
                target_file_path = filename if os.path.isabs(filename) else os.path.join(base_dir, filename)
                with open(target_file_path, "w", encoding="utf-8") as f:
                    f.write(code)
            
            env = os.environ.copy()
            env["PYTHONIOENCODING"] = "utf-8"
            env["PYTHONUTF8"] = "1"
            
            # 检查Python解释器路径
            if not self.python_path or not self.python_path.strip() or not os.path.exists(self.python_path):
                self.pythonPathEmpty.emit(True)
                self.errorReady.emit(self.tr("Please set a valid Python interpreter path first"))
                return
            
            python_executable = self.python_path
            self.pythonPathEmpty.emit(False)
            
            # 添加项目根目录到PYTHONPATH环境变量，确保能找到所有模块
            project_root = self.project_root
            exec_dir = os.path.dirname(target_file_path)
            
            python_path_list = []
            if "PYTHONPATH" in env:
                python_path_list = env["PYTHONPATH"].split(os.pathsep)
            
            # 添加项目根目录和执行目录
            if project_root not in python_path_list:
                python_path_list.insert(0, project_root)
            if exec_dir not in python_path_list:
                python_path_list.insert(0, exec_dir)
            
            env["PYTHONPATH"] = os.pathsep.join(python_path_list)
            
            proc = subprocess.run(
                [python_executable, target_file_path],
                cwd=project_root,  # 在项目根目录执行
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            )
            
            self.outputReady.emit(proc.stdout or "")
            if proc.returncode != 0:
                self.errorReady.emit(proc.stderr or f"Process exited with code {proc.returncode}")
                
        except Exception:
            self.errorReady.emit(traceback.format_exc())

    @Slot(str, int, int)
    def requestCompletion(self, text, line, column):
        import time
        self._current_completion_context = (text, line, column)
        current_time = time.time()
        if current_time - getattr(self, 'last_completion_request', 0) < 0.1:
            return
        self.last_completion_request = current_time
        if not self.lsp_process:
            self._provide_fallback_completion(text, line, column)
            return
        
        # 确定当前文件的URI
        current_file_uri = self._get_current_file_uri()
        self.document_version += 1
        
        try:
            # 更新当前文档内容
            self._send_lsp_notification("textDocument/didChange", {
                "textDocument": {"uri": current_file_uri, "version": self.document_version},
                "contentChanges": [{"text": text}]
            })
            
            # 请求代码补全
            self._send_lsp_request("textDocument/completion", {
                "textDocument": {"uri": current_file_uri},
                "position": {"line": line, "character": column},
                "context": {"triggerKind": 1}
            })
            QTimer.singleShot(1000, self._check_completion_timeout)
        except Exception:
            self._provide_fallback_completion(text, line, column)
            
    def _get_current_file_uri(self):
        """获取当前活动文件的URI"""
        if hasattr(self, '_debug_filename') and self._debug_filename and self._debug_filename != "temp_document.py":
            # 如果有设置活动文件，使用该文件的URI
            if os.path.isabs(self._debug_filename):
                file_path = self._debug_filename
            else:
                file_path = os.path.join(self.project_root, self._debug_filename)
            return f"file:///{file_path.replace(os.sep, '/')}"
        else:
            # 否则使用临时文档
            return self.document_uri

    def _check_completion_timeout(self):
        pass

    def _provide_fallback_completion(self, text, line, column):
        lines = text.split('\n')
        if line >= len(lines):
            self.completionReady.emit([])
            return
        current_line = lines[line]
        
        # 分析当前行的上下文
        context = self._analyze_completion_context(current_line, column)
        
        if context['type'] == 'from_module':
            # from xxx 后面补全模块名
            suggestions = self._get_module_completions(context['prefix'])
            self.completionReady.emit(suggestions[:15])
            return
        elif context['type'] == 'from_import':
            # from module import xxx 后面补全模块中的符号
            suggestions = self._get_module_symbols(context['module'], context['prefix'])
            self.completionReady.emit(suggestions[:15])
            return
        elif context['type'] == 'dot_completion':
            # 对象.方法/属性 补全
            suggestions = self._get_object_members(context['object'], context['prefix'], text)
            self.completionReady.emit(suggestions[:15])
            return
        elif context['type'] == 'self_completion':
            # self.方法/属性 补全
            suggestions = self._get_self_members(context['prefix'], text, line)
            self.completionReady.emit(suggestions[:15])
            return
        
        # 普通补全逻辑
        word_match = context['prefix']
        
        # 基础Python关键字和内置函数
        python_completions = {
            'import', 'from', 'def', 'class', 'if', 'elif', 'else', 'for', 'while',
            'try', 'except', 'finally', 'with', 'as', 'return', 'yield', 'break',
            'continue', 'pass', 'and', 'or', 'not', 'in', 'is', 'lambda', 'global',
            'nonlocal', 'assert', 'del', 'raise', 'async', 'await',
            'True', 'False', 'None',
            'print', 'len', 'range', 'str', 'int', 'float', 'bool', 'list', 'dict',
            'tuple', 'set', 'frozenset', 'open', 'input', 'type', 'isinstance',
            'hasattr', 'getattr', 'setattr', 'delattr', 'dir', 'vars', 'id',
            'abs', 'round', 'min', 'max', 'sum', 'all', 'any', 'sorted', 'reversed',
            'enumerate', 'zip', 'map', 'filter', 'iter', 'next',
            'os', 'sys', 'json', 'time', 'datetime', 'random', 'math', 're',
            'collections', 'itertools', 'functools', 'pathlib', 'urllib', 'requests'
        }
        
        # 如果在类方法内部，添加self关键字
        if self._is_inside_class_method(text, line):
            python_completions.add('self')
        
        # 解析项目中的类和函数
        project_symbols = self._extract_project_symbols()
        all_completions = python_completions.union(project_symbols)
        
        if word_match:
            suggestions = [item for item in all_completions if item.startswith(word_match)]
            suggestions.sort()
            if suggestions:
                self.completionReady.emit(suggestions[:20])
                return
        if not word_match or len(word_match) == 1:
            # 优先显示项目符号
            project_items = [item for item in project_symbols if len(item) > 2][:8]
            builtin_items = ['print', 'import', 'def', 'class', 'if', 'for', 'while', 'try']
            combined = project_items + builtin_items
            self.completionReady.emit(combined[:15])
        else:
            self.completionReady.emit([])

    def _extract_project_symbols(self):
        """从项目文件中提取类名和函数名，带缓存机制"""
        import time
        current_time = time.time()
        
        # 如果缓存存在且在30秒内，直接返回缓存结果
        if self._symbol_cache and (current_time - self._last_symbol_scan) < 30:
            return self._symbol_cache
        
        symbols = set()
        try:
            for root, dirs, files in os.walk(self.project_root):
                # 排除常见的非代码目录
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'node_modules', 'venv', 'env']]
                
                for file in files:
                    if file.endswith('.py'):
                        file_path = os.path.join(root, file)
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()
                            symbols.update(self._parse_python_symbols(content))
                        except Exception:
                            continue
        except Exception:
            pass
        
        # 更新缓存
        self._symbol_cache = symbols
        self._last_symbol_scan = current_time
        return symbols
        
    def _parse_python_symbols(self, code):
        """解析Python代码中的类名和函数名"""
        import re
        symbols = set()
        
        # 匹配类定义
        class_pattern = r'^class\s+([A-Za-z_][A-Za-z0-9_]*)\s*[\(:]'
        for match in re.finditer(class_pattern, code, re.MULTILINE):
            symbols.add(match.group(1))
        
        # 匹配函数定义（排除私有函数）
        func_pattern = r'^(?:async\s+)?def\s+([A-Za-z_][A-Za-z0-9_]*)\s*\('
        for match in re.finditer(func_pattern, code, re.MULTILINE):
            func_name = match.group(1)
            if not func_name.startswith('_'):  # 排除私有函数
                symbols.add(func_name)
        
        # 匹配import语句中的模块和符号
        import_pattern = r'^(?:from\s+[\w.]+\s+)?import\s+((?:\w+(?:\s*,\s*\w+)*)+)'
        for match in re.finditer(import_pattern, code, re.MULTILINE):
            imports = match.group(1).replace(' ', '').split(',')
            for imp in imports:
                if imp and not imp.startswith('_'):
                    symbols.add(imp)
        
        return symbols

    def _analyze_completion_context(self, current_line, column):
        """分析代码补全的上下文"""
        import re
        
        # 获取光标前的文本
        before_cursor = current_line[:column]
        
        # 提取当前输入的词
        word_match = ""
        for i in range(column - 1, -1, -1):
            if current_line[i].isalnum() or current_line[i] == '_':
                word_match = current_line[i] + word_match
            else:
                break
        
        
        # 分析点操作符后的补全（类方法/属性）
        # 改进的正则表达式，支持 obj. 和 obj.partial_method 的情况
        dot_match = re.search(r'([a-zA-Z_][a-zA-Z0-9_]*)\.\s*([a-zA-Z_][a-zA-Z0-9_]*)?$', before_cursor)
        if dot_match:
            object_name = dot_match.group(1)
            # 如果有第二个组（即点后面有内容），使用它作为前缀
            prefix_from_dot = dot_match.group(2) if dot_match.group(2) else ""
            # 特殊处理self关键字
            if object_name == 'self':
                return {
                    'type': 'self_completion',
                    'prefix': prefix_from_dot or word_match
                }
            else:
                return {
                    'type': 'dot_completion',
                    'object': object_name,
                    'prefix': prefix_from_dot or word_match
                }
        
        # 分析 from ... import ... 语法
        # 匹配 "from module_name import "
        from_import_match = re.search(r'from\s+([a-zA-Z_][a-zA-Z0-9_.]*)\s+import\s+', before_cursor)
        if from_import_match:
            module_name = from_import_match.group(1)
            return {
                'type': 'from_import',
                'module': module_name,
                'prefix': word_match
            }
        
        # 匹配 "from "
        from_match = re.search(r'from\s+$', before_cursor)
        if from_match or (before_cursor.strip().startswith('from ') and 'import' not in before_cursor):
            return {
                'type': 'from_module',
                'prefix': word_match
            }
        
        # 普通补全
        return {
            'type': 'normal',
            'prefix': word_match
        }

    def _get_module_completions(self, prefix):
        """获取模块名补全列表"""
        modules = set()
        
        # 添加项目中的Python文件作为模块
        try:
            for root, dirs, files in os.walk(self.project_root):
                # 排除常见的非代码目录
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'node_modules', 'venv', 'env']]
                
                for file in files:
                    if file.endswith('.py') and file != '__init__.py':
                        # 计算相对于项目根的模块路径
                        rel_path = os.path.relpath(os.path.join(root, file), self.project_root)
                        module_path = rel_path.replace(os.sep, '.').replace('.py', '')
                        modules.add(module_path)
                        
                        # 如果在子目录中，也添加简化的模块名
                        if '.' in module_path:
                            simple_name = os.path.splitext(file)[0]
                            modules.add(simple_name)
        except Exception:
            pass
        
        # 添加常用的标准库模块
        standard_modules = {
            'os', 'sys', 'json', 'time', 'datetime', 'random', 'math', 're',
            'collections', 'itertools', 'functools', 'pathlib', 'urllib', 'requests',
            'numpy', 'pandas', 'matplotlib', 'scipy', 'sklearn', 'tensorflow', 'torch'
        }
        modules.update(standard_modules)
        
        # 根据前缀过滤
        if prefix:
            filtered = [m for m in modules if m.startswith(prefix)]
        else:
            filtered = list(modules)
        
        return sorted(filtered)

    def _get_module_symbols(self, module_name, prefix):
        """获取指定模块中的符号"""
        symbols = set()
        
        # 查找项目中对应的Python文件
        module_file = self._find_module_file(module_name)
        if module_file and os.path.exists(module_file):
            try:
                with open(module_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                symbols.update(self._parse_python_symbols(content))
            except Exception:
                pass
        
        # 如果是标准库模块，添加一些常见的符号
        if module_name in ['os', 'sys', 'json', 'time', 'datetime', 'random', 'math', 're']:
            symbols.update(self._get_standard_module_symbols(module_name))
        
        # 根据前缀过滤
        if prefix:
            filtered = [s for s in symbols if s.startswith(prefix)]
        else:
            filtered = list(symbols)
        
        return sorted(filtered)

    def _find_module_file(self, module_name):
        """查找模块对应的文件路径"""
        # 处理包含模块信息的类名（如 "customHeat.customHeat"）
        if '.' in module_name:
            parts = module_name.split('.')
            if len(parts) == 2 and parts[0] == parts[1]:
                # 处理 "moduleName.ClassName" 的情况，其中模块名和类名相同
                target_module = parts[0]
            else:
                target_module = parts[0]  # 使用第一部分作为模块名
        else:
            target_module = module_name
        
        # 扩展搜索范围，包括项目根目录的父目录
        search_paths = [
            self.project_root,
            os.path.dirname(self.project_root),  # 父目录
            os.path.join(self.project_root, '..', '..'),  # 上两级目录
        ]
        
        # 特别优先搜索 AlgorithmPlugin 目录
        algorithm_plugin_dir = os.path.join(self.project_root, "AlgorithmPlugin")
        if os.path.exists(algorithm_plugin_dir):
            search_paths.insert(0, algorithm_plugin_dir)
        
        for search_root in search_paths:
            if not os.path.exists(search_root):
                continue
                
            try:
                for root, dirs, files in os.walk(search_root):
                    # 限制搜索深度，避免过深的递归
                    depth = root[len(search_root):].count(os.sep)
                    if depth > 4:  # 最多搜索4层深度
                        continue
                        
                    for file in files:
                        if file.endswith('.py'):
                            file_name = os.path.splitext(file)[0]
                            if file_name == target_module:
                                return os.path.join(root, file)
            except Exception:
                continue
        
        return None

    def _get_standard_module_symbols(self, module_name):
        """获取标准库模块的常见符号"""
        symbols_map = {
            'os': {'path', 'getcwd', 'listdir', 'makedirs', 'remove', 'rename', 'environ', 'system'},
            'sys': {'argv', 'exit', 'path', 'version', 'platform', 'stdout', 'stderr', 'stdin'},
            'json': {'dumps', 'loads', 'dump', 'load', 'JSONEncoder', 'JSONDecoder'},
            'time': {'time', 'sleep', 'strftime', 'strptime', 'localtime', 'gmtime'},
            'datetime': {'datetime', 'date', 'time', 'timedelta', 'timezone'},
            'random': {'random', 'randint', 'choice', 'shuffle', 'sample', 'uniform'},
            'math': {'pi', 'e', 'sin', 'cos', 'tan', 'sqrt', 'log', 'exp', 'floor', 'ceil'},
            're': {'compile', 'search', 'match', 'findall', 'sub', 'split', 'IGNORECASE', 'MULTILINE'}
        }
        return symbols_map.get(module_name, set())

    def _get_object_members(self, object_name, prefix, full_text):
        """获取对象的成员（方法和属性）"""
        members = set()
        
        # 特殊处理：如果对象可能是customHeat或其他AlgorithmPlugin的实例
        algorithm_methods = self._get_algorithm_plugin_methods(object_name, full_text)
        if algorithm_methods:
            members.update(algorithm_methods)
            # 添加其他常见的方法
            members.update(['__init__', '__str__', '__repr__'])
        
        # 首先检查是否是已知的内置类型
        builtin_members = self._get_builtin_type_members(object_name)
        if builtin_members:
            members.update(builtin_members)
        
        # 分析代码中的类定义和变量赋值
        class_name = self._infer_object_type(object_name, full_text)
        if class_name:
            class_members = self._get_class_members(class_name)
            members.update(class_members)
        
        # 根据前缀过滤
        if prefix:
            filtered = [m for m in members if m.startswith(prefix)]
        else:
            filtered = list(members)
        
        return sorted(filtered)
    
    def _is_algorithm_plugin_instance(self, object_name, full_text):
        """检测对象是否可能是AlgorithmPlugin的实例"""
        import re
        
        # 检查是否有类似 obj = SomeClass() 的赋值，其中SomeClass可能继承自AlgorithmPlugin
        assignment_patterns = [
            rf'{re.escape(object_name)}\s*=\s*customHeat\s*\(',
            rf'{re.escape(object_name)}\s*=\s*([A-Za-z_][A-Za-z0-9_]*)\s*\(',
        ]
        
        for pattern in assignment_patterns:
            if re.search(pattern, full_text):
                return True
        
        # 检查导入语句中是否有from customXXX import customXXX
        if re.search(r'from\s+custom[A-Za-z_][A-Za-z0-9_]*\s+import\s+custom[A-Za-z_][A-Za-z0-9_]*', full_text):
            return True
            
        return False
    
    def _get_algorithm_plugin_methods(self, object_name, full_text):
        """动态获取 AlgorithmPlugin 实例的实际方法"""
        import re
        
        # 首先尝试从赋值语句中获取类名
        assignment_pattern = rf'{re.escape(object_name)}\s*=\s*([A-Za-z_][A-Za-z0-9_]*)\s*\('
        match = re.search(assignment_pattern, full_text)
        if match:
            class_name = match.group(1)
            return self._get_algorithm_plugin_methods_by_class(class_name)
        
        return set()
    
    def _get_algorithm_plugin_methods_by_class(self, class_name):
        """根据类名获取 AlgorithmPlugin 相关方法"""
        methods = set()
        
        # 在 AlgorithmPlugin 目录中搜索该类
        algorithm_plugin_dir = os.path.join(self.project_root, "AlgorithmPlugin")
        if not os.path.exists(algorithm_plugin_dir):
            return methods
        
        try:
            # 获取所有子目录并按时间戳排序（最新的在前）
            subdirs = []
            for item in os.listdir(algorithm_plugin_dir):
                item_path = os.path.join(algorithm_plugin_dir, item)
                if os.path.isdir(item_path) and not item.startswith('.'):
                    subdirs.append(item)
            
            # 按目录名中的时间戳排序（假设格式是 customEquation_YYYYMMDD_HHMMSS）
            subdirs.sort(reverse=True)  # 最新的在前
            
            # 按优先级搜索目录
            for subdir in subdirs:
                subdir_path = os.path.join(algorithm_plugin_dir, subdir)
                
                for file in os.listdir(subdir_path):
                    if file.endswith('.py'):
                        file_path = os.path.join(subdir_path, file)
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()
                            
                            # 检查是否包含我们要找的类
                            if f'class {class_name}' in content:
                                class_methods = self._extract_class_methods(content, class_name)
                                if class_methods:
                                    methods.update(class_methods)
                                    return methods  # 找到就返回最新版本的方法
                                
                        except Exception:
                            continue
            
            # 如果没有找到特定类，尝试查找文件名匹配的
            for subdir in subdirs:
                subdir_path = os.path.join(algorithm_plugin_dir, subdir)
                
                for file in os.listdir(subdir_path):
                    if file.endswith('.py') and class_name.lower() in file.lower():
                        file_path = os.path.join(subdir_path, file)
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()
                            
                            all_methods = self._extract_all_methods(content)
                            if all_methods:
                                methods.update(all_methods)
                                return methods
                                
                        except Exception:
                            continue
                            
        except Exception:
            pass
        
        return methods
    
    def _extract_all_methods(self, code):
        """从代码中提取所有方法定义"""
        import re
        methods = set()
        
        # 查找所有方法定义
        method_pattern = r'def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\('
        matches = re.findall(method_pattern, code)
        
        for method_name in matches:
            # 排除私有方法，但保留特殊方法
            if not method_name.startswith('_') or method_name.startswith('__'):
                if method_name.startswith('__') and method_name.endswith('__'):
                    # 只保留常用的特殊方法
                    if method_name in ['__init__', '__str__', '__repr__', '__len__', '__getitem__', '__setitem__']:
                        methods.add(method_name)
                else:
                    methods.add(method_name)
        
        return methods

    def _get_builtin_type_members(self, object_name):
        """获取内置类型的成员方法"""
        # 常见的内置类型方法
        builtin_types = {
            'str': {'upper', 'lower', 'strip', 'split', 'join', 'replace', 'find', 'startswith', 'endswith', 'format', 'encode', 'decode'},
            'list': {'append', 'extend', 'insert', 'remove', 'pop', 'clear', 'index', 'count', 'sort', 'reverse', 'copy'},
            'dict': {'get', 'keys', 'values', 'items', 'pop', 'popitem', 'clear', 'update', 'copy', 'setdefault'},
            'set': {'add', 'remove', 'discard', 'pop', 'clear', 'copy', 'union', 'intersection', 'difference'},
            'file': {'read', 'write', 'readline', 'readlines', 'writelines', 'close', 'flush', 'seek', 'tell'},
        }
        
        # 检查变量名是否暗示类型
        if any(hint in object_name.lower() for hint in ['str', 'string', 'text']):
            return builtin_types.get('str', set())
        elif any(hint in object_name.lower() for hint in ['list', 'array', 'items']):
            return builtin_types.get('list', set())
        elif any(hint in object_name.lower() for hint in ['dict', 'map', 'config']):
            return builtin_types.get('dict', set())
        elif any(hint in object_name.lower() for hint in ['set']):
            return builtin_types.get('set', set())
        elif any(hint in object_name.lower() for hint in ['file', 'f']):
            return builtin_types.get('file', set())
        
        return set()

    def _infer_object_type(self, object_name, full_text):
        """推断对象的类型"""
        import re
        
        
        # 查找变量赋值，推断类型
        # 例如：obj = MyClass() 或 obj = MyClass.create()
        assignment_pattern = rf'{re.escape(object_name)}\s*=\s*([A-Za-z_][A-Za-z0-9_]*)\s*\('
        match = re.search(assignment_pattern, full_text)
        if match:
            class_name = match.group(1)
            # 检查这个类是否是通过 from ... import 导入的
            imported_class = self._resolve_imported_class(class_name, full_text)
            resolved_class = imported_class or class_name
            return resolved_class
        
        # 查找类型注解
        # 例如：obj: MyClass = ...
        annotation_pattern = rf'{re.escape(object_name)}\s*:\s*([A-Za-z_][A-Za-z0-9_]*)'
        match = re.search(annotation_pattern, full_text)
        if match:
            class_name = match.group(1)
            imported_class = self._resolve_imported_class(class_name, full_text)
            return imported_class or class_name
        
        # 如果对象名本身就是一个已知的类名，直接返回
        project_symbols = self._extract_project_symbols()
        if object_name in project_symbols:
            # 检查这个符号是否是类名
            if self._is_class_name(object_name):
                return object_name
        
        return None

    def _resolve_imported_class(self, class_name, full_text):
        """解析导入的类，返回完整的类信息"""
        import re
        
        # 查找 from module import ClassName 语句
        # 包括 from customHeat import customHeat 这种情况
        import_pattern = rf'from\s+([a-zA-Z_][a-zA-Z0-9_.]*)\s+import\s+.*\b{re.escape(class_name)}\b'
        match = re.search(import_pattern, full_text)
        if match:
            module_name = match.group(1)
            # 对于 from customHeat import customHeat 这种情况，直接返回类名
            # 因为模块名和类名相同
            if module_name == class_name:
                return class_name
            # 返回包含模块信息的类标识
            return f"{module_name}.{class_name}"
        
        # 查找 import module 然后 module.ClassName 的使用
        direct_import_pattern = rf'import\s+([a-zA-Z_][a-zA-Z0-9_.]*)'
        for imp_match in re.finditer(direct_import_pattern, full_text):
            module_name = imp_match.group(1)
            if class_name.startswith(module_name + '.'):
                return class_name
        
        return None

    def _is_class_name(self, name):
        """检查名称是否是类名（通常以大写字母开头）"""
        return name and name[0].isupper()

    def _get_class_members(self, class_name, _recursion_depth=0):
        """获取指定类的成员方法"""
        import time
        
        # 防止无限递归
        if _recursion_depth > 3:
            return set()
        
        # 清理过期缓存（每30秒）
        current_time = time.time()
        if self._last_cache_clear == 0:
            self._last_cache_clear = current_time
        elif current_time - self._last_cache_clear > 30:
            self._class_members_cache.clear()
            self._module_file_cache.clear()
            self._last_cache_clear = current_time
        
        # 检查缓存
        cache_key = f"{class_name}_{_recursion_depth}"
        if cache_key in self._class_members_cache:
            return self._class_members_cache[cache_key]
        
        members = set()
        
        # 特殊处理：快速返回已知的 AlgorithmPlugin 相关类
        if class_name in ['customHeat', 'AlgorithmPlugin'] or class_name.startswith('custom'):
            # 尝试从文件中获取实际的方法名，而不是硬编码
            algorithm_methods = self._get_algorithm_plugin_methods_by_class(class_name)
            members.update(algorithm_methods)
            if class_name == 'AlgorithmPlugin':
                # 为基类添加通用方法
                if not algorithm_methods:  # 如果没有找到具体方法，添加默认的
                    members.update(['execute', 'execute1'])  # 兼容两种可能的方法名
                # 缓存并返回，避免进一步搜索
                self._class_members_cache[cache_key] = members
                return members
        
        # 限制搜索时间，避免卡顿
        start_time = time.time()
        max_search_time = 0.5  # 最多搜索0.5秒
        
        try:
            # 优先搜索特定的模块文件
            module_file_path = self._find_module_file_cached(class_name)
            if module_file_path and os.path.exists(module_file_path):
                if time.time() - start_time > max_search_time:
                    return members
                    
                try:
                    with open(module_file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    class_methods = self._extract_class_methods(content, class_name)
                    members.update(class_methods)
                    
                    # 简化的父类处理，避免深度递归
                    if _recursion_depth < 2:  # 只允许2层递归
                        parent_classes = self._extract_parent_classes(content, class_name)
                        for parent_class in parent_classes:
                            if time.time() - start_time > max_search_time:
                                break
                            # 特别处理 AlgorithmPlugin
                            if parent_class == 'AlgorithmPlugin':
                                # 添加 AlgorithmPlugin 的常见抽象方法
                                members.update(['execute', 'execute1'])  # 兼容不同的方法名
                            else:
                                # 递归调用，但限制深度
                                parent_methods = self._get_class_members(parent_class, _recursion_depth + 1)
                                members.update(parent_methods)
                                
                except Exception:
                    pass
            
            # 如果没有找到且时间允许，进行有限的项目搜索
            if not members and time.time() - start_time < max_search_time:
                members.update(self._limited_project_search(class_name, max_search_time - (time.time() - start_time)))
                
        except Exception:
            pass
        
        # 缓存结果
        self._class_members_cache[cache_key] = members
        return members
    
    def _find_module_file_cached(self, class_name):
        """缓存版本的模块文件查找"""
        if class_name in self._module_file_cache:
            return self._module_file_cache[class_name]
        
        # 处理导入的类名（如 "customHeat.customHeat"）
        actual_class_name = class_name
        module_name = class_name
        
        if '.' in class_name:
            parts = class_name.split('.')
            if len(parts) == 2:
                module_name, actual_class_name = parts
        
        result = self._find_module_file(module_name)
        self._module_file_cache[class_name] = result
        return result
    
    def _limited_project_search(self, class_name, remaining_time):
        """有限的项目搜索，避免性能问题"""
        import time
        
        members = set()
        start_time = time.time()
        
        # 只搜索最重要的目录
        priority_paths = [
            os.path.join(self.project_root, "AlgorithmPlugin"),
            os.path.join(self.project_root, "algorithm_plugins"),
        ]
        
        for search_path in priority_paths:
            if not os.path.exists(search_path):
                continue
            if time.time() - start_time > remaining_time:
                break
                
            try:
                # 限制搜索深度为2层
                for root, dirs, files in os.walk(search_path):
                    dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__']]
                    
                    depth = root[len(search_path):].count(os.sep)
                    if depth > 2:  # 限制搜索深度
                        continue
                    
                    for file in files[:5]:  # 限制每个目录最多检查5个文件
                        if time.time() - start_time > remaining_time:
                            return members
                            
                        if file.endswith('.py'):
                            file_path = os.path.join(root, file)
                            try:
                                with open(file_path, 'r', encoding='utf-8') as f:
                                    content = f.read(1024)  # 只读前1024字符
                                
                                if f'class {class_name}' in content:
                                    # 读取完整文件
                                    f.seek(0)
                                    full_content = f.read()
                                    class_methods = self._extract_class_methods(full_content, class_name)
                                    members.update(class_methods)
                                    
                                    # 检查是否继承自 AlgorithmPlugin
                                    if 'AlgorithmPlugin' in content:
                                        # 从内容中提取实际的方法名
                                        actual_methods = self._extract_class_methods(full_content, class_name)
                                        members.update(actual_methods)
                                    
                                    return members  # 找到就立即返回
                            except Exception:
                                continue
            except Exception:
                continue
        
        return members

    def _extract_class_methods(self, code, class_name):
        """从代码中提取指定类的方法"""
        import re
        methods = set()
        
        # 更简单的类定义匹配方式
        lines = code.split('\n')
        in_class = False
        class_indent = 0
        
        for i, line in enumerate(lines):
            # 检查是否是目标类的定义
            if re.match(rf'class\s+{re.escape(class_name)}\s*[\(:]', line.strip()):
                in_class = True
                class_indent = len(line) - len(line.lstrip())
                continue
            
            if in_class:
                # 检查是否还在类体内（通过缩进判断）
                if line.strip() and len(line) - len(line.lstrip()) <= class_indent:
                    # 遇到同级或更外层的代码，类定义结束
                    break
                
                # 查找方法定义
                method_match = re.match(r'\s*def\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(', line)
                if method_match:
                    method_name = method_match.group(1)
                    # 排除私有方法，但保留特殊方法如 __init__
                    if not method_name.startswith('_') or method_name.startswith('__'):
                        if method_name.startswith('__') and method_name.endswith('__'):
                            # 特殊方法，只保留常用的
                            if method_name in ['__init__', '__str__', '__repr__', '__len__', '__getitem__', '__setitem__']:
                                methods.add(method_name)
                        else:
                            methods.add(method_name)
        
        return methods

    def _extract_parent_classes(self, code, class_name):
        """提取类的父类"""
        import re
        parent_classes = set()
        
        # 查找类定义及其父类
        class_pattern = rf'class\s+{re.escape(class_name)}\s*\(\s*([^)]+)\s*\)\s*:'
        match = re.search(class_pattern, code)
        if match:
            parent_str = match.group(1).strip()
            # 分割多个父类
            parents = [p.strip() for p in parent_str.split(',') if p.strip()]
            for parent in parents:
                # 移除泛型参数等复杂语法
                parent = re.sub(r'\[.*?\]', '', parent).strip()
                if parent and parent != 'object':
                    # 解析导入的父类
                    resolved_parent = self._resolve_imported_class(parent, code)
                    parent_classes.add(resolved_parent or parent)
        
        return parent_classes

    def _is_inside_class_method(self, full_text, current_line):
        """检测当前位置是否在类方法内部"""
        import re
        lines = full_text.split('\n')
        if current_line >= len(lines):
            return False
        
        # 从当前行向上搜索，查找最近的class和def定义
        class_found = False
        method_found = False
        current_indent = float('inf')
        
        for i in range(current_line, -1, -1):
            line = lines[i]
            if not line.strip():
                continue
                
            line_indent = len(line) - len(line.lstrip())
            
            # 如果遇到更外层的代码，停止搜索
            if line_indent < current_indent:
                current_indent = line_indent
                
                # 检查是否是方法定义
                if re.match(r'\s*def\s+', line):
                    method_found = True
                    # 检查方法是否有self参数
                    if 'self' in line:
                        continue
                    else:
                        return False
                
                # 检查是否是类定义
                elif re.match(r'\s*class\s+', line):
                    class_found = True
                    break
                
                # 如果遇到其他同级定义，说明不在类方法内
                elif re.match(r'\s*(def|class)\s+', line):
                    return False
        
        return class_found and method_found

    def _get_self_members(self, prefix, full_text, current_line):
        """获取当前类的self成员（方法和属性）"""
        members = set()
        
        # 查找当前类的名称
        current_class = self._find_current_class(full_text, current_line)
        if current_class:
            # 获取当前类的所有方法
            class_methods = self._get_class_members(current_class)
            members.update(class_methods)
            
            # 分析当前类中的实例变量（self.xxx = yyy）
            instance_vars = self._extract_instance_variables(full_text, current_class)
            members.update(instance_vars)
        
        # 根据前缀过滤
        if prefix:
            filtered = [m for m in members if m.startswith(prefix)]
        else:
            filtered = list(members)
        
        return sorted(filtered)

    def _find_current_class(self, full_text, current_line):
        """查找当前位置所在的类名"""
        import re
        lines = full_text.split('\n')
        if current_line >= len(lines):
            return None
        
        # 向上搜索最近的类定义
        for i in range(current_line, -1, -1):
            line = lines[i]
            class_match = re.match(r'\s*class\s+([A-Za-z_][A-Za-z0-9_]*)\s*[\(:]', line)
            if class_match:
                return class_match.group(1)
        
        return None

    def _extract_instance_variables(self, full_text, class_name):
        """提取类中的实例变量"""
        import re
        variables = set()
        
        lines = full_text.split('\n')
        in_class = False
        class_indent = 0
        
        for line in lines:
            # 检查是否是目标类的定义
            if re.match(rf'class\s+{re.escape(class_name)}\s*[\(:]', line.strip()):
                in_class = True
                class_indent = len(line) - len(line.lstrip())
                continue
            
            if in_class:
                # 检查是否还在类体内（通过缩进判断）
                if line.strip() and len(line) - len(line.lstrip()) <= class_indent:
                    break
                
                # 查找 self.variable = value 模式
                self_var_match = re.search(r'self\.([a-zA-Z_][a-zA-Z0-9_]*)\s*=', line)
                if self_var_match:
                    var_name = self_var_match.group(1)
                    variables.add(var_name)
        
        return variables

    # -------------------- File I/O helpers for QML editor --------------------
    @Slot(result=str)
    def getCwd(self) -> str:
        try:    
            return os.getcwd()            
        except Exception:
            return ""
    
    @Slot(result=str)
    def getResourcePath(self) -> str:
        """获取资源文件路径（支持打包后的程序）"""
        try:
            # 尝试多种方式定位资源目录
            possible_paths = []
            
            # 1. 开发环境：相对于当前文件
            current_file_dir = os.path.dirname(os.path.abspath(__file__))
            dev_path = os.path.normpath(os.path.join(current_file_dir, '..'))
            possible_paths.append(('dev_path', dev_path))          
            
            # 2. macOS 打包环境：在 .app/Contents/Resources 中
            if sys.platform == 'darwin':               
                
                # 检查是否在 .app 包中
                if '.app/Contents/' in current_file_dir:                  
                    # 提取 .app 路径
                    app_index = current_file_dir.find('.app/Contents/')
                    if app_index != -1:
                        app_path = current_file_dir[:app_index + 4]  # 包含 .app
                        resources_path = os.path.join(app_path, 'Contents', 'Resources')
                        possible_paths.append(('app_resources', resources_path))                      
                
                # 检查 _internal 目录（PyInstaller）
                if hasattr(sys, '_MEIPASS'):
                    internal_path = sys._MEIPASS
                    possible_paths.append(('_MEIPASS', internal_path))                
            
            # 3. Windows/Linux 打包环境
            if hasattr(sys, '_MEIPASS'):
                if sys.platform != 'darwin':  # 避免重复添加
                    internal_path = sys._MEIPASS
                    possible_paths.append(('_MEIPASS', internal_path))                  
            
            # 4. 工作目录
            cwd = os.getcwd()
            possible_paths.append(('cwd', cwd))           
            
            # 查找包含 algorithm_plugins 目录的路径           
            for label, path in possible_paths:
                algorithm_plugins_dir = os.path.join(path, 'algorithm_plugins')
                exists = os.path.exists(algorithm_plugins_dir)             
                if exists:
                    # 列出目录内容
                    try:
                        files = os.listdir(algorithm_plugins_dir)                      
                    except Exception as e:
                        print(f"[ResourcePath]   Cannot list directory: {e}")
                                      
                    return os.path.normpath(path)
            
            # 如果都找不到，返回第一个可能的路径
            default_path = possible_paths[0][1] if possible_paths else os.getcwd()           
            return default_path
        except Exception as e:
            print(f"[ResourcePath] Error: {e}")         
            return os.getcwd()
    
    @Slot(result=str)
    def getUserHomePath(self) -> str:
        """获取用户主目录路径（跨平台支持）"""
        try:
            # 使用 Path.home() 获取用户主目录（Python 3.5+）
            from pathlib import Path
            home_path = str(Path.home())         
            return home_path
        except Exception as e:
            # 降级方案：使用 os.path.expanduser
            try:
                home_path = os.path.expanduser("~")               
                return home_path
            except Exception as e2:            
                return os.getcwd()

    @Slot(result=list)
    def getBoundaryConditions(self) -> list:
        try:
            try:
                from .jsonData import boundaryConditionList
            except Exception:
                import QuantumIde.jsonData as jd
                boundaryConditionList = getattr(jd, 'boundaryConditionList', [])           
            return boundaryConditionList
        except Exception as e:
            try:
                self.errorReady.emit(str(e))
            except Exception:
                pass
            return []
    @Slot(result=list)
    def getDiscreteFormatList(self) -> list:
        try:
            try:
                from .jsonData import discreteFormatList
            except Exception:
                import QuantumIde.jsonData as jd
                discreteFormatList = getattr(jd, 'discreteFormatList', [])           
            return discreteFormatList
        except Exception as e:
            try:
                self.errorReady.emit(str(e))
            except Exception:
                pass
            return []
    @Slot(str, result=str)
    def readFile(self, filePath: str) -> str:
        try:
            with open(filePath, "r", encoding="utf-8") as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                with open(filePath, "r", encoding="gbk", errors="replace") as f:
                    return f.read()
            except Exception as e:
                self.errorReady.emit(str(e))
                return ""
        except Exception as e:
            self.errorReady.emit(str(e))
            return ""

    @Slot(str, str, result=bool)
    def writeFile(self, filePath: str, content: str) -> bool:
        try:
            folder = os.path.dirname(filePath)
            if folder and not os.path.exists(folder):
                os.makedirs(folder, exist_ok=True)
            with open(filePath, "w", encoding="utf-8") as f:
                f.write(content)
            return True
        except Exception as e:
            self.errorReady.emit(str(e))
            return False

    @Slot(str, result=bool)
    def createPythonFile(self, filePath: str) -> bool:
        try:
            if not filePath.lower().endswith(".py"):
                filePath = filePath + ".py"
            if os.path.exists(filePath):
                # Already exists counts as success for UX; do not overwrite here
                return True
            folder = os.path.dirname(filePath)
            if folder and not os.path.exists(folder):
                os.makedirs(folder, exist_ok=True)
            template = "# -*- coding: utf-8 -*-\n\nif __name__ == '__main__':\n    print('Hello from', __file__)\n"
            with open(filePath, "w", encoding="utf-8") as f:
                f.write(template)
            return True
        except Exception as e:
            self.errorReady.emit(str(e))
            return False

    @Slot(str)
    def setActiveFile(self, filePath: str):
        try:
            if not filePath:
                self._debug_filename = "temp_document.py"
                return
            # Prefer a path relative to CWD if possible; otherwise keep absolute
            cwd = os.getcwd()
            full_path = os.path.abspath(filePath)
            if full_path.startswith(os.path.join(cwd, '')):
                rel = os.path.relpath(full_path, cwd)
                self._debug_filename = rel
            else:
                self._debug_filename = full_path
        except Exception:
            self._debug_filename = "temp_document.py"

    # --------------- Path utilities ---------------
    @Slot(str, result=bool)
    def pathExists(self, path: str) -> bool:
        try:
            return os.path.exists(path)
        except Exception:
            return False

    @Slot(str, result=bool)
    def makeDirs(self, dirPath: str) -> bool:
        try:
            if dirPath and not os.path.exists(dirPath):
                os.makedirs(dirPath, exist_ok=True)
            return True
        except Exception as e:
            self.errorReady.emit(str(e))
            return False

    # --------------- Directory listing ---------------
    @Slot(str, result=list)
    def getPythonFiles(self, directory: str) -> list:
        try:
            if not directory or not os.path.isdir(directory):
                return []
            python_files = []
            for name in os.listdir(directory):
                full_path = os.path.join(directory, name)
                if os.path.isfile(full_path) and name.lower().endswith('.py'):
                    python_files.append(name)
            python_files.sort(key=lambda s: s.lower())
            return python_files
        except Exception as e:
            self.errorReady.emit(str(e))
            return []

    @Slot(str, str, result=bool)
    def copyFile(self, src_path: str, dst_path: str) -> bool:
        try:
            if not src_path or not dst_path:
                return False
            src_abs = os.path.abspath(src_path)
            dst_abs = os.path.abspath(dst_path)
            dst_dir = os.path.dirname(dst_abs)
            if dst_dir and not os.path.exists(dst_dir):
                os.makedirs(dst_dir, exist_ok=True)
            shutil.copyfile(src_abs, dst_abs)
            return True
        except Exception as e:
            self.errorReady.emit(str(e))
            return False

    @Slot(str, str, result=bool)
    def renameFile(self, old_path: str, new_path: str) -> bool:
        try:
            if not old_path or not new_path:
                return False
            old_abs = os.path.abspath(old_path)
            new_abs = os.path.abspath(new_path)
            new_dir = os.path.dirname(new_abs)
            if new_dir and not os.path.exists(new_dir):
                os.makedirs(new_dir, exist_ok=True)
            os.replace(old_abs, new_abs)
            return True
        except Exception as e:
            self.errorReady.emit(str(e))
            return False

    @Slot(str, result=bool)
    def deleteFile(self, file_path: str) -> bool:
        try:
            if not file_path:
                return False
            abs_path = os.path.abspath(file_path)
            if os.path.isfile(abs_path):
                os.remove(abs_path)
                return True
            return False
        except Exception as e:
            self.errorReady.emit(str(e))
            return False

    @Slot(str, result=bool)
    def removeDirectory(self, dir_path: str) -> bool:
        """删除目录及其所有内容"""
        try:
            if not dir_path:
                return False
            abs_path = os.path.abspath(dir_path)
            if os.path.exists(abs_path):
                if os.path.isdir(abs_path):
                    # 使用 shutil.rmtree 删除整个目录树
                    shutil.rmtree(abs_path)
                    return True
                elif os.path.isfile(abs_path):
                    # 如果是文件，直接删除
                    os.remove(abs_path)
                    return True
            return False
        except Exception as e:
            self.errorReady.emit(f"删除目录失败: {str(e)}")
            return False

    @Slot(str, result=bool)
    def removeEmptyDirectory(self, dir_path: str) -> bool:
        """删除空目录"""
        try:
            if not dir_path:
                return False
            abs_path = os.path.abspath(dir_path)
            if os.path.exists(abs_path) and os.path.isdir(abs_path):
                # 检查目录是否为空
                if not os.listdir(abs_path):
                    os.rmdir(abs_path)
                    return True
                else:
                    # 目录不为空，返回False
                    return False
            return False
        except Exception as e:
            self.errorReady.emit(f"删除空目录失败: {str(e)}")
            return False
    @Slot(str,result=str)
    def get_python_version(self,executable_path):   
        if not executable_path or not os.path.exists(executable_path):
            return '路径无效'           
        try:          
            result = subprocess.run(
                [executable_path, '--version'],
                capture_output=True,
                text=True,
                check=True,
                encoding='utf-8',
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            )          
            output = result.stdout.strip() or result.stderr.strip()           
            version = output.split(' ')[1]
            return version
        except (subprocess.CalledProcessError, IndexError, FileNotFoundError) as e:       
            return '未知版本'


    @Slot()
    def getPythonInterpreter(self):
        if self._python_worker and self._python_worker.isRunning():
            self._python_worker.quit()
            self._python_worker.wait()
        
        self._python_worker = PythonInterpreterWorker(self)
        
        self._python_worker.finished.connect(self._onPythonInterpreterDetected)
        self._python_worker.error.connect(self._onPythonInterpreterError)            
        self._python_worker.start()
    
    def _onPythonInterpreterDetected(self, environments):       
        self.pythonInterpreter.emit(environments)       
        if self._python_worker:
            self._python_worker.deleteLater()
            self._python_worker = None
    
    def _onPythonInterpreterError(self, error_msg):
        print(f"Python解释器检测出错: {error_msg}")
        self.pythonInterpreter.emit({})
        if self._python_worker:
            self._python_worker.deleteLater()
            self._python_worker = None
    
    def _cleanup_threads(self):       
        if self._python_worker:
            if self._python_worker.isRunning():
                self._python_worker.quit()
                if not self._python_worker.wait(3000): 
                    self._python_worker.terminate()
                    self._python_worker.wait()
            self._python_worker.deleteLater()
            self._python_worker = None
        
        # 清理调试进程
        if self._debug_process:
            try:
                self._debug_process.terminate()
                self._debug_process.wait(timeout=2)
            except Exception:
                pass
            self._debug_process = None
    
    @Slot(str)
    def setPythonInterpreter(self, pythonInterpreter: str):
        self.python_path = pythonInterpreter
        is_empty = not pythonInterpreter or not pythonInterpreter.strip() or not os.path.exists(pythonInterpreter)
        self.pythonPathEmpty.emit(is_empty)

        self._savePythonInterpreterToSettings(pythonInterpreter.strip())
            
    
    @Slot(str)
    def setProjectRoot(self, projectPath: str):
        """设置当前项目的根目录"""
        if not projectPath or not projectPath.strip():
            return

        normalized_path = projectPath.strip()
        if not os.path.exists(normalized_path):
            return

        # 更新项目根目录
        old_root = self.project_root
        self.project_root = normalized_path

        # 如果项目根目录发生了变化，需要重新初始化相关组件
        if old_root != self.project_root:
            # 清除缓存，因为项目根目录变了
            self._symbol_cache.clear()
            self._class_members_cache.clear()
            self._module_file_cache.clear()

            # 重新设置LSP的工作目录
            if self.lsp_process:
                # 重新注册项目文件到LSP
                self._register_project_files()

        # 从.settings.json加载Python解释器路径
        loaded_path = self._loadPythonInterpreterFromSettings()
        if loaded_path:
            self.python_path = loaded_path
            #更新Python解释器路径
            self.outputReady.emit(f"python_version_config: {self.python_path}")
        else:
            # 如果没有找到配置，发送当前空状态
            self.python_path = ""          
            self.pythonPathEmpty.emit(True)
    
    @Slot(result=str)
    def selectPythonInterpreter(self) -> str:
        try:
            app = QApplication.instance()
            if not app:
                return ""
            
            file_filter = "Python 可执行文件 (python.exe python);;所有文件 (*)"
            if platform.system() != "Windows":
                file_filter = "Python 可执行文件 (python python3);;所有文件 (*)"
                       
            file_path, _ = QFileDialog.getOpenFileName(
                None,
                "选择 Python 解释器",
                "",
                file_filter
            )
            
            if file_path:
                try:
                    result = subprocess.run(
                        [file_path, '--version'],
                        capture_output=True,
                        text=True,
                        check=True,
                        timeout=5,
                        creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
                    )
                    if 'Python' in result.stdout or 'Python' in result.stderr:
                        return file_path
                    else:
                        self.errorReady.emit("选择的文件不是有效的Python解释器")
                        return ""
                except Exception as e:
                    self.errorReady.emit(f"验证Python解释器时出错: {str(e)}")
                    return ""
            
            return ""
        except Exception as e:
            self.errorReady.emit(f"选择Python解释器时出错: {str(e)}")
            return ""

    @Slot(str, result=bool)
    def copyCustomAlgorithmToPlugins(self, algorithmPath: str) -> bool:
        """将自定义算法复制到algorithm_plugins目录

        Args:
            algorithmPath: 自定义算法的项目路径

        Returns:
            bool: 复制是否成功
        """
        try:
            import time

            if not algorithmPath or not os.path.exists(algorithmPath):
                self.errorReady.emit(f"Algorithm path does not exist: {algorithmPath}")
                return False

            # 获取algorithm_plugins目录路径（兼容开发和打包环境）
            algo_plugins_dir = self._getAlgorithmPluginsDirectory()

            # 如果是打包环境，优先使用_internal目录
            if getattr(sys, 'frozen', False):
                # 获取可执行文件所在目录
                exe_dir = os.path.dirname(sys.executable)
                internal_dir = os.path.join(exe_dir, '_internal')
                algo_plugins_dir = os.path.join(internal_dir, 'algorithm_plugins')

                # 确保_internal和algorithm_plugins目录存在
                os.makedirs(algo_plugins_dir, exist_ok=True)
            else:
                # 开发环境
                if not algo_plugins_dir:
                    self.errorReady.emit("Cannot find algorithm_plugins directory")
                    return False

                # 确保algorithm_plugins目录存在
                os.makedirs(algo_plugins_dir, exist_ok=True)

            # 复制算法Python文件（排除base_plugin.py）
            copied_files = []
            for file in os.listdir(algorithmPath):
                if file.endswith('.py') and file != 'base_plugin.py':
                    src_file = os.path.join(algorithmPath, file)
                    dst_file = os.path.join(algo_plugins_dir, file)

                    # 直接复制算法文件，如果存在则替换
                    shutil.copy2(src_file, dst_file)
                    copied_files.append(file)

            if copied_files:
                self.outputReady.emit(f"Successfully copied algorithm files to: {algo_plugins_dir}")
                self.outputReady.emit(f"Copied Python files: {', '.join(copied_files)}")
            else:
                self.outputReady.emit("No algorithm files found to copy")

            return True

        except Exception as e:
            self.errorReady.emit(f"Failed to copy custom algorithm: {str(e)}")
            return False

    def _getAlgorithmPluginsDirectory(self) -> str:
        """获取algorithm_plugins目录的路径（兼容开发和打包环境）

        Returns:
            str: algorithm_plugins目录的绝对路径，如果找不到返回None
        """
        # 开发模式 当前目录的上级目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(current_dir)
        algo_plugins_dir = os.path.join(parent_dir, 'algorithm_plugins')

        if os.path.exists(algo_plugins_dir):
            return algo_plugins_dir

        # 尝试打包后的资源目录
        if hasattr(sys, '_MEIPASS'):
            # PyInstaller打包后的环境
            bundle_dir = sys._MEIPASS
            algo_plugins_dir = os.path.join(bundle_dir, 'algorithm_plugins')

            if os.path.exists(algo_plugins_dir):
                return algo_plugins_dir

            # 尝试bundle目录的上级目录
            parent_bundle = os.path.dirname(bundle_dir)
            algo_plugins_dir = os.path.join(parent_bundle, 'algorithm_plugins')

            if os.path.exists(algo_plugins_dir):
                return algo_plugins_dir

            # 尝试_internal目录（PyInstaller在Windows上的打包结构）
            # 获取可执行文件所在目录
            if getattr(sys, 'frozen', False):
                # 获取可执行文件所在的目录
                exe_dir = os.path.dirname(sys.executable)
                internal_dir = os.path.join(exe_dir, '_internal')
                algo_plugins_dir = os.path.join(internal_dir, 'algorithm_plugins')

                if os.path.exists(algo_plugins_dir):
                    return algo_plugins_dir

                # 尝试直接在可执行文件目录下查找
                algo_plugins_dir = os.path.join(exe_dir, 'algorithm_plugins')

                if os.path.exists(algo_plugins_dir):
                    return algo_plugins_dir

        # 尝试工作目录
        cwd = os.getcwd()
        algo_plugins_dir = os.path.join(cwd, 'algorithm_plugins')

        if os.path.exists(algo_plugins_dir):
            return algo_plugins_dir

        # 尝试工作目录的pde_module子目录
        algo_plugins_dir = os.path.join(cwd, 'pde_module', 'algorithm_plugins')

        if os.path.exists(algo_plugins_dir):
            return algo_plugins_dir

        return None

    def _savePythonInterpreterToSettings(self, python_path: str):
        """保存Python解释器路径到 .code/settings.json 文件"""
        try:
            # 确保项目根目录存在
            if not self.project_root or not os.path.exists(self.project_root):
                return

            # 创建 .code 目录路径
            code_dir = os.path.join(self.project_root, '.code')

            # 确保 .code 目录存在
            os.makedirs(code_dir, exist_ok=True)

            # 设置文件路径
            settings_file = os.path.join(code_dir, 'settings.json')

            settings = {}
            if os.path.exists(settings_file):
                try:
                    with open(settings_file, 'r', encoding='utf-8') as f:
                        settings = json.load(f)
                except (json.JSONDecodeError, UnicodeDecodeError):
                    # 如果文件损坏，创建新的设置
                    settings = {}

            # 更新Python解释器路径
            settings['pythonInterpreter'] = python_path

            # 保存设置到文件
            with open(settings_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)

        except Exception as e:
            print(f"保存Python解释器路径失败: {str(e)}")

    def _loadPythonInterpreterFromSettings(self):
        """从 .code/settings.json 文件加载Python解释器路径"""
        try:
            # 确保项目根目录存在
            if not self.project_root or not os.path.exists(self.project_root):
                return None

            # 设置文件路径
            settings_file = os.path.join(self.project_root, '.code', 'settings.json')

            # 检查文件是否存在
            if not os.path.exists(settings_file):
                return None

            # 读取设置
            with open(settings_file, 'r', encoding='utf-8') as f:
                settings = json.load(f)

            # 获取Python解释器路径
            python_path = settings.get('pythonInterpreter')

            # 验证路径是否有效
            if python_path and os.path.exists(python_path):
                return python_path

        except Exception as e:
            # 不抛出异常，只记录错误
            print(f"加载Python解释器路径失败: {str(e)}")

        return None