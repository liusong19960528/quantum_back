from PySide6.QtWidgets import QWidget,QHBoxLayout,QApplication,QFileDialog
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtCore import Qt,QRect,Slot,QTranslator,QLocale,QMetaObject,Q_ARG,QPoint,Signal
from PySide6.QtGui import QPainter, QColor
from LatexRender import FormulaRenderer
from Dataprocess import g_instance
from authorization.mur_license_api import LicenseManager
import json
import shutil
import resources_rx
import os,sys
import webbrowser



class OperateWidget(QWidget):
    configLatexImage = Signal(str, str)
    setupFileChanged = Signal(str)  # 参数文件切换信号

    def __init__(self):
        super().__init__()
        self.setWindowTitle(self.tr('UnitaryLab'))
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowMinMaxButtonsHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.m_uiLayout: QHBoxLayout = QHBoxLayout(self)
        self.m_uiQuickWidget = QQuickWidget(self)
        self.m_uiQuickWidget.setSource("qrc:/qml/UI/main.qml")
        self.m_uiQuickWidget.setResizeMode(QQuickWidget.SizeRootObjectToView)
        self.m_uiQuickWidget.setClearColor(Qt.transparent)
        self.m_uiQuickWidget.rootContext().setContextProperty("OperateApi", self)
        # 注册 Quantum IDE 后端对象
        try:
            from QuantumIde.backend import Backend
            self.qide_backend = Backend()
            self.m_uiQuickWidget.rootContext().setContextProperty("backend", self.qide_backend)
        except Exception as e:
            print(f"Warning: Backend initialization failed: {e}")
            self.qide_backend = None
        self.m_renderer = FormulaRenderer()
        self.m_uiLayout.addWidget(self.m_uiQuickWidget)
        self.m_uiLayout.setContentsMargins(0,0, 0, 0)

        # 加载翻译文件 默认展示中文 后续根据系统语言设置环境
        system_locale = QLocale.system().name()    
        self.m_translator = QTranslator()
        try:          
            if not self.m_translator.load("pdeClient_zh_CN.qm" if system_locale == "zh_CN" else "pdeClient_en_US.qm", ":/ts/translations/"):
                raise FileNotFoundError("翻译文件未找到或加载失败")            
        except Exception  as e:   
            print(f"警告: 翻译功能不可用 ({e}),请按照READNE.md执行翻译命令")
            self.m_translator = None           
        QApplication.instance().installTranslator(self.m_translator) 

        self.m_reultImageList = []
        self.m_reultDataList = []	
        self.m_circutFilePath = ''	

        self.__init_latex = False
        self.__hamiltonian = None

        self.m_tianyanPlatform = None
        self.m_tianyanApiKey = ''
        self.m_guodunPlatform = None
        self.m_guodunApiKey = ''
        self.manager = None

        # 记录上一次的计算信息
        self.platform = ''
        self.taskJson = ''
        self.paramJsonList = ''

        # 初始化信号
        self.initConnect()

        #参数翻译信息
        self.paramTsInfo  = {}
        if system_locale == "zh_CN":
            self.tsType ="zh" 
            self.tsLanguage = "zh_CN"
        else:
            self.tsType ="en" 
            self.tsLanguage = "en_US"
        # 加载分组文件信息
        self.reload_group_info()
        # 加载默认参数
        self.param_read_file = self.get_config_dir('res') +'/setup-0.json'
        self.param_save_file = self.param_read_file
        if not os.path.exists(self.param_read_file):
            self.param_read_file = self.get_resource_path('res/setup-0.json')
        self.updateParameterOptions(self.param_read_file)

        self.isZN = system_locale == "zh_CN"
        self.judgeAuthorization("",self.isZN)

        # 高亮器句柄缓存
        self._qide_highlighters = {}

    def __del__(self):
        """
        析构函数程序退出时清理缓存
        """
        self.m_renderer.cleanup_cache() 
    @classmethod
    def cleanPluginInfo(self):
        try:
            from PySide6 import QComposer
            QComposer.cleanup()
        except Exception as e:
            print("No QComposer")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor(Qt.transparent))
        painter.setPen(Qt.NoPen)
        rect = QRect(1, 1, self.width() - 2, self.height() - 2)
        painter.drawRect(rect)
        return super().paintEvent(event)

    def initConnect(self):
        # 信号连接初始化
        self.m_renderer.formulaRendered.connect(self.updateLatexRender, Qt.QueuedConnection)
        g_instance.signalCalcLogInfo.connect(self.updateCalcTextInfo,Qt.QueuedConnection)
        g_instance.signalResultImageList.connect(self.updateResultImage,Qt.QueuedConnection)
        g_instance.signalCircuitImage.connect(self.updateCircuitInfo,Qt.QueuedConnection)
        g_instance.signalPostMsgInfo.connect(self.postMsgInfo,Qt.QueuedConnection)
        g_instance.signalSuccessRateInfo.connect(self.updateSuccessRateInfo,Qt.QueuedConnection)

    def getOptionListByType(self,typeInfo,allOptionList):
        # 获取当前的type的参数
        typeOptionList = []
        for option in allOptionList:                              
            optionObj = json.loads(option)
            if typeInfo in optionObj or typeInfo in optionObj['type']:
                typeOptionList.append(optionObj)              
        return typeOptionList
    
    def get_resource_path(self,relative_path):
        """ 获取打包后的资源绝对路径 """
        if hasattr(sys, '_MEIPASS'):
            base_path = sys._MEIPASS  # 临时解压目录
        else:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)
        
    def get_config_dir(self,filePath: str) -> str:
        if getattr(sys, 'frozen', False):
            if sys.platform == "win32":
                base_path = os.getenv('LOCALAPPDATA', os.path.expanduser("~"))
            elif sys.platform == "darwin":
                base_path = os.path.expanduser('~/Library/Application Support')
            else:
                base_path = os.getenv('XDG_CONFIG_HOME', os.path.expanduser("~/.config"))
                if not os.path.isdir(base_path):
                        base_path = os.path.expanduser("~")
            config_dir = os.path.join(base_path, 'UnitaryLab', filePath)
            os.makedirs(config_dir, exist_ok=True)
            return config_dir
        else:
            base_path = os.path.join(os.path.abspath("."), filePath)
            return base_path
    
    def reload_group_info(self):
        """
        重新加载分组信息文件，确保缓存是最新的
        """
        try:
            group_path = self.get_config_dir('res') + '/group.json'
            if not os.path.exists(group_path):
                group_path = self.get_resource_path('res/group.json')
            with open(group_path, 'r', encoding='utf-8') as f:
                self.groupInfo = json.load(f)          
        except Exception as e:
            print(f"Warning: failed to load group.json: {e}")
            self.groupInfo = {}  
          
