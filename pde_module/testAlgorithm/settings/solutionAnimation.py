import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import tempfile
import time
from testAlgorithm.settings.basic import logCallback, check_stop_callback
from testAlgorithm.settings.info import *

use_color = 'white'
def set_plt_color(ref_color='black'):
    plt.rcParams.update({
        "font.family": 'Times New Roman',
        "font.size": 18,           # 全局默认字体大小
        "axes.titlesize": 20,      # 标题字体大小
        "axes.labelsize": 18,      # 坐标轴标签字体大小
        "xtick.labelsize": 16,     # x轴刻度标签字体大小
        "ytick.labelsize": 16,     # y轴刻度标签字体大小
        "legend.fontsize": 16,     # 图例字体大小
        "savefig.transparent": True,  # 设置保存图像时背景透明
    })

    global use_color
    if ref_color == 'black':
        # 全局设置文字颜色为白色
        use_color = 'white'
    else:
        use_color = 'black'
        
    plt.rcParams.update({
        "text.color": use_color,       # 标题、坐标轴标签等
        "axes.labelcolor": use_color,  # 坐标轴标签
        "axes.edgecolor": use_color,   # 坐标轴边框
        "xtick.color": use_color,      # x轴刻度标签
        "ytick.color": use_color,      # y轴刻度标签
    })

def plot2d_animation(name, x, y, u:list, u1:list, ylabel=['u'], fps=5, interval=200):
    """
    创建三个大图，每个图包含n个子图(n,1排列)，分别展示u、u1和误差u-u1的动画
    
    参数:
        name: 动画名称
        x: x坐标数组
        y: y坐标数组
        u: 包含多个物理量的列表，每个元素是3D数组(time_steps, y_size, x_size)
        u1: 包含多个物理量的列表，每个元素是3D数组(time_steps, y_size, x_size)
        ylabel: 物理量标签列表
        fps: 帧率
        interval: 帧间隔(毫秒)
    
    返回:
        文件路径列表
    """
    logCallback(0, START_PLOT_ANIMATION)
    check_stop_callback()

    # 保存数据为csv
    tempDir = tempfile.gettempdir()
    filename = name.replace(' ', '_').replace('=', '_') + f'_{int(time.time()*1000)}'
    file_path = f'{tempDir}/{filename}.csv'
    new_ylabel = [f'{ylabel[i]}(ref)' for i in range(len(ylabel))]
    file_header = ','.join(ylabel)
    file_header += ','
    file_header += ','.join(new_ylabel)
    file_data = np.column_stack([u[i].flatten() for i in range(len(u))] + [u1[i].flatten() for i in range(len(u1))])

    np.savetxt(file_path, file_data, delimiter=",", header=file_header, comments='')

    # 开始创建动画
    plt.rcParams.update({
        "font.size": 18,           # 全局默认字体大小
    })
    
    # 绘制黑色背景图
    fig_path_black = [f'{tempDir}/{filename}_black_0.gif', f'{tempDir}/{filename}_black_1.gif', f'{tempDir}/{filename}_black_2.gif']
    plot2d_ref_color_animation(fig_path_black, name, x, y, u, u1, ylabel, ref_color='black')

    # 绘制白色背景图
    fig_path_white = [f'{tempDir}/{filename}_white_0.gif', f'{tempDir}/{filename}_white_1.gif', f'{tempDir}/{filename}_white_2.gif']
    plot2d_ref_color_animation(fig_path_white, name, x, y, u, u1, ylabel, ref_color='white')

    logCallback(0, COMPLETE)

    if not isinstance(file_path, list):
        file_path = [file_path]
    if not isinstance(fig_path_black, list):
        fig_path_black = [fig_path_black]
    if not isinstance(fig_path_white, list):
        fig_path_white = [fig_path_white]

    return file_path, fig_path_black, fig_path_white

