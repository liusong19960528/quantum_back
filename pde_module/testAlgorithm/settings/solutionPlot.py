import os, re, sys
import tempfile
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont
from svgutils.compose import Figure
import svgutils.transform as st
from lxml import etree
import matplotlib.ticker as mticker
from quantumCloudCalc.styleInfo import dark_style
from testAlgorithm.settings.basic import logCallback, check_stop_callback
from testAlgorithm.settings.info import *
import time

# 设定画图背景颜色
use_color = 'white'
font_num = 2
def set_plt_color(ref_color='black'):
    plt.rcParams.update({
        "font.family": 'Times New Roman',
        "font.size": 18 * font_num,           # 全局默认字体大小
        "axes.titlesize": 20 * font_num,      # 标题字体大小
        "axes.labelsize": 18 * font_num,      # 坐标轴标签字体大小
        "xtick.labelsize": 16 * font_num,     # x轴刻度标签字体大小
        "ytick.labelsize": 16 * font_num,     # y轴刻度标签字体大小
        "legend.fontsize": 16 * font_num,     # 图例字体大小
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

# 根据背景颜色绘制方程的解
def plot1d_ref_color(fig_path, name, x, u:list, u1:list, ylabel=['u'], split=False, xlabel='x', ref_color='black'):
    set_plt_color(ref_color)

    # 创建一个单图，根据实际数据调整子图数据
    n = len(u)
    if split:
        # u 与 u1 分开画在两张图上
        fig, ax = plt.subplots(2 * n, 1, figsize=(10 * font_num, 6 * 2 * n * font_num), dpi=300)
    else:
        fig, ax = plt.subplots(n, 1, figsize=(10 * font_num, 6 * n * font_num), dpi=300)  # 调整画布大小
    fig1, ax1 = plt.subplots(n, 1, figsize=(10 * font_num, 6 * n * font_num), dpi=300) # 误差图

    fig.patch.set_alpha(0.0)
    fig1.patch.set_alpha(0.0)

    check_stop_callback(plt)
    for i in range(n):
        if split:
            ax[2*i].scatter(x, u[i], color='#0057ff', marker='d', s=120, label='Schrodingerization')
            ax[2*i].set_ylabel(ylabel[i])
            # ax[2*i].set_title(f'Schrodingerization')
            ax[2*i+1].plot(x, u1[i], use_color, linestyle='--', label='Matrix operator')
            ax[2*i+1].set_ylabel(ylabel[i])
            # ax[2*i+1].set_title(f'Matrix operator')
            # 添加图例（自动适应位置）
            legend = ax[2*i].legend(bbox_to_anchor=(0.5, -0.2), loc='lower center', ncol=5)
            legend.get_frame().set_alpha(0.0)
            # 添加图例（自动适应位置）
            legend = ax[2*i+1].legend(bbox_to_anchor=(0.5, -0.2), loc='lower center', ncol=5)
            legend.get_frame().set_alpha(0.0)
        else:
            if n == 1:
                ax = [ax]
            ax[i].plot(x, u1[i], use_color, linestyle='--', label='Matrix operator')
            ax[i].scatter(x, u[i], color='#0057ff', marker='d', s=120 * font_num, label='Schrodingerization')
            ax[i].set_ylabel(ylabel[i])  
            # 添加图例（自动适应位置）
            legend = ax[i].legend(bbox_to_anchor=(0.5, -0.25), loc='lower center', ncol=5, facecolor='none', framealpha=0)

        if n == 1:
            ax1 = [ax1]
        ax1[i].plot(x,(u[i]-u1[i])/u1[i].max(), color = "#fbfbfc", label='Relative Error')
        ax1[i].set_ylabel(f'Relative Error') 
        legend = ax1[i].legend(bbox_to_anchor=(0.5, -0.25), loc='lower center', ncol=5, facecolor='none', framealpha=0)
        # 设置背景透明
        ax1[i].yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1, decimals=2))
        legend.get_frame().set_alpha(0.0)
        
            

    # 设置坐标轴和标题
    fig.supxlabel(xlabel)
    fig.suptitle(name)
    fig1.supxlabel(xlabel)
    fig1.suptitle('Relative Error $(u_{s}-u_{m}) / \\max|u_{m}|$')
    
    check_stop_callback(plt)
    fig.savefig(fig_path[0], bbox_inches='tight', pad_inches=0.1, dpi=300, transparent=True)
    fig1.savefig(fig_path[1], bbox_inches='tight', pad_inches=0.1, dpi=300, transparent=True)
    plt.close()

