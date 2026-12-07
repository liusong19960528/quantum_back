# from testAlgorithm.heat import *    # 此处为算法库 根据需要加载
from PySide6.QtCore import QObject, Signal, QRunnable, QThreadPool, QMutex, QTimer
from testAlgorithm.settings.basic import set_stop_callback, set_log_callback, check_stop_callback, info_device
from testAlgorithm.settings.info import *
import importlib
import os, sys
from algorithm_plugins import PluginManager
from testAlgorithm.newModule.json_parser import JSONParser
import multiprocessing
from multiprocessing import Process, Queue
import time

def get_resource_path(relative_path):
    """ 获取打包后的资源绝对路径 """
    if hasattr(sys, '_MEIPASS'):
        base_path = sys._MEIPASS  # 临时解压目录  # type: ignore
    else:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class MainDataProcess(QObject):
    """
    信号信息推送
    """
    signalResultImageList = Signal(list,list,list)    # 计算结果图集 (fig_path, fig_save_path, file_path)
    signalCalcLogInfo = Signal(int,str)         # (infoType,calcInfo) 消息类型和日志信息，消息类型 0 常规消息  1 错误消息  2 警告信息
    signalCircuitImage = Signal(str)            # 量子电路图  
    signalPostMsgInfo = Signal(int,str)         # 消息提示 （int消息类型 0： 成功 1： 警告 2：错误）  str:具体消息内容    
    signalSuccessRateInfo = Signal(str,str)     # 成功率计算 （rateInfo,errorInfo） 成功率 和 计算错误信息      

    equation_url = 'https://randbatch.com/unitarylab/PARAMETER_REFERENCE.html#equation-types'
    boundary_url = 'https://randbatch.com/unitarylab/PARAMETER_REFERENCE.html#boundary-conditions'
    initial_url = 'https://randbatch.com/unitarylab/PARAMETER_REFERENCE.html#initial-conditions' 
    discrete_url = 'https://randbatch.com/unitarylab/PARAMETER_REFERENCE.html#discrete-formats'
    schrodinger_url ='https://randbatch.com/unitarylab/PARAMETER_REFERENCE.html#schrodingerization-methods'
    q2_url = 'https://randbatch.com/unitarylab/Installation.html#custom-initial-conditions'
    def __init__(self):
        super().__init__()
        self.thread_pool = QThreadPool()
        self.temp_files = set()
        self.mutex = QMutex()
        self.is_stopped = False
        
        # multiprocessing 相关
        self.calc_process = None
        self.result_queue = None
        self.monitor_task = None

        # 定时清理缓存（每5分钟）
        self.cleanup_timer = QTimer()
        self.cleanup_timer.timeout.connect(self.cleanupCache)
        
    def getHelpInfoWebUrl(self,optionType):
        if "equation" in optionType:
            return self.equation_url
        elif "boundaryCondition" in optionType:
            return self.boundary_url
        elif "initialCondition" in optionType:
            return self.initial_url
        elif "discreteFormat" in optionType:
            return self.discrete_url
        elif "solutionMethod" in optionType:
            return self.schrodinger_url
        elif "q2" in optionType:
            return self.q2_url
        else:
            return "https://unitarylab.com/guide/index.html"
        
    def get_version_info(self):
        return "1.0.0 (20251122)"
    
    def stopCalcByAlgorithm(self):
        self.is_stopped = True
        # 强制终止计算进程
        if self.calc_process is not None and self.calc_process.is_alive():
            try:
                self.calc_process.terminate()
                self.calc_process.join(timeout=3)
                if self.calc_process.is_alive():
                    self.calc_process.kill()
                    self.calc_process.join()
            except Exception as e:
                print(f"停止计算进程时出错: {e}")
            finally:
                self.calc_process = None
        
    def calcSuccessRate(self,calcacInfoList):
        """
        计算薛定谔化成功率
        """
        task = SuccessRateTask(calcacInfoList, self.onCalcSuccessRateInfo)
        self.thread_pool.start(task)

    def startCalcByAlgorithm(self, jsonList: list):
        """
        开启方程推导计算
        """  
        # 先停止之前的计算
        self.stopCalcByAlgorithm()
        
        self.is_stopped = False
        if not self.cleanup_timer.isActive:
            self.cleanup_timer.start(300000)  # 5分钟清理一此缓存
        
        # 立即给用户反馈
        self.onNormalCalcLogInfo(0, "Preparing to start calculation...")
        
        # 使用 QTimer 异步启动进程，避免阻塞 UI
        QTimer.singleShot(0, lambda: self._startProcessAsync(jsonList))
    
    def _startProcessAsync(self, jsonList: list):
        """
        异步启动计算进程（内部方法）
        """
        try:
            # 创建进程间通信队列
            self.result_queue = Queue()
            
            # 创建并启动计算进程
            self.calc_process = Process(
                target=algorithm_process_worker,
                args=(jsonList, self.result_queue)
            )
            self.calc_process.start()
            
            # 启动监听任务来接收进程结果
            self.monitor_task = QueueMonitorTask(
                self.result_queue,
                self.calc_process,
                self.onNormalCalcLogInfo,
                self.onResultImageCompleted,
                self.onCircuitImageCompleted,
                self.onPostMsgInfo
            )
            self.thread_pool.start(self.monitor_task)
        except Exception as e:
            print(f"启动计算进程时出错: {e}")
            

    def cleanupCache(self):       
        """清理过期临时文件"""
        self.mutex.lock()
        for path in list(self.temp_files):
            if os.path.exists(path):
                self.temp_files.remove(path)
        self.mutex.unlock()

    def onPostMsgInfo(self,msgType,msgInfo):
        """
        回调函数消息提示
        """
        self.signalPostMsgInfo.emit(msgType,msgInfo)

    def onResultImageCompleted(self, imageList, fig_save_pathList, fileList, error): 
        """
        回调函数处理计算结果图集
        """   
        if not error:
            self.mutex.lock()
            for imagePath in imageList:
                self.temp_files.add(imagePath)
            for filePath in fileList:
                self.temp_files.add(filePath)
            for fig_save_path in fig_save_pathList:
                self.temp_files.add(fig_save_path)
            self.mutex.unlock()
            self.signalResultImageList.emit(imageList, fig_save_pathList, fileList)
        else:
            self.signalCalcLogInfo.emit(0,error)      # 计算图集获取失败的原因

    def onCircuitImageCompleted(self, circuitPath, error):
        """
        回调函数处理量子电路图
        """
        if not error:
            self.mutex.lock()
            self.temp_files.add(circuitPath)
            self.mutex.unlock()
            self.signalCircuitImage.emit(circuitPath)
        else:
            self.signalCalcLogInfo.emit(0,error)      # 量子电路图获取失败的原因
    
    def onNormalCalcLogInfo(self,typeText,textInfo):
        """
        回调函数处理量子电路图
        """
        self.signalCalcLogInfo.emit(typeText,textInfo)

    def onCalcSuccessRateInfo(self,rateInfo,errorInfo):
        self.signalSuccessRateInfo.emit(rateInfo,errorInfo)

