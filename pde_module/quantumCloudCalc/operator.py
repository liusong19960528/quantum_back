import numpy as np
from testAlgorithm.settings.parameterParser import initial_schro_fp
import matplotlib.pyplot as plt

# 计算用于归一化的模长
def compute_norm(u0, na, R):
    """
    计算初始态与动量衰减函数的模长乘积作为归一化因子。
    """
    dp = 2 * R * np.pi / 2 ** na  # 动量空间分辨率
    p = np.arange(- R * np.pi, R * np.pi, step=dp)  # 动量轴
    fp = initial_schro_fp(p)
    norm = np.linalg.norm(u0) * np.linalg.norm(fp)
    return norm


# 从真机测量结果中提取指定的子概率分布
def extract_quantum_result(corrected_result, na, nx):
    """
    从测量结果中提取出以 target_prefix 为前缀的概率分布，并映射到空间点上。
    corrected_result: 从真机得到的字典型概率分布，例如 {'100001': 0.01, ...}
    na: 动量比特数量，对应前缀长度
    nx: 空间比特数量
    target_prefix: 指定的测量前缀（例如 '100' 表示第一个动量量子比特为1，其余为0）
    """
    target_prefix = '1' + '0' * (na - 1)
    probs_filtered = {
        k[na:]: v for k, v in corrected_result.items() if k[:na] == target_prefix
    }
    u = np.array([
        probs_filtered.get(format(i, f'0{nx}b'), 0.0) for i in range(2 ** nx)
    ])
    return u


# 主函数：从测量结果计算 rescaled 的空间概率分布
def get_rescaled_result(corrected_result, u0, na=3, nx=3, R=4):
    """
    计算归一化后的模拟结果，主要用于与解析解比较。
    """
    norm = compute_norm(u0, na, R)
    u = extract_quantum_result(corrected_result, na, nx)
    u_rescaled = np.sqrt(u) * norm  # 注意此处取了 sqrt，用于粗糙的从概率恢复幅度
    return u_rescaled


def plot_solution_comparison(x, u, u_exact, save_path="./exact_solution_v2.png"):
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
    use_color = 'white'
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