def plot2d_ref_color(fig_path, name, x, y, u:list, u1:list, ylabel=['u'], znum=1, ref_color='black'):
    set_plt_color(ref_color)
    # 创建一个单图，根据实际数据调整子图数据
    n = len(u)
    fig, ax = plt.subplots(n, 1, figsize=(10 * font_num, 6 * n * font_num), dpi=300, subplot_kw={'projection': '3d'})  # 调整画布大小
    fig1, ax1 = plt.subplots(n, 1, figsize=(10 * font_num, 6 * n * font_num), dpi=300, subplot_kw={'projection': '3d'})  # 调整画布大小
    fig2, ax2 = plt.subplots(n, 1, figsize=(10 * font_num, 6 * n * font_num), dpi=300)  # 调整画布大小
    # fig, ax = plt.subplots(2 * n, 1, figsize=(10, 10 * 2 * n), dpi=300)  # 调整画布大小
    if n == 1:
        ax = [ax]
        ax1 = [ax1]
        ax2 = [ax2]
    
    fig.patch.set_alpha(0.0)
    fig1.patch.set_alpha(0.0)
    fig2.patch.set_alpha(0.0)
    check_stop_callback(plt)
    X, Y = np.meshgrid(x, y)
    for i in range(n):
        ax[i].set_box_aspect([2, 2, znum])
        ax1[i].set_box_aspect([2, 2, znum])
        ax[i].plot_surface(X, Y, u[i], cmap='viridis')
        ax1[i].plot_surface(X, Y, u1[i], cmap='viridis')

        # 绘制误差热图
        error_2d = u[i] - u1[i]
        max_u = np.abs(u1[i].max())
        relative_error = error_2d/max_u
        im = ax2[i].pcolormesh(X, Y, relative_error, cmap='coolwarm', shading='gouraud')
        
        ax2[i].set_xlabel('x')  
        ax2[i].set_ylabel('y')  
        ax2[i].set_title(f'Relative Error $({ylabel[i]}{{s}} - {ylabel[i]}{{m}}) / \\max|{ylabel[i]}{{m}}|$')
        
        # 添加颜色条
        cbar = plt.colorbar(im, ax=ax2[i])
        cbar.set_label('Relative Error')
        cbar.ax.yaxis.set_tick_params(color=use_color)
        cbar.outline.set_color(use_color)
        cbar.formatter = mticker.PercentFormatter(xmax=1, decimals=2)  
        cbar.update_ticks()

        ax[i].set_xlabel('x')  
        ax[i].set_ylabel('y')  
        ax[i].set_zlabel(f'${ylabel[i]}$')  
        ax[i].set_title(f'Schrodingerization')
        ax1[i].set_xlabel('x')  
        ax1[i].set_ylabel('y')  
        ax1[i].set_zlabel(f'${ylabel[i]}$')  
        ax1[i].set_title(f'Matrix operator')
        ax[i].view_init(elev=30, azim=45)
        ax1[i].view_init(elev=30, azim=45)

    # 设置坐标轴和标题
    fig.suptitle(name)
    fig1.suptitle(name)
    fig2.suptitle(name)
    
    check_stop_callback(plt)
    fig.savefig(fig_path[0], bbox_inches='tight', pad_inches=0.1, dpi=300, transparent=True)
    fig1.savefig(fig_path[1], bbox_inches='tight', pad_inches=0.1, dpi=300, transparent=True)
    fig2.savefig(fig_path[2], bbox_inches='tight', pad_inches=0.1, dpi=300, transparent=True)
    plt.close()

