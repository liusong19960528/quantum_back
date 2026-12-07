import tempfile

from PySide6.QtCore import QObject, Signal
from cqlib import TianYanPlatform
import threading
from threading import Condition
import json,os,sys
import time
from .styleInfo import dark_style
from matplotlib import pyplot as plt
from qiskit.qasm2 import dumps
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from cqlib.utils import QasmToQcis
from cqlib.mapping import transpile_qcis
from .trotter import heat
from .operator import *
from testAlgorithm.newModule.json_parser import JSONParser
from qiskit.quantum_info import Statevector
import numpy as np


class PlatformInfo(QObject):
    updateComputerInfo = Signal(str, list, str)
    processInfo = Signal(int, str, int)  # 信息类型 0 常规消息 1 错误消息 2 已完成消息 3 结束,信息内容 ,步骤 1 2 3 4 等
    signalCircuitImage = Signal(str)   # 量子电路图
    signalResultImageList = Signal(list,list,list) # 计算结果绘制
    signalCalcLogInfo = Signal(int,str)

    def __init__(self, loginKey):
        super().__init__()
        self.loginKey = loginKey
        self.platform = None
        self.cond = Condition()
        self.initCloudJson = ''
        self.runningList = []
        self.thread1 = None
        self.thread2 = None
        self.errorInfo = ''

    def __del__(self):
        if self.thread1 is not None and self.thread1.is_alive():
            self.thread1.join()

        if self.thread2 is not None and self.thread2.is_alive():
            self.thread2.join()

    def get_resource_path(self,relative_path):
        """ 获取打包后的资源绝对路径 """
        if hasattr(sys, '_MEIPASS'):
            base_path = sys._MEIPASS  # 临时解压目录
        else:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)
    
    def threadGetComputerList(self):
        with self.cond:
            try:
                if self.platform is None:
                    self.platform = TianYanPlatform(login_key=self.loginKey)
                computer_list_data = self.platform.query_quantum_computer_list()
                for computer in computer_list_data:
                    if "running" in computer:
                        self.runningList.append(computer[3])  # 根据返回当前的computerCode的位置
            except Exception as e:
                self.platform = None
                self.errorInfo = str(e).replace("'", "")
            self.cond.notify()

    def getComputerList(self):
        self.thread1 = threading.Thread(target=self.threadGetComputerList)
        self.thread1.start()

    def threadGetComputerInfo(self):
        with self.cond:
            self.cond.wait()
            with open(self.get_resource_path('init/cloudIni.json'), 'r', encoding='utf-8') as file:
                paramJson = json.load(file)
                jsonStr = json.dumps(paramJson, ensure_ascii=False, indent=4)
                self.m_initCloudJson = jsonStr
        self.updateComputerInfo.emit(self.m_initCloudJson, self.runningList, self.errorInfo)

    def getInIComputerInfo(self):
        self.thread2 = threading.Thread(target=self.threadGetComputerInfo)
        self.thread2.start()

    def initCloudPlatformInfo(self):
        if self.thread1 is not None and self.thread1.is_alive():
            self.thread1.join()

        if self.thread2 is not None and self.thread2.is_alive():
            self.thread2.join()
        self.getInIComputerInfo()
        self.getComputerList()

    def getQasmCloudResult(self, taskJson, qasm_str):
        #提交量子计算平台
        self.processInfo.emit(0, self.tr("Submitting quantum computing platform"), 3)
        """解析提交平台任务相关的参数"""
        taskData = json.loads(taskJson)
        taskName = taskData["taskName"]  # 任务名称
        machineName = taskData["machineName"]
        count = taskData["count"]  # 重复实验次数
        circuitOptimization = taskData["circuitOptimization"]  # 线路优化
        computerType = taskData["computerType"]  # 设备标识
        isMapping = taskData["isMapping"]  # 是否映射
        self.platform.set_machine(computerType)

        qcis_str = QasmToQcis().convert_to_qcis(qasm_str)
        qcis_str = qcis_str.replace("3.141593", "3.1415926")

        # 检查 qcis电路映射后是否有效
        query_id_single = None
        if isMapping:
            before_mapping_check_res = self.platform.qcis_check_regular(qcis_str)
            print(f'映射前，有效检查的结果： {before_mapping_check_res}')
            # 建立虚拟电路与真实电路的映射
            circuit, initial_layout, swap_mapping, mapping_virtual_to_final = transpile_qcis(qcis_str,
                                                                                             self.platform)  #! 这里应该是编译
            qcis_after_mapping = circuit.qcis.upper()
            print(f'qcis 映射后的结果：{qcis_after_mapping}')
            # 检查 qcis电路映射后是否有效
            after_mapping_check_res = self.platform.qcis_check_regular(qcis_after_mapping)
            print(f'映射后，有效检查的结果： {after_mapping_check_res}')
            try:
                query_id_single = self.platform.submit_job(
                    circuit=qcis_after_mapping,
                    exp_name=taskName,
                    num_shots=count,
                )
            except Exception as e:
                self.processInfo.emit(1, self.tr("Submitting quantum computing platform Failed:%1").replace("%1",str(e)), 3)
                return
        else:
            try:
                query_id_single = self.platform.submit_job(
                    circuit=qcis_str,
                    exp_name=taskName,
                    num_shots=count,
                )
            except Exception as e:
                self.processInfo.emit(1, self.tr("Submitting quantum computing platform Failed:%1").replace("%1",str(e)), 3)
                return
        self.processInfo.emit(2, self.tr("Finished Submitting quantum computing platform"), 3)

        #等待计算结果反馈
        self.processInfo.emit(0, self.tr("Waiting for calculation results"), 4)
        try:
            exp_result = self.platform.query_experiment(query_id=query_id_single, max_wait_time=120, sleep_time=5)
            corrected_result = json.loads(exp_result[0]["probability"])  # 单次提交是0，批量提交应该遍历吧。
        except Exception as e:
            self.processInfo.emit(1, self.tr("Calculation failed,error Info:%1").replace("%1",str(e)), 4)
            return
        self.processInfo.emit(2, self.tr("Finished calculation,please check"), 4)
        return machineName, corrected_result, computerType


    def threadStartCloudByParam(self, **kwargs):
        # 解析参数
        paramJsonList = []
        taskJson = []
        for key, value in kwargs.items():
            if key == "paramJsonList":
                paramJsonList = value
            elif key == "taskJson":
                taskJson = value

        # 解析参数
        self.processInfo.emit(0, "Start parsing JSON parameters...", 2)
        parser = JSONParser(paramJsonList)
        parameters = parser.parameters
        
        for par in parameters:
            # 计算参考解并优化线路
            name, x, nx, na, R, u0, u1, oqc = heat(par)
            # unorm = compute_norm(u0, na, R)
            # u2 = Statevector(oqc).data
            # u2 = u2.reshape(2**na, 2**nx)
            # print(u2 * unorm)
            # print(u1)
            # raise ValueError("这是测试，直接输出量子线路结果验证是否正确!")

            # 展示线路图
            tempDir = tempfile.gettempdir()
            circuit_fig_path = f'{tempDir}/{name}_optimized.png'
            fig = oqc.draw(output='mpl', filename=circuit_fig_path,scale=0.6, fold=-1,style=dark_style)
            fig.set_facecolor('none')
            self.signalCircuitImage.emit(circuit_fig_path)
            self.processInfo.emit(2, self.tr("Finished generating quantum circuits"), 1)

            # 开始编译生成qasm
            self.processInfo.emit(0, self.tr("Start compiling"), 2)
            time.sleep(1)
            qasm_str = dumps(oqc)
            self.processInfo.emit(2, self.tr("Finished compiling"), 2)

            # 上传云端获取结果
            machineName, corrected_result, computerType = self.getQasmCloudResult(taskJson=taskJson, qasm_str=qasm_str)

            # 解析结果
            u = get_rescaled_result(corrected_result, u0, na=na, nx=nx, R=R)

            # 返回结果图
            result_fig_path = f'{tempDir}/{computerType}_{name}.png'
            plot_solution_comparison(x, u, u1, result_fig_path)
            self.signalResultImageList.emit([result_fig_path],[result_fig_path],[])
            #结束 回到参数界面
            self.processInfo.emit(3, "", 0)
            self.signalCalcLogInfo.emit(0,self.tr("calculation platform:Tianyan Quantum Computing Cloud Platform"))
            self.signalCalcLogInfo.emit(0,self.tr("machine:%1").replace("%1",machineName))
            self.signalCalcLogInfo.emit(0,self.tr("state:")+ self.tr("Finished calculation,please check"))
    def startCloudCalcByParam(self, **kwargs):
        t = threading.Thread(target=self.threadStartCloudByParam, kwargs=kwargs)
        t.start()