def plot2d_ref_color_animation(figpath, name, x, y, u:list, u1:list, ylabel=['u'], fps=5, interval=200, ref_color='black'):
    check_stop_callback()
    set_plt_color(ref_color)

    n = len(u)  # 物理量数量
    
    # 确保所有数据具有相同的时间步数
    time_steps = min([min(u[i].shape[0], u1[i].shape[0]) for i in range(n)])
    
    # 准备数据
    u_data_list = [u[i][:time_steps] for i in range(n)]
    u1_data_list = [u1[i][:time_steps] for i in range(n)]
    error_data_list = [(u[i][:time_steps] - u1[i][:time_steps]) / np.abs(u1[i][:time_steps]).max() for i in range(n)]
    
    # 创建三个动画文件路径
    u_animation_path = figpath[0]
    u1_animation_path = figpath[1]
    error_animation_path = figpath[2]
    
    # 创建u的综合动画（n个子图，展示所有变量）
    create_multi_subplot_animation(
        u_data_list, x, y, u_animation_path, 
        zlabel_list=ylabel, 
        name=f'{name}',
        ylabel_list=ylabel,
        fps=fps, interval=interval,
        plot_type='surface'
    )
    
    # 创建u1的综合动画（n个子图，展示所有变量）
    create_multi_subplot_animation(
        u1_data_list, x, y, u1_animation_path, 
        zlabel_list=ylabel, 
        name=f'{name} - Matrix operator',
        ylabel_list=ylabel,
        fps=fps, interval=interval,
        plot_type='surface'
    )
    
    # 创建误差的综合动画（n个子图，展示所有误差热图）
    create_multi_subplot_animation(
        error_data_list, x, y, error_animation_path, 
        zlabel_list=[f'Error {label}' for label in ylabel], 
        name=f'{name} - Error',
        ylabel_list=ylabel,
        fps=fps, interval=interval,
        plot_type='heatmap'
    )