# 绘制方程的解
def plot_save(name, x, u:list, u1:list, ylabel=['u'], split=False, xlabel='x'):
    logCallback(0, START_PLOT_SOLUTION)
    check_stop_callback()

    # 保存数据为csv
    tempDir = tempfile.gettempdir()
    filename = name.replace(' ', '_').replace('=', '_') + f'_{int(time.time()*1000)}'
    file_path = f'{tempDir}/{filename}.csv'
    new_ylabel = [f'{ylabel[i]}(ref)' for i in range(len(ylabel))]
    file_header = ','.join(ylabel)
    file_header += ','
    file_header += ','.join(new_ylabel)

    np.savetxt(file_path, np.column_stack((u + u1)), delimiter=",", header=file_header, comments='')

    # 开始画图

    # 绘制黑色背景图
    fig_path_black = [f'{tempDir}/{filename}_black.pdf', f'{tempDir}/{filename}_black_error.pdf']
    plot1d_ref_color(fig_path_black, name, x, u, u1, ylabel, split, xlabel, ref_color='black')

    # 绘制白色背景图
    fig_path_white = [f'{tempDir}/{filename}_white.pdf', f'{tempDir}/{filename}_white_error.pdf']
    plot1d_ref_color(fig_path_white, name, x, u, u1, ylabel, split, xlabel, ref_color='white')

    logCallback(0, COMPLETE)
    if not isinstance(file_path, list):
        file_path = [file_path]
    if not isinstance(fig_path_black, list):
        fig_path_black = [fig_path_black]
    if not isinstance(fig_path_white, list):
        fig_path_white = [fig_path_white]

    return file_path, fig_path_black, fig_path_white

def plot2d_save(name, x, y, u:list, u1:list, ylabel=['u']):
    logCallback(0, START_PLOT_SOLUTION)
    check_stop_callback()

    # 保存数据为csv
    tempDir = tempfile.gettempdir()
    filename = name.replace(' ', '_').replace('=', '_')
    file_path = f'{tempDir}/{filename}.csv'
    new_ylabel = [f'{ylabel[i]}(ref)' for i in range(len(ylabel))]
    file_header = ','.join(ylabel)
    file_header += ','
    file_header += ','.join(new_ylabel)

    np.savetxt(file_path, np.column_stack((u + u1)), delimiter=",", header=file_header, comments='')

    fig_path = f'{tempDir}/{filename}.pdf'

    # 创建一个单图，根据实际数据调整子图数据
    n = len(u)
    fig, ax = plt.subplots(2 * n, 1, figsize=(10, 6 * 2 * n), dpi=300, subplot_kw={'projection': '3d'})  # 调整画布大小
    # fig, ax = plt.subplots(2 * n, 1, figsize=(10, 10 * 2 * n), dpi=300)  # 调整画布大小

    fig.patch.set_alpha(0.0)
    check_stop_callback(plt)
    X, Y = np.meshgrid(x, y)
    for i in range(n):
        ax[2*i].set_box_aspect([2, 2, 1])
        ax[2*i+1].set_box_aspect([2, 2, 1])
        ax[2*i].plot_surface(X, Y, u[i], cmap='viridis')
        ax[2*i+1].plot_surface(X, Y, u1[i], cmap='viridis')

        ax[2*i].set_xlabel('x')  
        ax[2*i].set_ylabel('y')  
        ax[2*i].set_zlabel(ylabel[i])  
        ax[2*i].set_title(f'Schrodingerization')
        ax[2*i+1].set_xlabel('x')  
        ax[2*i+1].set_ylabel('y')  
        ax[2*i+1].set_zlabel(ylabel[i])  
        ax[2*i+1].set_title(f'Matrix operator')

    # 设置坐标轴和标题
    fig.suptitle(name)

    check_stop_callback(plt)
    plt.savefig(fig_path, bbox_inches='tight', pad_inches=0.1, dpi=300, transparent=True)
    plt.close()
    logCallback(0, COMPLETE)
    return file_path, fig_path

def new_plot2d_save(name, x, y, u:list, u1:list, ylabel=['u'], znum=1):
    logCallback(0, START_PLOT_SOLUTION)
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

    # 开始画图

    # 绘制黑色背景图
    fig_path_black = [f'{tempDir}/{filename}_black_0.pdf', f'{tempDir}/{filename}_black_1.pdf', f'{tempDir}/{filename}_black_2.pdf']
    plot2d_ref_color(fig_path_black, name, x, y, u, u1, ylabel, znum, ref_color='black')

    # 绘制白色背景图
    fig_path_white = [f'{tempDir}/{filename}_white_0.pdf', f'{tempDir}/{filename}_white_1.pdf', f'{tempDir}/{filename}_white_2.pdf']
    plot2d_ref_color(fig_path_white, name, x, y, u, u1, ylabel, znum, ref_color='white')

    logCallback(0, COMPLETE)

    if not isinstance(file_path, list):
        file_path = [file_path]
    if not isinstance(fig_path_black, list):
        fig_path_black = [fig_path_black]
    if not isinstance(fig_path_white, list):
        fig_path_white = [fig_path_white]

    return file_path, fig_path_black, fig_path_white

