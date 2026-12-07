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
import numpy as np


class PlatformInfo(QObject):
    updateComputerInfo = Signal(str, list, str)
    processInfo = Signal(int, str, int)  # 信息类型 0 常规消息 1 错误消息 2 已完成消息 3 结束,信息内容 ,步骤 1 2 3 4 等
    signalCircuitImage = Signal(str)   # 量子电路图
    signalResultImageList = Signal(list, list, list) # 计算结果绘制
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

    def threadStartCloudByParam(self, **kwargs):
        # 解析参数
        paramJsonList = []
        taskJson = []
        for key, value in kwargs.items():
            if key == "paramJsonList":
                paramJsonList = value
            elif key == "taskJson":
                taskJson = value
        self.processInfo.emit(0, self.tr("Start Generating quantum circuits"), 1)
        #001 解析左侧薛定谔化和方程相关的参数 
        # ....
        time.sleep(1)
        #002 生成量子线路
        qc = QuantumCircuit()

        q = QuantumRegister(6, 'q')

        qc.add_register(q)

        qc.rz(-2.9066794534497937, q[0])
        qc.rz(-1.4839766661273404, q[1])
        qc.rz(-1.5705745538049423, q[2])
        qc.rz(-3.1455558186565207, q[3])
        qc.rz(-4.713132564221517, q[4])
        qc.rz(1.565992712974548, q[5])
        qc.rx(5.632058019682876e-4, q[0])
        qc.rx(1.5702424049377441, q[1])
        qc.rx(1.571499649678366, q[2])
        qc.rx(1.571392957462686, q[3])
        qc.rx(2.0488007068634033, q[4])
        qc.rx(0.08503945171832986, q[5])
        qc.rz(0.8479691425985609, q[0])
        qc.rz(-1.5561884085284632, q[1])
        qc.rz(1.8398569504446307, q[2])
        qc.rz(3.2720602148706197, q[3])
        qc.rz(3.141056537628174, q[4])
        qc.rz(-1.4574421087848113, q[5])
        qc.cz(q[0], q[1])
        qc.cz(q[3], q[4])
        qc.rz(2.0608115461209833, q[0])
        qc.rz(-1.5859689682028775, q[1])
        qc.rz(-0.06699416398514302, q[3])
        qc.rz(-4.712829981423716, q[4])
        qc.rx(1.568679628614663, q[0])
        qc.rx(1.5729128490067732, q[1])
        qc.rx(0.020314993831873823, q[3])
        qc.rx(1.5714036560563471, q[4])
        qc.rz(0.9523214713767532, q[0])
        qc.rz(3.2124743387732795, q[1])
        qc.rz(-0.2292237433825126, q[3])
        qc.rz(4.711907892621199, q[4])
        qc.cz(q[1], q[2])
        qc.cz(q[4], q[5])
        qc.rz(-1.6399085220771592, q[1])
        qc.rz(-0.19720536090577068, q[2])
        qc.rz(-1.570399020094189, q[4])
        qc.rz(3.0377682694498622, q[5])
        qc.rx(1.4787333122204998, q[1])
        qc.rx(0.002836400321754249, q[2])
        qc.rx(1.5591249117596895, q[4])
        qc.rx(3.1208026387474717, q[5])
        qc.rz(3.0112046137617803, q[1])
        qc.rz(0.5234470988007816, q[2])
        qc.rz(3.5017269512238016, q[4])
        qc.rz(0.0090219393292017, q[5])
        qc.cz(q[0], q[1])
        qc.cz(q[3], q[4])
        qc.rz(0.6192028986394451, q[0])
        qc.rz(0.12670256918195388, q[1])
        qc.rz(0.22276254532702255, q[3])
        qc.rz(-1.9584682154536273, q[4])
        qc.rx(2.5806912017583232, q[0])
        qc.rx(2.778357423774293, q[1])
        qc.rx(1.596677148821134, q[3])
        qc.rx(2.070583666596941, q[4])
        qc.rz(-1.0936789108222227, q[0])
        qc.rz(1.5597005878701178, q[1])
        qc.rz(4.056599580257725e-4, q[3])
        qc.rz(1.5594606555025041, q[4])
        qc.cz(q[0], q[1])
        qc.rz(2.4336499040985036, q[0])
        qc.rz(-1.5590665951125202, q[1])
        qc.rx(1.5701321364761864, q[0])
        qc.rx(1.695794627754736, q[1])
        qc.rz(0.4465036563749467, q[0])
        qc.rz(0.2577406005900804, q[1])
        qc.cz(q[1], q[2])
        qc.rz(-4.966970548988964, q[1])
        qc.rz(-4.215556133179886, q[2])
        qc.rx(1.5724319129180073, q[1])
        qc.rx(8.361955518546402e-4, q[2])
        qc.rz(4.448081422512501, q[1])
        qc.rz(3.621020191409113, q[2])
        qc.cz(q[0], q[1])
        qc.rz(1.1158265707772776, q[0])
        qc.rz(-3.0018580288396843, q[1])
        qc.rx(1.5704608600330756, q[0])
        qc.rx(0.02622719203341283, q[1])
        qc.rz(-1.5698004077323167, q[0])
        qc.rz(3.2680791364583746, q[1])

        qc.measure_all()
        tempDir = tempfile.gettempdir()
        # 根据左侧薛定谔化和方程相关的参数命名
        circuit_fig_path = f'{tempDir}/heat_nx3_na3_R4_dt0.05_Nt1_full_r_s66_r5e4_cz9.png'
        fig = qc.draw(output='mpl', filename=circuit_fig_path,scale=0.6, fold=-1,style=dark_style)
        fig.set_facecolor('none')
        self.signalCircuitImage.emit(circuit_fig_path)
        self.processInfo.emit(2, self.tr("Finished generating quantum circuits"), 1)

        self.processInfo.emit(0, self.tr("Start compiling"), 2)
        time.sleep(1)
        #开始编译生成qasm
        qasm_str = dumps(qc)
        self.processInfo.emit(2, self.tr("Finished compiling"), 2)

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
        x, u_exact = compute_exact_solution(nx=3, Nt=1, dt=0.05)
        u = get_rescaled_result(corrected_result, na=3, nx=3, R=4, Nt=1, dt=0.05, prefix='100')
        tempDir = tempfile.gettempdir()
        # 根据左侧薛定谔化和方程相关的参数命名
        result_fig_path_black = f'{tempDir}/{computerType}_black.png'
        result_fig_path_white = f'{tempDir}/{computerType}_white.png'
        plot_solution_comparison(x, u,u_exact, result_fig_path_black)
        plot_solution_comparison(x, u,u_exact, result_fig_path_white, ref_color='white')
        self.signalResultImageList.emit([result_fig_path_black], [result_fig_path_white],[])
        #结束 回到参数界面
        self.processInfo.emit(3, "", 0)
        self.signalCalcLogInfo.emit(0,self.tr("calculation platform:Tianyan Quantum Computing Cloud Platform"))
        self.signalCalcLogInfo.emit(0,self.tr("machine:%1").replace("%1",machineName))
        self.signalCalcLogInfo.emit(0,self.tr("state:")+ self.tr("Finished calculation,please check"))
    def startCloudCalcByParam(self, **kwargs):
        t = threading.Thread(target=self.threadStartCloudByParam, kwargs=kwargs)
        t.start()


