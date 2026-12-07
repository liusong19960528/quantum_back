pragma Singleton
import QtQuick
import QtCore

QtObject {
    id: languageManager

    // 当前语言：0=中文，1=English，2=Français
    property int currentLanguage: 1  // 默认英文

    // 语言改变信号
    signal languageChanged

    // 设置持久化
    property Settings languageSettings: Settings {
        category: "Language"
        property alias savedLanguage: languageManager.currentLanguage
    }

    // 设置语言（内部使用：0=中文，1=英文，2=法语）
    function setLanguage(lang) {
        if (lang !== currentLanguage) {
            currentLanguage = lang;
            languageSettings.savedLanguage = lang;  // 保存到设置
            languageChanged();
        }
    }

    // 设置语言（外部接口：接收标准语言代码）
    function setLanguageByCode(languageCode) {
        if (languageCode === "zh_CN") {
            setLanguage(0);
        } else if (languageCode === "en_US") {
            setLanguage(1);
        } else if (languageCode === "fr_FR") {
            setLanguage(2);
        } else {
            console.warn("Unknown language code:", languageCode);
        }
    }

    // 获取当前语言代码（返回标准格式）
    function getLanguageCode() {
        if (currentLanguage === 0)
            return "zh_CN";
        else if (currentLanguage === 1)
            return "en_US";
        else if (currentLanguage === 2)
            return "fr_FR";
        else
            return "en_US";  // 默认返回英文
    }

    // 初始化时从设置中加载语言
    Component.onCompleted:
    // Settings会自动恢复savedLanguage的值
    // 如果是第一次启动，currentLanguage保持默认值1（英文）
    {}

    // 获取语言名称
    function getLanguageName() {
        if (currentLanguage === 0)
            return "中文";
        else if (currentLanguage === 1)
            return "English";
        else if (currentLanguage === 2)
            return "Français";
        else
            return "English";
    }

    // 根据语言和操作系统确定字体
    property string fontFamily: {
        // 默认字体
        let defaultFont = Qt.platform.os === "windows" ? "Segoe UI" : (Qt.platform.os === "osx" ? "SF Pro Text" : "Noto Sans");
        // 中文字体
        let chineseFont = Qt.platform.os === "windows" ? "Microsoft YaHei, SimHei, SimSun" : (Qt.platform.os === "osx" ? "PingFang SC" : "Noto Sans CJK SC");

        if (currentLanguage === 0) {
            // 中文
            return chineseFont;
        } else {
            // 其他语言
            return defaultFont;
        }
    }

    // 翻译函数 - 根据当前语言返回对应文本
    function tr(zhText, enText, frText) {
        if (currentLanguage === 0)
            return zhText;
        else if (currentLanguage === 1)
            return enText;
        else if (currentLanguage === 2)
            return frText;
        else
            return enText;  // 默认返回英文
    }

    // 主窗口标题
    property var appTitle: tr("量子机器学习", "Quantum Machine Learning", "Apprentissage Automatique Quantique")
    property var unitarylabTitle: tr("UnitaryLab - 量子机器学习", "UnitaryLab - Quantum Machine Learning", "UnitaryLab - Apprentissage Automatique Quantique")

    // 菜单项
    property var fileMenu: tr("文件", "File", "Fichier")
    property var settingsMenu: tr("设置", "Settings", "Paramètres")
    property var helpMenu: tr("帮助", "Help", "Aide")

    // 文件菜单
    property var newTask: tr("新建任务", "New Task", "Nouvelle Tâche")
    property var saveAs: tr("另存为", "Save As", "Enregistrer sous")
    property var open: tr("打开", "Open", "Ouvrir")
    property var recentOpen: tr("最近打开", "Recent", "Récent")
    property var rename: tr("重命名", "Rename", "Renommer")
    property var noRecentTasks: tr("(无最近任务)", "(No Recent Tasks)", "(Aucune tâche récente)")
    property var helpDoc: tr("帮助文档", "Help Documentation", "Documentation d'aide")
    property var selectSaveLocation: tr("选择保存位置", "Select Save Location", "Sélectionner l'emplacement de sauvegarde")
    property var noActiveTask: tr("没有当前活动的任务", "No Active Task", "Aucune tâche active")

    // 设置页面
    property var settingsText: tr("设置", "Settings", "Paramètres")
    property var pythonInterpreter: tr("Python 解释器", "Python Interpreter", "Interpréteur Python")
    property var languageSwitch: tr("语言切换", "Language", "Langue")
    property var builtInPythonEnv: tr("内置python解释器环境", "Built-in Python Environment", "Environnement Python intégré")
    property var useFollowingInterpreter: tr("使用以下解释器：", "Use Following Interpreter:", "Utiliser l'interpréteur suivant:")
    property var pleaseInput: tr("请输入", "Please Input", "Veuillez saisir")
    property var cannotRecognizeInterpreter: tr("无法识别到本地解释器，请重新输入", "Cannot Recognize Local Interpreter, Please Re-enter", "Impossible de reconnaître l'interpréteur local, veuillez ressaisir")
    property var confirm: tr("确定", "OK", "OK")
    property var cancel: tr("取消", "Cancel", "Annuler")
    property var chinese: tr("中文", "Chinese", "Chinois")
    property var english: tr("English", "English", "Anglais")
    property var french: tr("Français", "French", "Français")

    // 标签页
    property var template: tr("模板", "Template", "Modèle")
    property var custom: tr("自定义", "Custom", "Personnalisé")
    property var file: tr("文件", "File", "Fichier")

    // 参数配置
    property var networkType: tr("网络类型", "Network Type", "Type de réseau")
    property var formulaType: tr("公式类型", "Formula Type", "Type de formule")
    property var trainingNetworkParams: tr("训练-网络参数", "Training-Network Parameters", "Entraînement-Paramètres du réseau")
    property var inferenceConfigParams: tr("推理-配置参数", "Inference-Config Parameters", "Inférence-Paramètres de configuration")
    property var moduleArea: tr("模块区", "Module Area", "Zone de modules")

    // 数据集配置
    property var datasetConfig: tr("数据集配置", "Dataset Config", "Configuration du jeu de données")
    property var trainSamples: tr("训练样本数", "Training Samples", "Échantillons d'entraînement")
    property var testSamples: tr("测试样本数", "Test Samples", "Échantillons de test")
    property var discretizationPoints: tr("函数离散化点数", "Discretization Points", "Points de discrétisation")
    property var trainSamplingPoints: tr("训练采样点数", "Training Sampling Points", "Points d'échantillonnage d'entraînement")
    property var testSamplingPoints: tr("测试采样点数", "Test Sampling Points", "Points d'échantillonnage de test")
    property var uploadDataset: tr("上传数据集", "Upload Dataset (NPZ)", "Téléverser le jeu de données (NPZ)")

    // 新增：模式切换标签
    property var presetOption: tr("生成", "Generate", "Générer")
    property var uploadOption: tr("上传", "Upload", "Téléverser")
    property var generateDataset: tr("生成数据集", "Generate Dataset", "Générer le jeu de données")
    property var usePresetParams: tr("使用预设", "Use Preset", "Utiliser le préréglage")

    // 输入层
    property var inputLayer: tr("输入层", "Input Layer", "Couche d'entrée")
    property var branchInputSize: tr("分支网络输入大小", "Branch Input Size", "Taille d'entrée de branche")
    property var trunkInputSize: tr("主干网络输入大小", "Trunk Input Size", "Taille d'entrée du tronc")

    // 量子层
    property var quantumLayer: tr("量子层", "Quantum Layer", "Couche quantique")
    property var nQubits: tr("量子比特数", "Qubits", "Qubits")
    property var initCoff: tr("初始频率", "Initial Coefficient", "Coefficient initial")
    property var useTF: tr("训练变频技术", "Use Trainable Frequency", "Utiliser des fréquences entraînables")
    property var scale: tr("输出值域", "Output Scale", "Domaine de sortie")

    // 神经网络
    property var nnLayer: tr("神经网络模块", "Neural Network Module", "Module de réseau neuronal")
    property var nBranchLayers: tr("分支网络层数", "Branch Network Layers", "Couches de réseau de branche")
    property var nTrunkLayers: tr("主干网络层数", "Trunk Network Layers", "Couches de réseau de tronc")
    property var nHiddenLayers: tr("隐藏层数", "Hidden Layers", "Couches cachées")

    // 训练配置
    property var trainingConfig: tr("训练配置", "Training Config", "Configuration d'entraînement")
    property var batchSize: tr("批次大小", "Batch Size", "Taille de lot")
    property var learningRate: tr("学习率", "Learning Rate", "Taux d'apprentissage")
    property var epochs: tr("训练轮数", "Epochs", "Époques")

    // 公式参数
    property var formulaParams: tr("公式参数", "Formula Parameters", "Paramètres de formule")
    property var advectionVelocity: tr("对流速度(a)", "Advection Velocity (a)", "Vitesse d'advection (a)")
    property var diffusionCoefficient: tr("扩散系数(a)", "Diffusion Coefficient (a)", "Coefficient de diffusion (a)")

    // 推理条件
    property var testConfig: tr("推理条件", "Test Config", "Configuration de test")
    property var testFunction: tr("初始条件", "Test Function", "Fonction de test")

    // 自定义模块
    property var input: tr("Input", "Input", "Entrée")
    property var embeddingTemplates: tr("Embedding templates", "Embedding Templates", "Modèles d'embedding")
    property var layerTemplates: tr("Layer templates", "Layer Templates", "Modèles de couches")
    property var measurement: tr("Measurement", "Measurement", "Mesure")

    // 参数提示文本
    property var diffusionCoefficientTip: tr("扩散系数控制热量或物质的扩散速度。值越大，扩散越快。", "The diffusion coefficient controls the rate of heat or mass diffusion. A larger value means faster diffusion.", "Le coefficient de diffusion contrôle le taux de diffusion thermique ou massique. Une valeur plus grande signifie une diffusion plus rapide.")
    property var advectionVelocityTip: tr("对流速度控制物质的传输速度。正值表示向右传输，负值表示向左传输。", "Advection velocity controls the transport speed. Positive values indicate rightward transport, negative values indicate leftward transport.", "La vitesse d'advection contrôle la vitesse de transport. Les valeurs positives indiquent un transport vers la droite, les valeurs négatives vers la gauche.")
    property var branchInputSizeTip: tr("分支网络的输入维度，通常等于函数离散化点数，用于编码初始条件或边界条件。", "The input dimension of the branch network, usually equal to the number of discretization points, used to encode initial or boundary conditions.", "La dimension d'entrée du réseau de branche, généralement égale au nombre de points de discrétisation, utilisée pour encoder les conditions initiales ou limites.")
    property var trunkInputSizeTip: tr("主干网络的输入维度，通常为空间维度(1D/2D)加时间维度，用于编码求解位置。", "The input dimension of the trunk network, usually spatial dimensions (1D/2D) plus time dimension, used to encode solution locations.", "La dimension d'entrée du réseau de tronc, généralement dimensions spatiales (1D/2D) plus dimension temporelle, utilisée pour encoder les emplacements de solution.")
    property var initCoffTip: tr("初始编码系数控制量子特征映射的频率。较小的值（如0.001）适合平滑函数，较大的值适合振荡函数。", "Initial encoding coefficient controls the frequency of quantum feature maps. Smaller values (e.g., 0.001) suit smooth functions, larger values suit oscillatory functions.", "Le coefficient d'encodage initial contrôle la fréquence des cartes de caractéristiques quantiques. Les petites valeurs (par ex. 0.001) conviennent aux fonctions lisses, les grandes valeurs aux fonctions oscillatoires.")
    property var useTFTip: tr("训练变频技术允许在训练过程中自适应调整编码频率，提升模型的表达能力和收敛速度。", "Trainable frequency technique allows adaptive adjustment of encoding frequencies during training, improving model expressiveness and convergence speed.", "La technique de fréquence entraînable permet un ajustement adaptatif des fréquences d'encodage pendant l'entraînement, améliorant l'expressivité du modèle et la vitesse de convergence.")
    property var scaleTip: tr("输出值域控制量子神经网络输出的缩放范围，应根据目标函数的值域范围进行调整。", "Output scale factor controls the scaling range of quantum neural network outputs, should be adjusted according to the value range of the target function.", "Le facteur d'échelle de sortie contrôle la plage de mise à l'échelle des sorties du réseau neuronal quantique, doit être ajusté selon la plage de valeurs de la fonction cible.")

    // 公式类型
    property var antiderivativeOperator: tr("Antiderivative operator", "Antiderivative Operator", "Opérateur antidérivé")
    property var diffusionReaction: tr("Diffusion-reaction (D-R) System", "Diffusion-Reaction (D-R) System", "Système diffusion-réaction (D-R)")
    property var homogeneousODE: tr("Homogeneous ODE", "Homogeneous ODE", "EDO homogène")
    property var nonlinearODE: tr("Nonlinear ODE", "Nonlinear ODE", "EDO non linéaire")
    property var advection: tr("Advection", "Advection", "Advection")
    property var burgers: tr("Burgers", "Burgers", "Burgers")
    property var heat: tr("Heat", "Heat", "Chaleur")

    // 按钮
    property var train: tr("训练", "Train", "Entraîner")
    property var inference: tr("推理", "Inference", "Inférence")
    property var viewCircuit: tr("查看电路", "View Circuit", "Voir le circuit")

    // 代码区
    property var codeArea: tr("代码区", "Code", "Code")
    property var resultArea: tr("结果区", "Result", "Résultat")
    property var edited: tr("已编辑", "Edited", "Édité")
    property var editable: tr("可编辑", "Editable", "Éditable")
    property var copyCode: tr("复制代码", "Copy Code", "Copier le code")
    property var copyResult: tr("复制结果", "Copy Result", "Copier le résultat")
    property var images: tr("张图片", "Images", "Images")
    property var noResultImages: tr("暂无结果图片\n请运行代码生成结果", "No Result Images\nPlease Run Code to Generate Results", "Aucune image de résultat\nVeuillez exécuter le code pour générer des résultats")
    property var noCodeGenerated: tr("// 尚未生成代码\n// 请在左侧配置参数后点击生成按钮", "// No code generated yet\n// Please configure parameters on the left and click the generate button", "// Aucun code généré\n// Veuillez configurer les paramètres à gauche et cliquer sur le bouton de génération")

    // 控制台和参数
    property var consoleTab: tr("控制台", "Console", "Console")
    property var parameterSettings: tr("参数设置", "Parameter Settings", "Paramètres")
    property var fileSystemExplorer: tr("文件资源管理器", "File System Explorer", "Explorateur de fichiers")

    // 对话框
    property var taskExists: tr("任务已存在", "Task Exists", "Tâche existante")
    property var taskExistsMessage: tr("任务已存在。\n是否打开已存在的任务？", "Task already exists.\nOpen existing task?", "La tâche existe déjà.\nOuvrir la tâche existante?")

    // 监听语言变化，更新所有属性
    onLanguageChanged: {
        appTitle = tr("量子机器学习", "Quantum Machine Learning", "Apprentissage Automatique Quantique");
        unitarylabTitle = tr("UnitaryLab - 量子机器学习", "UnitaryLab - Quantum Machine Learning", "UnitaryLab - Apprentissage Automatique Quantique");
        fileMenu = tr("文件", "File", "Fichier");
        settingsMenu = tr("设置", "Settings", "Paramètres");
        helpMenu = tr("帮助", "Help", "Aide");
        newTask = tr("新建任务", "New Task", "Nouvelle Tâche");
        saveAs = tr("另存为", "Save As", "Enregistrer sous");
        open = tr("打开", "Open", "Ouvrir");
        recentOpen = tr("最近打开", "Recent", "Récent");
        rename = tr("重命名", "Rename", "Renommer");
        noRecentTasks = tr("(无最近任务)", "(No Recent Tasks)", "(Aucune tâche récente)");
        helpDoc = tr("帮助文档", "Help Documentation", "Documentation d'aide");
        selectSaveLocation = tr("选择保存位置", "Select Save Location", "Sélectionner l'emplacement de sauvegarde");
        noActiveTask = tr("没有当前活动的任务", "No Active Task", "Aucune tâche active");
        settingsText = tr("设置", "Settings", "Paramètres");
        pythonInterpreter = tr("Python 解释器", "Python Interpreter", "Interpréteur Python");
        languageSwitch = tr("语言切换", "Language", "Langue");
        builtInPythonEnv = tr("内置python解释器环境", "Built-in Python Environment", "Environnement Python intégré");
        useFollowingInterpreter = tr("使用以下解释器：", "Use Following Interpreter:", "Utiliser l'interpréteur suivant:");
        pleaseInput = tr("请输入", "Please Input", "Veuillez saisir");
        cannotRecognizeInterpreter = tr("无法识别到本地解释器，请重新输入", "Cannot Recognize Local Interpreter, Please Re-enter", "Impossible de reconnaître l'interpréteur local, veuillez ressaisir");
        confirm = tr("确定", "OK", "OK");
        cancel = tr("取消", "Cancel", "Annuler");
        chinese = tr("中文", "Chinese", "Chinois");
        english = tr("English", "English", "Anglais");
        french = tr("Français", "French", "Français");
        template = tr("模板", "Template", "Modèle");
        custom = tr("自定义", "Custom", "Personnalisé");
        file = tr("文件", "File", "Fichier");
        networkType = tr("网络类型", "Network Type", "Type de réseau");
        formulaType = tr("公式类型", "Formula Type", "Type de formule");
        trainingNetworkParams = tr("训练-网络参数", "Training-Network Parameters", "Entraînement-Paramètres du réseau");
        inferenceConfigParams = tr("推理-配置参数", "Inference-Config Parameters", "Inférence-Paramètres de configuration");
        moduleArea = tr("模块区", "Module Area", "Zone de modules");
        datasetConfig = tr("数据集配置", "Dataset Config", "Configuration du jeu de données");
        trainSamples = tr("训练样本数", "Training Samples", "Échantillons d'entraînement");
        testSamples = tr("测试样本数", "Test Samples", "Échantillons de test");
        discretizationPoints = tr("函数离散化点数", "Discretization Points", "Points de discrétisation");
        trainSamplingPoints = tr("训练采样点数", "Training Sampling Points", "Points d'échantillonnage d'entraînement");
        testSamplingPoints = tr("测试采样点数", "Test Sampling Points", "Points d'échantillonnage de test");
        uploadDataset = tr("上传数据集", "Upload Dataset (NPZ)", "Téléverser le jeu de données (NPZ)");

        // 新增：模式切换标签
        presetOption = tr("生成", "Generate", "Générer");
        uploadOption = tr("上传", "Upload", "Téléverser");
        generateDataset = tr("生成数据集", "Generate Dataset", "Générer le jeu de données");
        usePresetParams = tr("使用预设", "Use Preset", "Utiliser le préréglage");

        inputLayer = tr("输入层", "Input Layer", "Couche d'entrée");
        branchInputSize = tr("分支网络输入大小", "Branch Input Size", "Taille d'entrée de branche");
        trunkInputSize = tr("主干网络输入大小", "Trunk Input Size", "Taille d'entrée du tronc");
        quantumLayer = tr("量子层", "Quantum Layer", "Couche quantique");
        nQubits = tr("量子比特数", "Number of Qubits", "Nombre de qubits");
        initCoff = tr("初始频率", "Initial Encoding Coefficient", "Coefficient d'encodage initial");
        useTF = tr("训练变频技术", "Use Trainable Coefficients", "Utiliser des coefficients entraînables");
        scale = tr("输出值域", "Output Scale Factor", "Facteur d'échelle de sortie");
        nnLayer = tr("神经网络模块", "Neural Network Module", "Module de réseau neuronal");
        nBranchLayers = tr("分支网络层数", "Branch Network Layers", "Couches de réseau de branche");
        nTrunkLayers = tr("主干网络层数", "Trunk Network Layers", "Couches de réseau de tronc");
        nHiddenLayers = tr("隐藏层数", "Hidden Layers", "Couches cachées");
        trainingConfig = tr("训练配置", "Training Config", "Configuration d'entraînement");
        batchSize = tr("批次大小", "Batch Size", "Taille de lot");
        learningRate = tr("学习率", "Learning Rate", "Taux d'apprentissage");
        epochs = tr("训练轮数", "Epochs", "Époques");
        formulaParams = tr("公式参数", "Formula Parameters", "Paramètres de formule");
        advectionVelocity = tr("对流速度(a)", "Advection Velocity (a)", "Vitesse d'advection (a)");
        diffusionCoefficient = tr("扩散系数(a)", "Diffusion Coefficient (a)", "Coefficient de diffusion (a)");
        testConfig = tr("推理条件", "Inference Condition", "Condition d'inférence");
        testFunction = tr("初始条件", "Initial Condition", "Condition initiale");
        input = tr("Input", "Input", "Entrée");
        embeddingTemplates = tr("Embedding templates", "Embedding Templates", "Modèles d'embedding");
        layerTemplates = tr("Layer templates", "Layer Templates", "Modèles de couches");
        measurement = tr("Measurement", "Measurement", "Mesure");
        antiderivativeOperator = tr("Antiderivative operator", "Antiderivative Operator", "Opérateur antidérivé");
        diffusionReaction = tr("Diffusion-reaction (D-R) System", "Diffusion-Reaction (D-R) System", "Système diffusion-réaction (D-R)");
        homogeneousODE = tr("Homogeneous ODE", "Homogeneous ODE", "EDO homogène");
        nonlinearODE = tr("Nonlinear ODE", "Nonlinear ODE", "EDO non linéaire");
        advection = tr("Advection", "Advection", "Advection");
        burgers = tr("Burgers", "Burgers", "Burgers");
        heat = tr("Heat", "Heat", "Chaleur");
        train = tr("训练", "Train", "Entraîner");
        inference = tr("推理", "Inference", "Inférence");
        viewCircuit = tr("查看电路", "View Circuit", "Voir le circuit");
        codeArea = tr("代码区", "Code", "Code");
        resultArea = tr("结果区", "Result", "Résultat");
        edited = tr("已编辑", "Edited", "Édité");
        editable = tr("可编辑", "Editable", "Éditable");
        copyCode = tr("复制代码", "Copy Code", "Copier le code");
        copyResult = tr("复制结果", "Copy Result", "Copier le résultat");
        images = tr("张图片", "Images", "Images");
        noResultImages = tr("暂无结果图片\n请运行代码生成结果", "No Result Images\nPlease Run Code to Generate Results", "Aucune image de résultat\nVeuillez exécuter le code pour générer des résultats");
        noCodeGenerated = tr("// 尚未生成代码\n// 请在左侧配置参数后点击生成按钮", "// No code generated yet\n// Please configure parameters on the left and click the generate button", "// Aucun code généré\n// Veuillez configurer les paramètres à gauche et cliquer sur le bouton de génération");
        consoleTab = tr("控制台", "Console", "Console");
        parameterSettings = tr("参数设置", "Parameter Settings", "Paramètres");
        fileSystemExplorer = tr("文件资源管理器", "File System Explorer", "Explorateur de fichiers");
        taskExists = tr("任务已存在", "Task Exists", "Tâche existante");
        taskExistsMessage = tr("任务已存在。\n是否打开已存在的任务？", "Task already exists.\nOpen existing task?", "La tâche existe déjà.\nOuvrir la tâche existante?");

        // 更新参数提示文本
        diffusionCoefficientTip = tr("扩散系数控制热量或物质的扩散速度。值越大，扩散越快。", "The diffusion coefficient controls the rate of heat or mass diffusion. A larger value means faster diffusion.", "Le coefficient de diffusion contrôle le taux de diffusion thermique ou massique. Une valeur plus grande signifie une diffusion plus rapide.");
        advectionVelocityTip = tr("对流速度控制物质的传输速度。正值表示向右传输，负值表示向左传输。", "Advection velocity controls the transport speed. Positive values indicate rightward transport, negative values indicate leftward transport.", "La vitesse d'advection contrôle la vitesse de transport. Les valeurs positives indiquent un transport vers la droite, les valeurs négatives vers la gauche.");
        branchInputSizeTip = tr("分支网络的输入维度，通常等于函数离散化点数，用于编码初始条件或边界条件。", "The input dimension of the branch network, usually equal to the number of discretization points, used to encode initial or boundary conditions.", "La dimension d'entrée du réseau de branche, généralement égale au nombre de points de discrétisation, utilisée pour encoder les conditions initiales ou limites.");
        trunkInputSizeTip = tr("主干网络的输入维度，通常为空间维度(1D/2D)加时间维度，用于编码求解位置。", "The input dimension of the trunk network, usually spatial dimensions (1D/2D) plus time dimension, used to encode solution locations.", "La dimension d'entrée du réseau de tronc, généralement dimensions spatiales (1D/2D) plus dimension temporelle, utilisée pour encoder les emplacements de solution.");
        initCoffTip = tr("初始编码系数控制量子特征映射的频率。较小的值（如0.001）适合平滑函数，较大的值适合振荡函数。", "Initial encoding coefficient controls the frequency of quantum feature maps. Smaller values (e.g., 0.001) suit smooth functions, larger values suit oscillatory functions.", "Le coefficient d'encodage initial contrôle la fréquence des cartes de caractéristiques quantiques. Les petites valeurs (par ex. 0.001) conviennent aux fonctions lisses, les grandes valeurs aux fonctions oscillatoires.");
        useTFTip = tr("训练变频技术允许在训练过程中自适应调整编码频率，提升模型的表达能力和收敛速度。", "Trainable frequency technique allows adaptive adjustment of encoding frequencies during training, improving model expressiveness and convergence speed.", "La technique de fréquence entraînable permet un ajustement adaptatif des fréquences d'encodage pendant l'entraînement, améliorant l'expressivité du modèle et la vitesse de convergence.");
        scaleTip = tr("输出值域控制量子神经网络输出的缩放范围，应根据目标函数的值域范围进行调整。", "Output scale factor controls the scaling range of quantum neural network outputs, should be adjusted according to the value range of the target function.", "Le facteur d'échelle de sortie contrôle la plage de mise à l'échelle des sorties du réseau neuronal quantique, doit être ajusté selon la plage de valeurs de la fonction cible.");
    }
}