g_instance = MainDataProcess()

# 停止计算回调函数
def stop_callback():
    return g_instance.is_stopped

class AlgorithmTask(QObject, QRunnable):
    def __init__(self, calcJonsList, logCallback , imageCallBack, circuitCallBack, postMsgCallBack):
        QObject.__init__(self)      
        QRunnable.__init__(self) 
        self.calcJonsList = calcJonsList       
        self.logCallback = logCallback
        self.imageCallBack = imageCallBack
        self.circuitCallBack = circuitCallBack
        self.postMsgCallBack = postMsgCallBack
        set_log_callback(self.logCallback)
        set_stop_callback(stop_callback)
        info_device()

    def run(self, general=False):
        try:
            parser = JSONParser(self.calcJonsList)
            parameters = parser.parameters

            isLocal = False

            if parameters[0]['solutionMethod']['type'] == 'block':
                if parameters[0]['equation']['type'] not in ['heat', 'blackScholes']:
                    raise ValueError(ERROR_BLOCK_NOTSUPPORT)
                if ('f' in parameters[0]['equation']) or ('f(x)' in parameters[0]['equation']):
                    raise ValueError(ERROR_BLOCK_NOTSUPPORT)
            
            try:
                if general:
                    equation_name = 'general'
                else:
                    equation_name = parameters[0]["equation"]['type']

                module = importlib.import_module(f'testAlgorithm.{parameters[0]["solutionMethod"]["type"]}.equation')
                if hasattr(module, equation_name):
                    func = getattr(module, equation_name)
                else:
                    self.logCallback(0, WARNING_CUSTOM_ALGORITHM)
                    raise ImportError(WARNING_CUSTOM_ALGORITHM)
                isLocal = True
                check_stop_callback()

                for par in parameters:
                    nx, na = int(par['discreteFormat']['par_fix']['nx']), int(par['solutionMethod']['par_fix']['na'])
                    if nx + na > 40:
                        self.logCallback(1, ERROR_NX_NA_TOO_LARGE)
                        self.logCallback(1, f'nx={nx}, na={na}')
                        continue

                    if nx + na > 20:
                        self.logCallback(0, WARNING_NX_NA_TOO_LARGE)
                        self.logCallback(0, f'nx={nx}, na={na}')

                    self.logCallback(0, "=" *10 + f"  nx={par['discreteFormat']['par_fix']['nx']}, na={par['solutionMethod']['par_fix']['na']}  " + '=' *10)
                    file_path, fig_path, circuit_path = func(par)
                    self.imageCallBack(fig_path, file_path, "")
                self.circuitCallBack(circuit_path, "")
            except ImportError:
                isLocal = False
                if not isLocal:
                    # 加载插件
                    pluginModule = PluginManager()
                    try:
                        pluginModule.run_plugin(parameters[0]["equation"]['type'],self.calcJonsList,logCallback=self.logCallback,postMsgCallBack = self.postMsgCallBack,imageCallBack=self.imageCallBack,circuitCallBack = self.circuitCallBack)                      
                    except Exception as e:
                        print(f"加载插件失败: {e}")
                        if general:
                            raise ValueError(ERROR_CUSTOM_ALGORITHM)                       
                        self.logCallback(0, 'Failed to load custom algorithm, trying to use general algorithm')
                        try:
                            self.run(general=True)
                        except Exception:
                            raise ValueError(ERROR_CUSTOM_ALGORITHM)
        except Exception as e:
            # 计算被中止或发生错误
            err_list = str(e).split('###')
            for err in err_list:
                self.logCallback(1, err)