# ------------------------------------------------------------------------------------#
#   这些应该在对应的方程中调用，不同平台返回的结果组织格式还可能不一样，要考虑怎么封装，或者统一格式    #
# ------------------------------------------------------------------------------------#

def initialize_heat_simulation(nx=4, na=3, R=4, Nt=1, dt=0.005):
    """
    初始化空间和初始条件。
    nx: 空间量子比特数
    na: 动量量子比特数
    R: 动量截断范围
    Nt: 时间步数
    dt: 每一步的时间间隔
    """
    L = 2 ** nx + 1  # 空间总长度
    Nx = 2 ** nx  # 空间网格数
    dx = L / (Nx + 1)  # 空间步长
    x = np.arange(dx, L, step=dx)  # 空间坐标
    u0 = np.sin(np.pi * x / L)  # 初始温度分布
    a = L / np.pi ** 2  # 扩散系数
    gamma0 = a / dx ** 2  # 差分形式中的系数
    theta = -2 * gamma0 * dt  # 时间演化参数（可选）
    return u0, Nt, na, R, dx, L


# 计算用于归一化的模长
def compute_norm(u0, na, R):
    """
    计算初始态与动量衰减函数的模长乘积作为归一化因子。
    """
    dp = 2 * R * np.pi / 2 ** na  # 动量空间分辨率
    p = np.arange(- R * np.pi, R * np.pi, step=dp)  # 动量轴
    fp = np.exp(-np.abs(p))  # 动量方向的滤波函数
    norm = np.linalg.norm(u0) * np.linalg.norm(fp)
    return norm