# 绘制量子线路
def plot_circuit(name, qc, H1=None, H2=None, figFormat='svg'):
    logCallback(0, START_PLOT_CIRCUIT)
    check_stop_callback()
    tempDir = tempfile.gettempdir()
    filename = name.replace(' ', '_').replace('=', '_')
    fig_path = f'{tempDir}/{filename}_circuit.{figFormat}'

    check_stop_callback()
    plt.rcParams.update({
        "font.size": 22 if sys.platform == "darwin" else 20,          
        "svg.fonttype": 'none',   
    })

    scale = 1.8 if sys.platform == "darwin" else 1.0 
    fig_infos = {'qc': {}}
    na = qc.qregs[-1].size
    gate_cnt = 0

    if H1 is not None:
        fig_infos['H1'] = {}
        H1 = H1.decompose(reps=10)
        H1.draw(output='mpl', filename=f'{tempDir}/{filename}_H1.{figFormat}', scale=scale, style=dark_style)
        cnt = H1.size()
        gate_cnt += cnt * (2**na - 1 + 2**(na-1))
        fig_infos['H1']['label'] = f'Circuit of U1=exp(itH1):\nGate count: {cnt}'
        fig_infos['H1']['path'] = f'{tempDir}/{filename}_H1.{figFormat}'

    if H2 is not None:
        fig_infos['H2'] = {}
        H2 = H2.decompose(reps=10)
        H2.draw(output='mpl', filename=f'{tempDir}/{filename}_H2.{figFormat}', scale=scale, style=dark_style)
        cnt = H2.size()
        gate_cnt += cnt
        fig_infos['H2']['label'] = f'Circuit of U2=exp(itH2):\nGate count: {cnt}'
        fig_infos['H2']['path'] = f'{tempDir}/{filename}_H2.{figFormat}'

    qc.decompose(gates_to_decompose=['c_U1']).draw(output='mpl', filename=f'{tempDir}/{filename}_all.{figFormat}', scale=scale, style=dark_style)
    if gate_cnt == 0:
        fig_infos['qc']['label'] = 'Classical implementation method:\n1 Hamiltonian gate'
    else:
        fig_infos['qc']['label'] = f'Lie-Trotter method:\nGate count of each time step: {gate_cnt}'
    fig_infos['qc']['path'] = f'{tempDir}/{filename}_all.{figFormat}'

    check_stop_callback()
    if figFormat == 'svg':
        merge_svgs(fig_infos, fig_path)
    else:
        merge_images(fig_infos, fig_path)
    logCallback(0, COMPLETE)
    return fig_path


def merge_images(image_infos, output_path):
    text_height = 24
    gap_height = 40
    height, width = (4 * text_height + gap_height) * len(image_infos) - gap_height, 0

    for key in image_infos:
        image = Image.open(image_infos[key]['path']).convert("RGBA")
        image_infos[key]['file'] = image
        image_infos[key]['height'] = image.height
        height += image.height
        width = max(width, image.width)

    new_image = Image.new('RGBA', (width, height), (0,0,0,0))
    draw = ImageDraw.Draw(new_image)

    try:
        font_path = "/Library/Fonts/Times New Roman.ttf"
        font = ImageFont.truetype(font_path, size=text_height)
    except Exception:
        try:
            font_path = "C:/Windows/Fonts/times.ttf"
            font = ImageFont.truetype(font_path, size=text_height)
        except Exception:
            font = ImageFont.load_default(size=text_height)

    y_offset = 0
    for key in ['H1', 'H2', 'qc']:
        if key not in image_infos:
            continue
        y_offset += text_height
        draw.text((text_height, y_offset), image_infos[key]['label'], font=font, fill="white")
        y_offset += text_height * 3
        new_image.paste(image_infos[key]['file'], (0, y_offset))
        y_offset += image_infos[key]['height'] + gap_height
        image_infos[key]['file'].close()

        if os.path.exists(image_infos[key]['path']):
            os.remove(image_infos[key]['path'])
        
    # 保存合并后的图像
    new_image.save(output_path, format='png', dpi=(1200, 1200))