class SuccessRateTask(QObject,QRunnable):
    def __init__(self,calcJonsList,calcResultCallBack):
        QObject.__init__(self)      
        QRunnable.__init__(self) 
        self.calcJonsList = calcJonsList
        self.calcResultCallBack = calcResultCallBack

    def run(self):
        parser = JSONParser(self.calcJonsList)

        if parser.error:
            self.calcResultCallBack("", "@".join(parser.get_calcJonsList()))
            return

        prob = parser.get_success_rate()
        self.calcResultCallBack(prob, "") # 成功 error传空 成功率传入计算后的文本"计算失败，错误码0x12A334"


# 进程工作函数
def algorithm_process_worker(calcJonsList, result_queue):
    """
    在独立进程中执行算法计算
    """
    import time
    start_time = time.time()
    
    # 定义日志回调函数
    def log_callback(typeText, textInfo):
        try:
            result_queue.put(('log', (typeText, textInfo)))
        except Exception:
            pass
    
    # 立即发送进程启动消息
    try:
        result_queue.put(('log', (0, "Initializing calculation environment...")))
    except Exception:
        pass
    
    # 定义图像回调函数
    def image_callback(fig_path, fig_save_path,file_path, error):
        try:
            result_queue.put(('image', (fig_path, fig_save_path, file_path, error)))
        except Exception:
            pass
    
    # 定义电路图回调函数
    def circuit_callback(circuit_path, error):
        try:
            result_queue.put(('circuit', (circuit_path, error)))
        except Exception:
            pass
    
    # 定义消息回调函数
    def post_msg_callback(msgType, msgInfo):
        try:
            result_queue.put(('post_msg', (msgType, msgInfo)))
        except Exception:
            pass
    
    def stop_callback():
        return False
    
    # 调用函数求解方程
    def solve_equation(func, parameters):
        for par in parameters:
            nx, na = int(par['discreteFormat']['par_fix']['nx']), int(par['solutionMethod']['par_fix']['na'])
            if nx + na > 40:
                log_callback(1, ERROR_NX_NA_TOO_LARGE)
                log_callback(1, f'nx={nx}, na={na}')
                continue
            if nx + na > 20:
                log_callback(0, WARNING_NX_NA_TOO_LARGE)
                log_callback(0, f'nx={nx}, na={na}')
            log_callback(0, "=" *10 + f"  nx={par['discreteFormat']['par_fix']['nx']}, na={par['solutionMethod']['par_fix']['na']}  " + '=' *10)
            file_path, fig_path, fig_save_path, circuit_path = func(par)
            image_callback(fig_path, fig_save_path, file_path, "")
            circuit_callback(circuit_path, "")
    
    # 设置回调函数到算法模块
    try:
        set_log_callback(log_callback)
        set_stop_callback(stop_callback)
        info_device()
        
    except Exception as e:
        print(f"设置回调函数失败: {e}")      

    try:
        log_callback(0, "Start parsing JSON parameters...")
        parser = JSONParser(calcJonsList)
        parameters = parser.parameters

        isLocal = False

        if parameters[0]['solutionMethod']['type'] == 'block':
            # if parameters[0]['equation']['type'] not in ['heat', 'blackScholes']:
            #     raise ValueError(ERROR_BLOCK_NOTSUPPORT)
            # if ('f' in parameters[0]['equation']) or ('f(x)' in parameters[0]['equation']):
            #     raise ValueError(ERROR_BLOCK_NOTSUPPORT)
            pass
        
        try:
            equation_name = parameters[0]["equation"]['type']
            module = importlib.import_module(f'testAlgorithm.{parameters[0]["solutionMethod"]["type"]}.equation')
            if hasattr(module, equation_name):
                func = getattr(module, equation_name)
            else:
                log_callback(0, WARNING_CUSTOM_ALGORITHM)
                raise ImportError(WARNING_CUSTOM_ALGORITHM)
            isLocal = True
            solve_equation(func, parameters)

        except ImportError:
            isLocal = False
            if not isLocal:
                # 加载插件
                pluginModule = PluginManager()
                try:
                    pluginModule.run_plugin(
                        parameters[0]["equation"]['type'],
                        calcJonsList,
                        logCallback=log_callback,
                        postMsgCallBack=post_msg_callback,
                        imageCallBack=image_callback,
                        circuitCallBack=circuit_callback
                    )
                except Exception as e:
                    print(f"加载插件失败: {e}")
                    log_callback(0, 'Failed to load custom algorithm, trying to use general algorithm')
                    # 通用算法重试
                    equation_name = 'general'
                    module = importlib.import_module(f'testAlgorithm.{parameters[0]["solutionMethod"]["type"]}.equation')
                    func = getattr(module, equation_name)
                    solve_equation(func, parameters)
    except Exception as e:
        # 计算被中止或发生错误
        err_list = str(e).split('###')
        for err in err_list:
            log_callback(1, err)
    finally:
        try:           
            result_queue.put(('done', None))
        except Exception as e:
            print(f"发送完成信号失败: {e}")