def create_multi_subplot_animation(data_list, x_coords, y_coords, output_path, zlabel_list=None, 
                                  name='', ylabel_list=None, fps=5, interval=200, plot_type='surface'):
    """
    创建包含多个子图的动画
    
    参数:
        data_list: 数据列表，每个元素是3D数组(time_steps, y_size, x_size)
        x_coords: x坐标数组
        y_coords: y坐标数组
        output_path: 输出GIF文件路径
        zlabel_list: z轴标签列表
        name: 动画名称
        ylabel_list: ylabel列表（用于子图标题）
        fps: 帧率
        interval: 帧间隔(毫秒)
        plot_type: 绘图类型，'surface'或'heatmap'
    """
    # 确保输出路径存在
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    n = len(data_list)  # 子图数量
    time_steps = data_list[0].shape[0]  # 时间步数
    
    # 创建网格
    X, Y = np.meshgrid(x_coords, y_coords)
    
    # 创建图形和子图
    fig_height = 6 * n  # 每个子图高度为6
    fig = plt.figure(figsize=(10, fig_height), dpi=100)
    # 设置图形背景为透明
    fig.patch.set_alpha(0.0)
    
    # 为每个子图创建坐标轴并初始化
    axs = []
    surfaces = []
    
    if plot_type == 'surface':
        # 对于3D表面图，计算每个数据的z轴范围
        z_limits = []
        for i in range(n):
            # 计算z轴范围
            z_values = []
            for t in range(min(5, time_steps)):
                z_values.extend([data_list[i][t].min(), data_list[i][t].max()])
            if time_steps > 5:
                for t in range(max(0, time_steps - 5), time_steps):
                    z_values.extend([data_list[i][t].min(), data_list[i][t].max()])
            
            # 设置z轴范围，并添加缓冲
            z_min = min(z_values)
            z_max = max(z_values)
            z_range = z_max - z_min
            z_buffer = z_range * 0.2 if z_range > 0 else 1.0
            fixed_z_min = z_min - z_buffer
            fixed_z_max = z_max + z_buffer
            z_limits.append((fixed_z_min, fixed_z_max))
        
        # 初始化子图和表面
        for i in range(n):
            ax = fig.add_subplot(n, 1, i + 1, projection='3d')
            axs.append(ax)
            # 设置子图背景为透明
            ax.patch.set_alpha(0.0)
            
            # 初始化表面图
            surf = ax.plot_surface(X, Y, data_list[i][0], cmap='viridis', alpha=0.8,
                                 vmin=z_limits[i][0], vmax=z_limits[i][1])
            surfaces.append(surf)
            
            # 设置坐标轴
            ax.set_xlabel('x')
            ax.set_ylabel('y')
            if zlabel_list:
                ax.set_zlabel(f"${zlabel_list[i]}$")
            ax.set_zlim(z_limits[i][0], z_limits[i][1])
            if ylabel_list:
                ax.set_title(f'${ylabel_list[i]}$')
            
            # 设置视角
            ax.view_init(elev=30, azim=45)
            
            # 添加颜色条
            cbar = fig.colorbar(surf, ax=ax, shrink=0.5, aspect=5)
            if zlabel_list:
                cbar.set_label(f"${zlabel_list[i]}$")
    
    elif plot_type == 'heatmap':
        # 对于热图，计算每个数据的颜色范围
        color_limits = []
        for i in range(n):
            all_data = data_list[i].flatten()
            max_val = np.max(np.abs(all_data))
            color_limits.append((-max_val, max_val))
        
        # 初始化子图和热图
        for i in range(n):
            ax = fig.add_subplot(n, 1, i + 1)
            axs.append(ax)
            # 设置子图背景为透明
            ax.patch.set_alpha(0.0)
            
            # 初始化热图
            im = ax.pcolormesh(X, Y, data_list[i][0], cmap='coolwarm', shading='gouraud',
                             vmin=color_limits[i][0], vmax=color_limits[i][1])
            surfaces.append(im)
            
            # 设置坐标轴
            ax.set_xlabel('x')
            ax.set_ylabel('y')
            if ylabel_list:
                ax.set_title(f'${ylabel_list[i]}$ Error')
            
            # 添加颜色条
            cbar = fig.colorbar(im, ax=ax)
            if zlabel_list:
                cbar.set_label(f"${zlabel_list[i]}$")
    
    # 设置全局标题
    fig.suptitle(name, fontsize=24)
    plt.tight_layout(rect=[0, 0, 1, 0.98])  # 调整布局，留出suptitle的空间
    
    # 动画更新函数
    def update(frame):
        artists = []
        
        for i in range(n):
            if plot_type == 'surface':
                # 更新表面图
                surfaces[i].remove()
                surf = axs[i].plot_surface(X, Y, data_list[i][frame], cmap='viridis', alpha=0.8,
                                         vmin=z_limits[i][0], vmax=z_limits[i][1])
                surfaces[i] = surf
                artists.append(surf)
                
                # 更新标题
                if ylabel_list:
                    axs[i].set_title(f'${ylabel_list[i]}$')
            
            elif plot_type == 'heatmap':
                # 更新热图
                surfaces[i].set_array(data_list[i][frame].ravel())
                artists.append(surfaces[i])
                
                # 更新标题
                if ylabel_list:
                    axs[i].set_title(f'${ylabel_list[i]}$ Error')
        
        return artists
    
    # 创建动画
    ani = animation.FuncAnimation(fig, update, frames=time_steps, 
                                 interval=interval, blit=True)
    
    # 保存GIF - 对于GIF，我们需要使用额外的参数来支持透明
    if output_path.endswith('.gif'):
        ani.save(output_path, writer='pillow', fps=fps, savefig_kwargs={'transparent': True})
    else:
        ani.save(output_path, savefig_kwargs={'transparent': True})
    
    # 关闭图形以释放内存
    plt.close(fig)
    
    print(f"已创建动画: {output_path}")