def extract_dimension(dim_str):
    """提取带单位的尺寸值（如 "636pt" -> 636，保留单位用于后续拼接）"""
    if not dim_str:
        return 0.0, ""
    match = re.match(r'^(\d+\.?\d*)(\D+)$', dim_str.strip())
    if match:
        return float(match.group(1)), match.group(2)  # (数值, 单位)
    return 0.0, "pt"  # 默认单位为pt

def load_svg_utf8(svg_path):
    """以 utf-8 编码读取 SVG 文件，避免 GBK 编码错误"""
    # 1. 手动读取文件（强制 utf-8 编码，兼容含中文的 SVG）
    with open(svg_path, 'r', encoding='utf-8') as f:
        svg_content = f.read()  # 得到 SVG 内容字符串（utf-8 解码）
    
    # 2. 用 svgutils 解析字符串内容（替代 fromfile）
    return st.fromstring(svg_content)

def create_multiline_text(x, y, text, size=18, color="white", font="Times New Roman", line_gap=1):
    """
    创建多行文本（支持\n换行）
    参数：
        x: 起始x坐标
        y: 第一行的y坐标（基线位置）
        text: 带\n的文本
        size: 字号（pt）
        line_gap: 行间距（pt）
    返回：
        多行文本元素的列表（可直接添加到elements中）
    """
    lines = text.split('\n')  # 按\n拆分多行
    text_elements = []
    current_y = y  # 第一行的y坐标
    line_height = size + line_gap  # 每行总高度（字号+间距）
    
    for i, line in enumerate(lines):
        # 为每行创建一个TextElement，y坐标逐行增加
        line_elem = st.TextElement(
            x=x,
            y=current_y + i * line_height,  # 第i行的y坐标
            text=line,
            size=size,
            color=color,
            font=font
        )
        text_elements.append(line_elem)
    
    return text_elements

def modify_svg_header(input_path, output_path=None):
    if output_path is None:
        output_path = input_path

    """读取SVG文件，修改头部声明（XML声明、DOCTYPE、命名空间）"""
    # 1. 读取原始SVG内容
    with open(input_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # 2. 替换XML声明为标准格式（utf-8 + standalone=no）
    # 匹配原始XML声明（如 <?xml version='1.0' encoding='ASCII' standalone='yes'?>）
    xml_decl_pattern = r'<\?xml.*?\?>'
    standard_xml_decl = '<?xml version="1.0" encoding="utf-8" standalone="no"?>'
    content = re.sub(xml_decl_pattern, standard_xml_decl, content, count=1)
    
    # 3. 添加DOCTYPE声明（如果不存在）
    doctype = '<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">'
    if doctype not in content:
        # 找到<svg ...>标签的位置，在它前面插入DOCTYPE
        svg_start = content.find('<svg')
        if svg_start != -1:
            # 在<svg>标签前插入DOCTYPE（保留原换行）
            content = content[:svg_start] + doctype + '\n' + content[svg_start:]
    
    # 4. 补充svg根节点的命名空间（必须有 xmlns="http://www.w3.org/2000/svg"）
    if 'xmlns="http://www.w3.org/2000/svg"' not in content:
        # 匹配<svg ...>标签，添加xmlns属性
        svg_tag_pattern = r'<svg\s'
        # 在<svg 后添加命名空间（保留原属性）
        content = re.sub(svg_tag_pattern, '<svg xmlns="http://www.w3.org/2000/svg" ', content, count=1)
    
    # 5. 保存修改后的SVG
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)