# 队列监听任务
class QueueMonitorTask(QObject, QRunnable):
    """
    监听进程队列并发射信号
    """
    def __init__(self, result_queue, calc_process, logCallback, imageCallBack, circuitCallBack, postMsgCallBack):
        QObject.__init__(self)
        QRunnable.__init__(self)
        self.result_queue = result_queue
        self.calc_process = calc_process
        self.logCallback = logCallback
        self.imageCallBack = imageCallBack
        self.circuitCallBack = circuitCallBack
        self.postMsgCallBack = postMsgCallBack
    
    def run(self):
        """
        持续监听队列中的消息并触发相应的回调
        """
        try:
            while True:
                if not self.calc_process.is_alive() and self.result_queue.empty():
                    break
                
                try:
                    msg = self.result_queue.get(timeout=0.5)
                    
                    if msg is None:
                        continue
                    
                    msg_type, data = msg
                    
                    if msg_type == 'log':
                        typeText, textInfo = data
                        self.logCallback(typeText, textInfo)
                    elif msg_type == 'image':
                        fig_path, fig_save_path, file_path, error = data
                        self.imageCallBack(fig_path, fig_save_path, file_path, error)
                    elif msg_type == 'circuit':
                        circuit_path, error = data
                        self.circuitCallBack(circuit_path, error)
                    elif msg_type == 'post_msg':
                        msgType, msgInfo = data
                        self.postMsgCallBack(msgType, msgInfo)
                    elif msg_type == 'done':
                        break
                        
                except Exception as e:
                    if "Empty" not in str(type(e).__name__):
                        print(f"队列监听错误: {e}")
                    time.sleep(0.1)
                    
        except Exception as e:
            print(f"队列监听任务异常: {e}")
        finally:
            # 清空队列
            while not self.result_queue.empty():
                try:
                    self.result_queue.get_nowait()
                except Exception:
                    break

