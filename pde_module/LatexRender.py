import tempfile
import os
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import rc, rcParams
from PySide6.QtCore import QObject, Signal, QRunnable, QThreadPool, QMutex, QTimer

rc('mathtext', fontset='cm')
rc('text', usetex=False)
# 设置更高的渲染质量
rc('savefig', dpi=300)
rc('figure', dpi=300)
# SVG相关设置
rc('svg', fonttype='path')  
rc('path', simplify=False) 
# Windows平台特定设置
if sys.platform == "win32":
    rcParams['figure.dpi'] = 600
    rcParams['savefig.dpi'] = 600  
    rcParams['font.family'] = 'sans-serif'
    rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']

class FormulaRenderer(QObject):
    formulaRendered = Signal(str, str, str)  # (imagePath, optionType,error)

    def __init__(self):
        super().__init__()
        self.thread_pool = QThreadPool()
        self.thread_pool.setMaxThreadCount(1)
        self.cache = {}  # 格式: {(latex, type): file_path}
        self.mutex = QMutex()
        self.temp_files = set()

    def render_formula(self, latex, typeInfo ,scale=1.0):
        """触发异步渲染"""
        cache_key = (latex, typeInfo)
        self.mutex.lock()
        cached_path = self.cache.get(cache_key)
        self.mutex.unlock()

        if cached_path and os.path.exists(cached_path):
            self.formulaRendered.emit(cached_path, typeInfo,"")
        else:
            task = RenderTask(latex, typeInfo ,scale, self._on_render_complete)
            self.thread_pool.start(task)

    def _on_render_complete(self, latex, optionType,file_path, error):
        """渲染完成回调"""
        if not error:
            cache_key = (latex, optionType)
            self.mutex.lock()
            self.cache[cache_key] = file_path
            self.temp_files.add(file_path)
            self.mutex.unlock()
            self.formulaRendered.emit(file_path, optionType,"")
        else:
            self.formulaRendered.emit("", optionType,error)

    def cleanup_cache(self):
        """清理过期临时文件"""
        self.mutex.lock()
        for path in list(self.temp_files):
            if not os.path.exists(path):
                self.temp_files.remove(path)
        self.mutex.unlock()

class RenderTask(QRunnable):
    def __init__(self, latex, optionType,scale, callback):
        super().__init__()
        self.latex = latex
        self.scale = scale
        self.optionType = optionType
        self.callback = callback

    def run(self):
        try:                               
            processed_latex = self.latex.strip()
            if processed_latex.startswith('$') and processed_latex.endswith('$'):
                processed_latex = processed_latex[1:-1]
            
            print(f"处理后的LaTeX: {processed_latex}")
            
            # 生成临时文件 - 使用SVG格式
            temp_file = tempfile.NamedTemporaryFile(suffix='.svg', delete=False)
            temp_file.close()  #
            file_path = temp_file.name


            TARGET_PIXEL_HEIGHT = 200
            BASE_DPI = 400
            DPI = int(BASE_DPI * max(1.0, float(self.scale)))

            fig_height_inches = 0.4
            
            fig_width_inches = 6
            FONT_SIZE_PT = 12  
            if sys.platform == "darwin":
                if "equation" in self.optionType:
                    FONT_SIZE_PT = 60 * self.scale  
                else:
                    FONT_SIZE_PT = 38 * self.scale  
            elif sys.platform == "win32":             
                if "equation" in self.optionType:
                    FONT_SIZE_PT = 35 * self.scale  
                else:
                    FONT_SIZE_PT = 23 * self.scale  
                
                DPI = int(BASE_DPI * 1.5 * max(1.0, float(self.scale)))  
            else:              
                if "equation" in self.optionType:
                    FONT_SIZE_PT = 33 * self.scale
                else:
                    FONT_SIZE_PT = 22 * self.scale

            # SVG格式下增加目标高度以提高质量
            TARGET_HEIGHT_PX = 48 if sys.platform != "win32" else 64 
            fig = plt.figure(figsize=(0.01, 0.01), dpi=DPI, facecolor='none')
            
            mathtext_latex = f"${processed_latex}$"
            
            text = fig.text(
                0.0,
                0.0,
                mathtext_latex,
                horizontalalignment='left',
                verticalalignment='bottom',
                fontsize=FONT_SIZE_PT,
                color='white',
                alpha=1.0  # 确保完全不透明
            )
                      
            fig.canvas.draw()
            renderer = fig.canvas.get_renderer()
            bbox = text.get_window_extent(renderer=renderer)
                       
            width_in = bbox.width / DPI
            height_in = bbox.height / DPI

            current_height_px = bbox.height
            scale_factor = (TARGET_HEIGHT_PX / current_height_px) if current_height_px > 0 else 1.0
            width_in *= scale_factor
            height_in *= scale_factor
                       
            fig.set_size_inches(width_in, height_in)
            fig.subplots_adjust(0, 0, 1, 1)

            plt.axis('off')

            # 保存为SVG格式，确保矢量质量和清晰度
            plt.savefig(
                file_path,
                format='svg',
                dpi=DPI,
                transparent=True,       # 设置背景透明
                bbox_inches='tight',    # 自动裁剪到内容边界
                pad_inches=0.0,         # 不留额外边距
                facecolor='none',       # 确保背景完全透明
                edgecolor='none',       # 无边框
                metadata={              # 添加元数据以优化SVG
                    'Date': None,
                    'Creator': 'UnitaryLab LaTeX Renderer'
                }
            )
            
            # 验证文件是否成功创建
            if os.path.exists(file_path) and os.path.getsize(file_path) > 0:               
                plt.close()
                self.callback(self.latex, self.optionType, file_path, "")                     
            else:
                plt.close()
                error_msg = f"文件创建失败或文件为空: {file_path}"
                print(f"错误: {error_msg}")
                self.callback(self.latex, self.optionType, "", error_msg)
                
        except Exception as e:
            import traceback
            error_msg = f"LaTeX 解析错误: {str(e)}\n详细错误:\n{traceback.format_exc()}"
            print(f"渲染异常: {error_msg}")
            self.callback(self.latex, self.optionType, "", error_msg)
        finally:          
            plt.close('all')