# 计算解析解，用于对比
def compute_exact_solution(nx=4, Nt=1, dt=0.005, a=None):
    """
    计算解析解：热方程的解析表达式，用于对比量子结果。
    """
    L = 2 ** nx + 1
    Nx = 2 ** nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, step=dx)
    T = Nt * dt
    if a is None:
        a = L / np.pi ** 2
    num = a * np.pi ** 2 / L ** 2
    u_exact = np.sin(np.pi * x / L) * np.exp(-num * T)
    return x, u_exact


# 从真机测量结果中提取指定的子概率分布
def extract_quantum_result(corrected_result, na, nx, target_prefix='100'):
    """
    从测量结果中提取出以 target_prefix 为前缀的概率分布，并映射到空间点上。
    corrected_result: 从真机得到的字典型概率分布，例如 {'100001': 0.01, ...}
    na: 动量比特数量，对应前缀长度
    nx: 空间比特数量
    target_prefix: 指定的测量前缀（例如 '100' 表示第一个动量量子比特为1，其余为0）
    """
    assert len(target_prefix) == na, f"Expected prefix length {na}, got '{target_prefix}'"
    probs_filtered = {
        k[na:]: v for k, v in corrected_result.items() if k[:na] == target_prefix
    }
    u = np.array([
        probs_filtered.get(format(i, f'0{nx}b'), 0.0) for i in range(2 ** nx)
    ])
    return u


# 主函数：从测量结果计算 rescaled 的空间概率分布
def get_rescaled_result(corrected_result, na=3, nx=3, R=4, Nt=1, dt=0.05, prefix='100'):
    """
    计算归一化后的模拟结果，主要用于与解析解比较。
    """
    u0, Nt_, na_, R_, dx, L = initialize_heat_simulation(nx=nx, na=na, R=R, Nt=Nt, dt=dt)
    norm = compute_norm(u0, na, R)
    u = extract_quantum_result(corrected_result, na, nx, target_prefix=prefix)
    u_rescaled = np.sqrt(u) * norm  # 注意此处取了 sqrt，用于粗糙的从概率恢复幅度
    return u_rescaled


def plot_solution_comparison(x, u, u_exact, save_path="./exact_solution_v2.png", ref_color='black'):
    """
    绘制数值解和精确解的比较图并保存

    参数:
        x: x坐标数组
        u: 数值解数组
        u_exact: 精确解数组
        save_path: 图片保存路径，默认为"./exact_solution_v2.png"
    """
    plt.rcParams.update({
        "font.size": 18,  # 全局默认字体大小
        "axes.titlesize": 20,  # 标题字体大小
        "axes.labelsize": 18,  # 坐标轴标签字体大小
        "xtick.labelsize": 16,  # x轴刻度标签字体大小
        "ytick.labelsize": 16,  # y轴刻度标签字体大小
        "legend.fontsize": 16,  # 图例字体大小
    })

    fig = plt.figure()
    if ref_color == 'black':
        use_color = 'white'
    else:
        use_color = 'black'
    plt.rcParams.update({
        "text.color": use_color,  # 标题、坐标轴标签等
        "axes.labelcolor": use_color,  # 坐标轴标签
        "axes.edgecolor": use_color,  # 坐标轴边框
        "xtick.color": use_color,  # x轴刻度标签
        "ytick.color": use_color,  # y轴刻度标签
    })
    plt.plot(x, u,'o-', color='#00ffff',label='Quantum Sim')
    plt.plot(x, u_exact, 'x--',color='#ff00ff', label='Exact')
    plt.xlabel('x')
    plt.ylabel('u')
    legend = plt.legend()
    plt.grid(True)
    plt.title('Quantum Simulation vs Exact Solution')
    # 设置背景透明
    fig.patch.set_alpha(0.0)
    legend.get_frame().set_alpha(0.0)
    plt.savefig(save_path, bbox_inches='tight', pad_inches=0.1, dpi=300, transparent=True)
    plt.close()