#region  qml界面更新接口
    def postMsgInfo(self,msgType,msgInfo):
        root = self.m_uiQuickWidget.rootObject()
        QMetaObject.invokeMethod(
            root,
            "showMsg",
            Q_ARG("QVariant", msgType),
            Q_ARG("QVariant", msgInfo)       
        )

    def updateSuccessRateInfo(self,rateInfo,errorInfo):
        root = self.m_uiQuickWidget.rootObject()
        root.updateRateInfo(rateInfo,errorInfo)

    def showCloudCalcComputerInfo(self,iniJsonStr,runningList,error):
        root = self.m_uiQuickWidget.rootObject()
        if error != '':
            msgInfo = self.tr("get quantum machine failed,error msg '%1',please check API key").replace('%1',error)
            root.showMsg(2,msgInfo) 
            self.m_tianyanPlatform = None
            self.m_tianyanApiKey = '' 
            self.m_guodunPlatform = None
            self.m_guodunApiKey = ''
        root.setCurCloudRunningInfo(iniJsonStr,runningList)
        
    def showCloudCalcProcessMsg(self,msgType,msg,processStep):
        root = self.m_uiQuickWidget.rootObject()
        root.setProcessInfo(msgType,msg,processStep)

    def updateLatexRender(self,filePath,optionType,errorInfo):
        """
        通过FormulaRenderer类型多线程渲染后更新界面
        """
        root = self.m_uiQuickWidget.rootObject()
        QMetaObject.invokeMethod(
            root,
            "updateLatexRenderInfo",
            Q_ARG(str, filePath),
            Q_ARG(str, optionType),
            Q_ARG(str, errorInfo)
        )      
        if "config" in optionType:
            self.configLatexImage.emit(filePath,optionType)
        if self.__init_latex:
            self.m_renderer.render_formula(self.__hamiltonian,"hamiltonian")
            self.__init_latex = False

    def updateCalcTextInfo(self,textType: int,calcInfo: str):
        """
        计算标准输出信息更新到界面
        """
        tsCalcInfo = self.paramTsInfo.get(calcInfo,{}).get(self.tsType,calcInfo)
        root = self.m_uiQuickWidget.rootObject()
        QMetaObject.invokeMethod(
            root,
            "updateCalcInfoText",
            Q_ARG(int, textType),
            Q_ARG(str, tsCalcInfo)           
        )
        
    def updateCircuitInfo(self,filePath: str):
        """
        更新量子电路图
        """
        root = self.m_uiQuickWidget.rootObject()
        QMetaObject.invokeMethod(
            root,
            "updateCircuitUrl",
            Q_ARG(str, filePath)           
        )
        self.m_circutFilePath = filePath

    def updateResultImage(self, imageList:list, fig_save_pathList:list, fileList:list):
        """
        更新科学计算结果绘制图
        """
        root = self.m_uiQuickWidget.rootObject()
        QMetaObject.invokeMethod(
            root,
            "updateResultInfoImage",
            Q_ARG("QVariant", imageList)           
        )        
        self.m_reultImageList += fig_save_pathList
        self.m_reultDataList += fileList       

    def updateParameterOptions(self, filePath: str):
        """
        读取配置文件json
        """        
        paramJson = ""
        with open(filePath, 'r', encoding='utf-8') as file:
            paramJson = json.load(file)
        jsonStr = json.dumps(paramJson, ensure_ascii=False, indent=4)

        # 加载翻译信息      
        ts_path = self.get_resource_path('res/translation.json')
        with open(ts_path, 'r', encoding='utf-8') as file:
            self.paramTsInfo = json.load(file)

        # 更新界面
        root = self.m_uiQuickWidget.rootObject()
        QMetaObject.invokeMethod(
            root,
            "updateParameterOptions",
            Q_ARG(str, jsonStr),
            Q_ARG(str, self.tsType)
        )
#endregion