def merge_svgs(image_infos, output_path):
    # 配置参数（与原逻辑一致）
    text_height = 24  # 文字大小（pt，与示例中size=18保持一致）
    gap_height = 40   # 图片间间隙（pt）
    elements = []     # 存储所有要拼接的元素（文字+SVG根元素）
    total_width = 300   # 总宽度（取最大SVG宽度）
    total_height = 0  # 总高度（累计文字+图片+间隙）
    unit = "pt"       # 单位（默认pt，与示例一致）

    # 第一步：加载所有SVG，获取尺寸并计算总宽高
    for key in image_infos:
        svg_path = image_infos[key]['path']
        # 加载SVG文件
        fig = load_svg_utf8(svg_path)
        root = fig.getroot()  # 获取根元素
        # 提取宽高数值和单位（如 "500pt" -> (500, "pt")）
        svg_w, svg_unit = extract_dimension(fig.width)
        svg_h, _ = extract_dimension(fig.height)
        # 统一单位（以第一个SVG的单位为准）
        if not unit:
            unit = svg_unit
        # 记录信息
        image_infos[key]['root'] = root
        image_infos[key]['width'] = svg_w
        image_infos[key]['height'] = svg_h
        # 更新最大宽度
        if svg_w > total_width:
            total_width = svg_w

    # 第二步：计算总高度（每个项目：文字高度 + SVG高度 + 间隙）
    item_count = len([k for k in ['H1', 'H2', 'qc'] if k in image_infos])
    total_height = (text_height + gap_height) * item_count  # 文字和间隙
    for key in image_infos:
        total_height += image_infos[key]['height']  # 累加所有SVG高度

    # 第三步：依次创建文字和SVG元素，设置位置并添加到elements列表
    y_offset = 0  # 垂直偏移量（控制元素位置）
    for key in ['H1', 'H2', 'qc']:
        if key not in image_infos:
            continue
        info = image_infos[key]
        root = info['root']
        svg_h = info['height']

        # 1. 创建文字元素（位置：x=20, y=y_offset+text_height，左对齐留边距）
        text = create_multiline_text(
            x=8,  # 左间距20pt
            y=y_offset + text_height,  # 文字基线位置（下移text_height避免顶部对齐）
            text=info['label'],
            size=text_height,  # 字号（pt）
            color="white",  # 文字颜色（示例用红色，可修改）
            font="Times New Roman"  # 字体
        )
        elements.extend(text)  # 添加文字到元素列表

        # 2. 调整SVG根元素位置（在文字下方，间距20pt）
        root.moveto(0, y_offset + text_height * len(text) + 20)  # x=0左对齐，y=文字下方20pt
        elements.append(root)  # 添加SVG到元素列表

        # 3. 更新y_offset（为下一个元素预留位置）
        y_offset += text_height + 20 + svg_h + gap_height  # 文字+间距+SVG高度+间隙

    # 第四步：用Figure组合所有元素（指定总宽高和单位）
    combined_fig = Figure(
        f"{total_width}{unit}",  # 总宽度（带单位）
        f"{total_height}{unit}",  # 总高度（带单位）
        *elements  # 传入所有元素（文字+SVG根元素）
    )

    # 第五步：保存拼接结果
    combined_fig.save(output_path)
    modify_svg_header(output_path)

    # 第六步：删除源文件（与原逻辑一致）
    for key in image_infos:
        svg_path = image_infos[key]['path']
        if os.path.exists(svg_path):
            os.remove(svg_path)


# 绘制量子线路
def plot_block_circuit(name, qc, figFormat='png'):
    logCallback(0, START_PLOT_CIRCUIT)
    check_stop_callback()
    tempDir = tempfile.gettempdir()
    filename = name.replace(' ', '_').replace('=', '_')
    fig_path = f'{tempDir}/{filename}_circuit.{figFormat}'

    check_stop_callback()
    plt.rcParams.update({
        "font.size": 22 if sys.platform == "darwin" else 20,          
        "svg.fonttype": 'none',    
    })

    scale = 1.8 if sys.platform == "darwin" else 1.0  
    fig_infos = {'qc': {}}

    # qc = qc.decompose(reps=2)
    cnt = qc.size()
    qc.draw(output='mpl', filename=f'{tempDir}/{filename}_ox.{figFormat}', scale=scale, style=dark_style)
    fig_infos['qc']['label'] = f'Block encoding of O_\eta:\nGate count: {cnt}'
    fig_infos['qc']['path'] = f'{tempDir}/{filename}_ox.{figFormat}'

    check_stop_callback()
    if figFormat == 'svg':
        merge_svgs(fig_infos, fig_path)
    else:
        merge_images(fig_infos, fig_path)
    logCallback(0, COMPLETE)
    return fig_path