#region  提供给qml调用的外部接口

    # 常规参数及高级参数的配置
    @Slot(int)
    def configParamLevelInfo(self,index):
        if(index == 0):
            self.param_read_file = self.get_config_dir('res') +'/setup-0.json'
            self.param_save_file = self.param_read_file
            if not os.path.exists(self.param_read_file):
                self.param_read_file = self.get_resource_path('res/setup-0.json')           
        elif(index == 1):
            self.param_read_file = self.get_config_dir('res') +'/setup-1.json'
            self.param_save_file = self.param_read_file
            if not os.path.exists(self.param_read_file):
                self.param_read_file = self.get_resource_path('res/setup-1.json') 
        else:
            self.param_read_file = self.get_config_dir('res') +'/setup-2.json'
            self.param_save_file = self.param_read_file
            if not os.path.exists(self.param_read_file):
                self.param_read_file = self.get_resource_path('res/setup-2.json')
        
        # 重新加载分组信息，确保缓存是最新的
        self.reload_group_info()
        
        self.updateParameterOptions(self.param_read_file)
        
        # 通知 QML 当前参数文件已改变
        setup_file_name = os.path.basename(self.param_read_file)
        self.setupFileChanged.emit(setup_file_name)

    @Slot(int, result=str)
    def getGroupList(self, index: int):
        """
        根据参数等级索引(0/1/2)返回对应的分组列表(JSON字符串)
        """
        key = f"setup-{index}.json"
        try:
            groups = self.groupInfo.get(key, [])
            return json.dumps(groups, ensure_ascii=False)
        except Exception as e:
            print(f"getGroupList error: {e}")
            return json.dumps([], ensure_ascii=False)
    
    @Slot()
    def reloadGroupAndConfig(self):
        """
        重新加载分组信息和当前参数配置（供QML调用）
        """
        try:
            # 重新加载分组信息
            self.reload_group_info()
            # 重新加载当前参数配置
            self.updateParameterOptions(self.param_read_file)
            print("Group info and config reloaded successfully")
        except Exception as e:
            print(f"Error reloading group and config: {e}")
        
    @Slot(result=str)
    def getVersionInfo(self):
        return g_instance.get_version_info()

    @Slot(str,str,result=str)
    def getParamTsInfo(self,key,tsType):
        return self.paramTsInfo.get(key,{}).get(tsType,key)
    
    @Slot(result=str)
    def getCurrentLanguageType(self):
        return self.tsType
    
    @Slot(result=str)
    def getCurrentSetupFileName(self):
        """
        获取当前加载的参数文件名（如 setup-0.json）
        """
        try:
            if self.param_read_file:
                # 从完整路径中提取文件名
                return os.path.basename(self.param_read_file)
            return "setup-0.json"  # 默认返回
        except Exception as e:
            print(f"Error getting current setup file name: {e}")
            return "setup-0.json"
    
    @Slot(bool, result=str)
    def getGroupJsonPath(self,isSave):
        """
        获取 group.json 的保存路径（用于写入）
        """
        try:
            group_path = self.get_config_dir('res') + '/group.json'
            if isSave:
                return group_path
            if not os.path.exists(group_path):
                group_path = self.get_resource_path('res/group.json')
            return group_path
        except Exception as e:
            return self.get_resource_path('res/group.json')
    
    @Slot()
    def exitApp(self):
        if g_instance is not None:
            g_instance.stopCalcByAlgorithm()
        self.close()
        QApplication.quit()

    # 供 CodeEditor.qml 调用，完成后端语法高亮器绑定
    @Slot("QVariant")
    def registerCodeEditor(self, editor_obj):
        try:
            from PySide6.QtGui import QSyntaxHighlighter
            from PySide6.QtQml import QQmlProperty
            # 获取 QTextDocument
            qquick_doc = QQmlProperty.read(editor_obj, "textDocument")
            if qquick_doc is None:
                return
            # QQuickTextDocument -> QTextDocument
            try:
                text_doc = qquick_doc.textDocument()
            except Exception:
                text_doc = None
            if text_doc is None:
                return
            # 已经绑定则跳过
            if id(text_doc) in self._qide_highlighters:
                return
            # 绑定 Python 高亮器
            from QuantumIde.highlighter import PythonSyntaxHighlighter
            highlighter = PythonSyntaxHighlighter(text_doc)
            self._qide_highlighters[id(text_doc)] = highlighter
            # 确保本次文本立即重绘高亮
            try:
                text = QQmlProperty.read(editor_obj, "text")
                if isinstance(text, str):
                    # 触发一次文本更新以强制重算格式
                    QQmlProperty.write(editor_obj, "text", text + "\n")
                    QQmlProperty.write(editor_obj, "text", text)
            except Exception:
                pass
        except Exception as e:
            # 静默失败，避免影响主流程
            try:
                print(f"registerCodeEditor failed: {e}")
            except Exception:
                pass

    def center_window(self):
        """居中显示窗口"""
        screen = QApplication.primaryScreen().availableGeometry()
        window_geo = self.frameGeometry()
        window_geo.moveCenter(screen.center())
        self.move(window_geo.topLeft())

    @Slot()
    def minApp(self):
        self.showMinimized()

    @Slot(result=bool)
    def isWindowMaximized(self):
        """返回当前窗口是否最大化"""
        return self.windowState() == Qt.WindowMaximized

    def syncWindowStateToQml(self):
        """同步窗口状态到QML"""
        root = self.m_uiQuickWidget.rootObject()
        if root:
            is_maximized = self.windowState() == Qt.WindowMaximized
            root.setProperty("isWindMax", is_maximized)

    @Slot(bool)
    def maxApp(self,isMax):
        screen = QApplication.primaryScreen()
        available_geometry = screen.availableGeometry()
        screen_geometry = screen.geometry()  # 完整屏幕分辨率（不排除任务栏）
        
        # 判断是否为小分辨率，使用完整屏幕分辨率判断
        # 小分辨率：宽度<1920 或 高度<1080
        # 大分辨率：宽度>=1920 且 高度>=1080（包括1920x1080）
        is_small_resolution = screen_geometry.width() < 1920 or screen_geometry.height() < 1080
        
        if isMax:
            self.showMaximized()
        else:
            # 修复：允许小分辨率也还原窗口
            if is_small_resolution:
                # 小分辨率：还原到适合屏幕的大小（保持80%宽度，85%高度）
                resize_width = int(available_geometry.width() * 0.8)
                resize_height = int(available_geometry.height() * 0.85)
                # 确保最小尺寸
                min_width = min(resize_width, 1200)
                min_height = min(resize_height, 800)
                self.setWindowState(Qt.WindowNoState)
                self.showNormal()
                self.resize(min_width, min_height)
                # 居中显示
                self.center_window()
            else:
                # 大分辨率：允许还原到normal态
                self.setWindowState(Qt.WindowNoState)
                self.showNormal()

    @Slot(QPoint)
    def moveApp(self,pointInfo): 
        if self.windowState() == Qt.WindowMaximized :
            self.setWindowState(Qt.WindowNoState)
            screen = QApplication.primaryScreen()
            available_geometry = screen.availableGeometry()
            screen_geometry = screen.geometry()  # 完整屏幕分辨率（不排除任务栏）
            
            # 判断是否为小分辨率，使用完整屏幕分辨率判断
            # 小分辨率：宽度<1920 或 高度<1080
            # 大分辨率：宽度>=1920 且 高度>=1080（包括1920x1080）
            is_small_resolution = screen_geometry.width() < 1920 or screen_geometry.height() < 1080
            
            if is_small_resolution:
                # 小分辨率：设置适合屏幕的大小
                resize_width = int(available_geometry.width() * 0.8)
                resize_height = int(available_geometry.height() * 0.85)
                # 确保最小尺寸
                min_width = min(resize_width, 1200)
                min_height = min(resize_height, 800)
                self.resize(min_width, min_height)
            else:
                # 大分辨率：恢复到原来的大小
                resize_width = (
                    int(available_geometry.width() * 0.8)
                    if int(available_geometry.width() * 0.8) < 1920
                    else 1920
                )
                resize_height = (
                    int(available_geometry.height() * 0.85)
                    if int(available_geometry.height() * 0.85) < 1080
                    else 1080
                )
                self.resize(resize_width, resize_height)

            # 居中显示
            self.center_window()
            # 窗口居中后再根据鼠标拖动位置调整
            new_pos = self.pos() + pointInfo
            # 确保窗口不会移出屏幕
            screen_rect = screen.geometry()
            window_rect = self.frameGeometry()

            if new_pos.x() < screen_rect.left():
                new_pos.setX(screen_rect.left())
            elif new_pos.x() + window_rect.width() > screen_rect.right():
                new_pos.setX(screen_rect.right() - window_rect.width())

            if new_pos.y() < screen_rect.top():
                new_pos.setY(screen_rect.top())
            elif new_pos.y() + window_rect.height() > screen_rect.bottom():
                new_pos.setY(screen_rect.bottom() - window_rect.height())

            self.move(new_pos)
        else:
            self.move(self.pos() + pointInfo)

    @Slot(str, result=str)
    def getLastApiKeyInfo(self, platformType):
        if platformType == "gdlz_quantum":
            return self.m_guodunApiKey
        elif platformType == "tianyan_quantum":
            return self.m_tianyanApiKey

    @Slot(result=str)
    def getCloudInitInfo(self):
        filePath = self.get_resource_path('init/cloudIni.json')
        with open(filePath, 'r', encoding='utf-8') as file:
                paramJson = json.load(file)
                jsonStr = json.dumps(paramJson, ensure_ascii=False, indent=4)
                self.m_initCloudJson = jsonStr
        return self.m_initCloudJson
    #初始化公式图片
    @Slot(str,str,str)
    def initLatexRenderPng(self,latexStr,typeStr,hLatex):
        self.m_renderer.render_formula(latexStr,typeStr,1.0)
        self.__hamiltonian = hLatex
        self.__init_latex = True
    # 绘制公式图片
    @Slot(str,str,float)
    def getLatexRenderPng(self,latexStr: str, typeStr: str,scale: float):
        self.m_renderer.render_formula(latexStr,typeStr,scale)

    # 开始计算
    @Slot(list)
    def startCalcResult(self, jsonList):  
        self.m_reultImageList.clear()
        self.m_reultDataList.clear()   
        self.m_circutFilePath = ''  
        g_instance.startCalcByAlgorithm(jsonList)     

    # 上传文件
    @Slot(result=str)
    def openImageFile(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            self.tr('Please choose Parameter setting file'), # "选择参数配置文件"
            str("./"),
            "JSON Files (*.json)"
        )
        # 打开json文件
        self.updateParameterOptions(file_path)
        return file_path or ""
    
    # 保存equationObj到JSON文件
    @Slot(str)
    def saveEquationObjToJson(self, equationObjStr):
        try:
            # 解析传入的equationObj字符串
            equationObj = json.loads(equationObjStr)
            
            # 读取现有的JSON文件
            existing_data = {"data": []}
            if os.path.exists(self.param_save_file):
                try:
                    with open(self.param_save_file, 'r', encoding='utf-8') as f:
                        existing_data = json.load(f)
                except Exception:
                    # 如果文件损坏或不存在，使用默认结构
                    existing_data = {"data": []}
            
            # 查找equation类型的数据项
            equation_data_found = False
            for data_item in existing_data["data"]:
                if data_item.get("type") == "equation":
                    # 将新的equationObj添加到options数组中
                    if "options" not in data_item:
                        data_item["options"] = []
                    data_item["options"].append(equationObj)
                    equation_data_found = True
                    break
            
            # 如果没有找到equation类型的数据项，创建一个新的
            if not equation_data_found:
                equation_data = {
                    "type": "equation",
                    "options": [equationObj]
                }
                existing_data["data"].append(equation_data)
            
            # 确保solutionMethod类型存在（如果不存在则添加空的）
            solution_method_found = False
            for data_item in existing_data["data"]:
                if data_item.get("type") == "solutionMethod":
                    solution_method_found = True
                    break
            
            if not solution_method_found:
                solution_method_data = {
                    "type": "solutionMethod",
                    "options": []
                }
                existing_data["data"].append(solution_method_data)
            
            # 写入文件
            json_str = json.dumps(existing_data, ensure_ascii=False, indent=4)
            with open(self.param_save_file, "w", encoding="utf-8") as f:
                f.write(json_str)
                
            # 通知界面保存成功
            self.postMsgInfo(0, self.tr("Equation saved successfully"))
            
        except Exception as e:
            # 通知界面保存失败
            self.postMsgInfo(2, self.tr("Failed to save equation: %1").replace("%1", str(e)))

    # 处理来自文件管理器的executeApplyDirectly信号，添加自定义方程到当前配置
    @Slot(str)
    def addCustomEquationToConfig(self, parametersJsonStr):
        """
        将当前操作的parameters.json文件内容保持原始JSON格式添加到self.param_read_file的equation类型的options列表中，
        作为新增的方程并保存后重新加载此json
        """
        try:
            # 验证JSON格式是否正确
            parametersData = json.loads(parametersJsonStr)
            
            # 验证JSON结构是否符合要求的格式
            if not isinstance(parametersData, dict):
                self.postMsgInfo(2, self.tr("Invalid format: parameters.json must be a JSON object"))
                return
            
            # 验证必须包含 equation 字段
            if "equation" not in parametersData:
                self.postMsgInfo(2, self.tr("Invalid format: missing 'equation' field in parameters.json"))
                return
            
            # 验证 equation 必须是对象
            equation_obj = parametersData["equation"]
            if not isinstance(equation_obj, dict):
                self.postMsgInfo(2, self.tr("Invalid format: 'equation' must be an object"))
                return
            
            # 验证 equation 对象的必要字段
            required_fields = {
                "type": "string",
                "name": "string", 
                "latex": "string"
            }
            
            missing_fields = []
            invalid_types = []
            
            for field, expected_type in required_fields.items():
                if field not in equation_obj:
                    missing_fields.append(field)
                elif not equation_obj[field] or not isinstance(equation_obj[field], str) or not equation_obj[field].strip():
                    if field not in equation_obj:
                        missing_fields.append(field)
                    else:
                        invalid_types.append(f"{field} (expected non-empty string)")
            
            if missing_fields:
                missing_str = ", ".join(missing_fields)
                self.postMsgInfo(2, self.tr("Invalid format: equation missing required fields: %1").replace("%1", missing_str))
                return
                
            if invalid_types:
                invalid_str = ", ".join(invalid_types)
                self.postMsgInfo(2, self.tr("Invalid format: equation has invalid field types: %1").replace("%1", invalid_str))
                return
            
            # 验证可选字段的类型（如果存在）
            optional_fields = {
                "par_fix": list,
                "par_func": list,
                "description": str
            }
            
            for field, expected_type in optional_fields.items():
                if field in equation_obj and equation_obj[field] is not None and not isinstance(equation_obj[field], expected_type):
                    self.postMsgInfo(2, self.tr("Invalid format: equation field '%1' must be of type %2").replace("%1", field).replace("%2", expected_type.__name__))
                    return
            
            # 验证推荐的顶层字段（警告但不阻止）
            recommended_fields = {
                "boundaryCondition": list,
                "initialCondition": list, 
                "discreteFormat": list,
                "hamiltonian": list
            }
            
            missing_recommended = []
            invalid_recommended_types = []
            
            for field, expected_type in recommended_fields.items():
                if field not in parametersData:
                    missing_recommended.append(field)
                elif not isinstance(parametersData[field], expected_type):
                    invalid_recommended_types.append(f"{field} (expected {expected_type.__name__})")
            
            if missing_recommended:
                missing_rec_str = ", ".join(missing_recommended)
                self.postMsgInfo(1, self.tr("Warning: missing recommended fields: %1").replace("%1", missing_rec_str))
            
            if invalid_recommended_types:
                invalid_rec_str = ", ".join(invalid_recommended_types)
                self.postMsgInfo(2, self.tr("Invalid format: recommended fields have wrong types: %1").replace("%1", invalid_rec_str))
                return
            
            # 获取方程名称用于显示
            equation_name = equation_obj.get("name", "Custom Equation")
            new_equation_type = equation_obj.get("type", "")

            # 读取现有的JSON配置文件
            existing_data = {"data": []}
            if os.path.exists(self.param_save_file):
                try:
                    with open(self.param_save_file, 'r', encoding='utf-8') as f:
                        existing_data = json.load(f)
                except Exception:
                    # 如果文件损坏或不存在，使用默认结构
                    existing_data = {"data": []}
            else:
                try:
                    with open(self.param_read_file, 'r', encoding='utf-8') as f:
                        existing_data = json.load(f)
                except Exception:
                    # 如果文件损坏或不存在，使用默认结构
                    existing_data = {"data": []}
            # 查找equation类型的数据项，先删除相同类型的方程
            equation_data_found = False
            for data_item in existing_data["data"]:
                if data_item.get("type") == "equation":
                    # 确保options数组存在
                    if "options" not in data_item:
                        data_item["options"] = []

                    # 删除相同类型的方程
                    for i in range(len(data_item["options"]) - 1, -1, -1):  # 倒序遍历以便安全删除
                        option = data_item["options"][i]
                        if isinstance(option, dict) and "equation" in option:
                            existing_equation = option["equation"]
                            if (isinstance(existing_equation, dict) and
                                existing_equation.get("type") == new_equation_type):
                                del data_item["options"][i]

                    # 添加新的方程
                    data_item["options"].append(parametersData)
                    equation_data_found = True
                    break
            
            # 如果没有找到equation类型的数据项，创建一个新的
            if not equation_data_found:
                equation_data = {
                    "type": "equation",
                    "options": [parametersData]  # 直接使用原始数据
                }
                existing_data["data"].append(equation_data)
            
            # 确保solutionMethod类型存在（如果不存在则添加空的）
            solution_method_found = False
            for data_item in existing_data["data"]:
                if data_item.get("type") == "solutionMethod":
                    solution_method_found = True
                    break
            
            if not solution_method_found:
                solution_method_data = {
                    "type": "solutionMethod",
                    "options": []
                }
                existing_data["data"].append(solution_method_data)
            
            # 保存文件
            json_str = json.dumps(existing_data, ensure_ascii=False, indent=4)
            with open(self.param_save_file, "w", encoding="utf-8") as f:
                f.write(json_str)
            
            # 重新加载分组信息，确保缓存是最新的
            self.reload_group_info()
            
            # 重新加载JSON配置
            self.updateParameterOptions(self.param_save_file)
            
            # 通知界面操作成功
            self.postMsgInfo(0, self.tr("Custom equation '%1' added successfully").replace("%1", equation_name))
            
        except json.JSONDecodeError as e:
            # JSON解析错误
            self.postMsgInfo(2, self.tr("Invalid JSON format: %1").replace("%1", str(e)))
        except Exception as e:
            # 其他错误
            self.postMsgInfo(2, self.tr("Failed to add custom equation: %1").replace("%1", str(e)))

    # 保存参数
    @Slot(list)
    def saveOptionListInfo(self,optionList):
        # 1、 构建json参数文本
        jsonData = {
            "data":[
                {
                    "type":"equation",
                    "options":self.getOptionListByType("equation",optionList)
                },
                # 当前边界条件 初始条件 离散格式已经整合到方程里面
                # {
                #     "type":"boundaryCondition",
                #     "options":self.getOptionListByType("boundaryCondition",optionList)
                # },
                # {
                #     "type":"initialCondition",
                #     "options":self.getOptionListByType("initialCondition",optionList)
                # },
                # {
                #     "type":"discreteFormat",
                #     "options":self.getOptionListByType("discreteFormat",optionList)
                # },
                {
                    "type":"solutionMethod",
                    "options":self.getOptionListByType("solutionMethod",optionList)
                }
            ]
        }       
        json_str = json.dumps(jsonData, ensure_ascii=False, indent=4)
        with open(self.param_save_file, "w", encoding="utf-8") as f:
            f.write(json_str)
    
    # 另存为参数
    @Slot(list, result=bool)
    def saveAsOptionListInfo(self, optionList):
        # 弹出文件保存对话框
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            self.tr('Save Parameter File As'), # "另存参数文件"
            str("./"),
            "JSON Files (*.json)"
        )
        
        if not file_path:
            return False
            
        # 确保文件扩展名为.json
        if not file_path.endswith('.json'):
            file_path += '.json'
        
        try:
            # 1、 构建json参数文本
            jsonData = {
                "data":[
                    {
                        "type":"equation",
                        "options":self.getOptionListByType("equation",optionList)
                    },
                    {
                        "type":"solutionMethod",
                        "options":self.getOptionListByType("solutionMethod",optionList)
                    }
                ]
            }       
            json_str = json.dumps(jsonData, ensure_ascii=False, indent=4)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(json_str)
            return True
        except Exception as e:
            print(f"Save as error: {e}")
            return False

    @Slot(result=str)
    def getMacInfo(self):
        if self.manager is None:
            self.manager =  LicenseManager()
        return self.manager.get_machine_code()
    
    # 校验软件授权
    @Slot(str,bool,result=list)
    def judgeAuthorization(self,authorization,isZN):
        if self.manager is None:
            self.manager =  LicenseManager()
        filePath = self.get_config_dir('init') +'/clientInfo.json' 
        if authorization == "":
            '''
            读取配置文件 
            '''  
            license_valid = False         
            try:
                with open(filePath, 'r', encoding='utf-8') as file:
                        clientJson = json.load(file)
                        jsonStr = json.dumps(clientJson, ensure_ascii=False, indent=4)
                obj = json.loads(jsonStr)
                authorization_code = obj['authorization_code']  
                licenseInfo = self.manager.activate_license(authorization_code)          
                license_valid = licenseInfo["is_valid"]
            except FileNotFoundError:
                license_valid = False
            finally:
                license_valid = True
                root = self.m_uiQuickWidget.rootObject()
                root.judgeAuthorization(license_valid,isZN) 
            return     
        else:
            pass
        # 进行算法转换校验   
        try:   
            licenseInfo = self.manager.activate_license(authorization)
            if licenseInfo["is_valid"]:
                clientData = {
                    'authorization_code':authorization
                }
                json_str = json.dumps(clientData, ensure_ascii=False, indent=4)
                with open(filePath, "w", encoding="utf-8") as f:
                    f.write(json_str) 
        except Exception as e:
            self.postMsgInfo(1,"authorization failed："+str(e))    
        return [value for key,value in licenseInfo.items() if "is_valid" in key or "details" in key]
     
    # 中英切换
    @Slot(str)
    def switchLanguageInfo(self,languageType: str):
        self.tsLanguage = languageType
        if languageType == "fr_FR":       
            self.tsType = "fr"        
        elif languageType == "en_US":
            self.tsType = "en" 
        elif languageType == "zh_CN":
            self.tsType = "zh" 
       
        new_translator = QTranslator()
        if new_translator.load(f"pdeClient_{languageType}.qm", ":/ts/translations/"):
            QApplication.instance().removeTranslator(self.m_translator)
            QApplication.instance().installTranslator(new_translator)
            self.m_translator = new_translator 
        self.setWindowTitle(self.tr('UnitaryLab')) 

    # 计算成功率
    @Slot(list)
    def calcSchrodingerSuccessRate(self,jsonList):
        g_instance.calcSuccessRate(jsonList)

    # 打开量子电路
    @Slot()
    def openQuantumCircutClient(self):
        try:
            from PySide6 import QComposer
            from PySide6.QComposer import InternationalizationManager
            QComposer.run()
            i18n_manager = InternationalizationManager.instance()
            i18n_manager.setLanguage(self.tsLanguage)
        except ImportError:
            root = self.m_uiQuickWidget.rootObject()
            root.showMsg(2,"ERROR: No QComposer detected!")          

    # 打开机器学习
    @Slot()
    def openQuantumAiClient(self):
        try:
            from quantum_machineL import QuantumML
            plugin = QuantumML.get_plugin_instance()
            if not plugin.is_initialized():
                plugin.initialize("TestApp")
            plugin.set_language(self.tsLanguage)
            plugin.show()
            print("QuantumML 界面已显示")
        except Exception as e:
            print(f"显示QuantumML界面时出错: {e}")

    # 获取当前的量子计算机平台信息
    @Slot(str,str)
    def getCurComputerList(self,platformType,loginKey):
        if platformType == "gdlz_quantum" and self.m_guodunPlatform is None:
            from quantumCloudCalc.GuodunPlatformInfo import PlatformInfo as gundun
            self.m_guodunPlatform = gundun(loginKey=loginKey,platType=platformType)
            self.m_guodunApiKey = loginKey
            self.m_guodunPlatform.updateComputerInfo.connect(self.showCloudCalcComputerInfo)
            self.m_guodunPlatform.processInfo.connect(self.showCloudCalcProcessMsg,Qt.QueuedConnection)
            self.m_guodunPlatform.signalResultImageList.connect(self.updateResultImage,Qt.QueuedConnection)
            self.m_guodunPlatform.signalCalcLogInfo.connect(self.updateCalcTextInfo,Qt.QueuedConnection)
            self.m_guodunPlatform.signalCircuitImage.connect(self.updateCircuitInfo,Qt.QueuedConnection)
        elif platformType == "tianyan_quantum" and self.m_tianyanPlatform is None:
            from quantumCloudCalc.TianyanPlatformInfo import PlatformInfo
            self.m_tianyanPlatform = PlatformInfo(loginKey)
            self.m_tianyanApiKey = loginKey
            self.m_tianyanPlatform.updateComputerInfo.connect(self.showCloudCalcComputerInfo)
            self.m_tianyanPlatform.processInfo.connect(self.showCloudCalcProcessMsg,Qt.QueuedConnection)
            self.m_tianyanPlatform.signalResultImageList.connect(self.updateResultImage,Qt.QueuedConnection)
            self.m_tianyanPlatform.signalCalcLogInfo.connect(self.updateCalcTextInfo,Qt.QueuedConnection)
            self.m_tianyanPlatform.signalCircuitImage.connect(self.updateCircuitInfo,Qt.QueuedConnection)
        if platformType == "tianyan_quantum":
            self.m_tianyanPlatform.initCloudPlatformInfo()
        elif platformType == "gdlz_quantum":
            self.m_guodunPlatform.initCloudPlatformInfo()
    @Slot(str)
    def copyToClip(self,macCode):
        clipboard = QApplication.clipboard()
        clipboard.setText(macCode)

    @Slot(list,str,str)
    def uploadQuantumMachineByPlatform(self,paramJsonList,taskJson,platform):
        self.platform = platform
        self.paramJsonList = paramJsonList
        self.taskJson = taskJson
        if platform == "tianyan_quantum" and self.m_tianyanPlatform is not None:
            self.m_tianyanPlatform.startCloudCalcByParam(paramJsonList=paramJsonList,taskJson=taskJson)
        elif platform == "gdlz_quantum" and self.m_guodunPlatform is not None:
            self.m_guodunPlatform.startCloudCalcByParam(paramJsonList=paramJsonList,taskJson=taskJson)
    # 打开帮助文档
    @Slot(str)
    def openHelpInfoUrl(self,optionType):
        webbrowser.open_new_tab(g_instance.getHelpInfoWebUrl(optionType))

    # 重新上传平台进行计算       
    @Slot()
    def reUploadQuantumMachineByPlatform(self):
        if self.platform == "tianyan_quantum" and self.m_tianyanPlatform is not None:
            self.m_tianyanPlatform.startCloudCalcByParam(paramJsonList=self.paramJsonList,taskJson=self.taskJson)
        if self.platform == "gdlz_quantum" and self.m_guodunPlatform is not None:
            self.m_guodunPlatform.startCloudCalcByParam(paramJsonList=self.paramJsonList,taskJson=self.taskJson)

    # 终止计算
    @Slot()
    def stopCalculationEquation(self):
        if g_instance is not None:
            g_instance.stopCalcByAlgorithm()

    @Slot()
    def downLoadCircutInfo(self):   
        selected_dir = QFileDialog.getExistingDirectory(
                self,
                self.tr("select pic path"),  # 对话框标题
                ".",         # 默认起始目录（空字符串表示系统默认）
                QFileDialog.ShowDirsOnly  # 仅显示目录
            )
        shutil.copy(self.m_circutFilePath,selected_dir)
        self.postMsgInfo(0,self.tr("operate success"))

    # 删除自定义方程
    @Slot(str)
    def deleteCustomEquationFromConfig(self, equationType):
        """
        从配置文件中删除指定的自定义方程，并重新加载配置
        """
        try:
            # 读取现有的JSON配置文件
            existing_data = {"data": []}
            if os.path.exists(self.param_save_file):
                try:
                    with open(self.param_save_file, 'r', encoding='utf-8') as f:
                        existing_data = json.load(f)
                except Exception:
                    self.postMsgInfo(2, self.tr("Failed to read configuration file"))
                    return
            
            # 查找equation类型的数据项并删除指定的方程
            equation_found = False
            deleted_equation_name = ""
            
            for data_item in existing_data["data"]:
                if data_item.get("type") == "equation" and "options" in data_item:
                    # 遍历options列表，找到要删除的方程
                    original_length = len(data_item["options"])
                    for i in range(len(data_item["options"]) - 1, -1, -1):  # 倒序遍历以便安全删除
                        option = data_item["options"][i]
                        # 检查是否是要删除的方程类型
                        if isinstance(option, dict):
                            # 检查equation字段中的type
                            if ("equation" in option and 
                                isinstance(option["equation"], dict) and 
                                option["equation"].get("type") == equationType):
                                deleted_equation_name = option["equation"].get("name", "Unknown")
                                del data_item["options"][i]
                                equation_found = True
                            # 或者检查顶层的type字段（兼容旧格式）
                            elif option.get("type") == equationType:
                                deleted_equation_name = option.get("name", "Unknown")
                                del data_item["options"][i]
                                equation_found = True
                    
                    # 如果删除后options为空，保留空数组
                    if len(data_item["options"]) != original_length:
                        break
            
            if not equation_found:
                self.postMsgInfo(1, self.tr("Equation type '%1' not found in configuration").replace("%1", equationType))
                return
            
            # 保存更新后的配置文件
            json_str = json.dumps(existing_data, ensure_ascii=False, indent=4)
            with open(self.param_save_file, "w", encoding="utf-8") as f:
                f.write(json_str)
            
            # 重新加载分组信息，确保缓存是最新的
            self.reload_group_info()
            
            # 重新加载配置以更新界面
            self.updateParameterOptions(self.param_save_file)
            
            # 通知界面删除成功
            if deleted_equation_name:
                self.postMsgInfo(0, self.tr("Custom equation '%1' deleted successfully").replace("%1", deleted_equation_name))
            else:
                self.postMsgInfo(0, self.tr("Custom equation deleted successfully"))
            
        except Exception as e:
            # 通知界面删除失败
            self.postMsgInfo(2, self.tr("Failed to delete custom equation: %1").replace("%1", str(e)))

    # 下载图片
    @Slot(int)
    def downdResultPicInfo(self,index):
        if len(self.m_reultImageList) == 0 and len(self.m_reultDataList) == 0:
            root = self.m_uiQuickWidget.rootObject()
            root.showMsg(1,self.tr(f'No data, please start calculation')) 
            return
        
        selected_dir = QFileDialog.getExistingDirectory(
                self,
                self.tr("select pic path"),  # 对话框标题
                ".",         # 默认起始目录（空字符串表示系统默认）
                QFileDialog.ShowDirsOnly  # 仅显示目录
            )
        if selected_dir == '': return
       
        if 0 == index:
            for resultData in self.m_reultDataList:
                shutil.copy(resultData,selected_dir)
        elif 1 == index:            
            for resultImage in self.m_reultImageList:
                shutil.copy(resultImage,selected_dir)             
        else:
            for resultData in self.m_reultDataList:
                shutil.copy(resultData,selected_dir)
            for resultImage in self.m_reultImageList:
                shutil.copy(resultImage,selected_dir)  

        root = self.m_uiQuickWidget.rootObject()
        root.showMsg(0,self.tr(f'save successfull, please check in the filePath:%1').replace("%1",selected_dir))              
#endregion
