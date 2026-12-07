/*
左侧左边栏
*/
pragma ComponentBehavior: Unbound
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../menu" as Menu
import "../common"

Item {
    id: paramterItem
    // 生成/上传切换状态，默认选中"生成"
    property string datasetMode: "generate"
    property var templateMap: null
    property var customMap: null
    property bool selctedTemplate: true
    // 选中的公式类型
    property string selectedFormulaType: "Heat"
    // 当前选中的标签页：0-模板，1-自定义，2-文件
    property int currentTabIndex: 0

    // 用户修改的参数缓存（按公式类型存储）
    property var userModifiedParams: ({})
    // 上一次的公式类型（用于保存参数）
    property string previousFormulaType: "Heat"
    // 是否使用预设参数（锁定所有参数为默认值）
    property bool usePresetParams: false

    // 信号：当选择模式改变时发送
    signal templateModeChanged(bool isTemplate)
    // 信号：当公式类型改变时发送
    signal formulaTypeChanged(string formulaType)
    // 信号：当标签页改变时发送
    signal tabChanged(int tabIndex)

    // 监听公式类型变化，保存旧参数并加载新参数
    onSelectedFormulaTypeChanged: {
        // 保存当前公式类型的参数到缓存
        if (previousFormulaType && previousFormulaType !== selectedFormulaType) {
            saveCurrentParams(previousFormulaType);
        }

        // 加载新公式类型的参数（优先用户修改，其次默认值）
        loadFormulaParams(selectedFormulaType);

        // 更新测试函数选项
        updateTestFunctionOptions();

        // 更新上一次的公式类型
        previousFormulaType = selectedFormulaType;
    }

    // 信号：当组件被拖拽到画布区域时发送
    signal componentDroppedToCanvas(string componentType, string componentName, string componentIcon, string parentType, real x, real y)

    // 引用CustomCanvas组件，用于位置检测
    property var customCanvas: null

    // 引用全局拖拽预览组件
    property var globalDragPreview: null

    // 参数变化保存定时器（延迟保存，避免频繁触发）
    Timer {
        id: saveParamChangeTimer
        interval: 500  // 500ms 后保存
        repeat: false
        onTriggered: {
            // 在用户输入完成后执行验证和更新
            validateSamplingPoints();

            // 检查函数离散化点数是否变化，如果变化则更新分支输入大小
            if (subNodeMap["dataset_config"] && subNodeMap["dataset_config"][2]) {
                var discretizationPoints = subNodeMap["dataset_config"][2].value;
                updateBranchInputSize(discretizationPoints);
            }

            // 保存当前参数
            saveCurrentParams(selectedFormulaType);
        }
    }

    // 监听后端信号
    Connections {
        target: typeof backend !== 'undefined' ? backend : null

        function onLoad_task_data(configJson) {
            // 加载任务数据
            if (configJson === "" || !configJson) {
                // 如果配置为空，清空参数显示
                setCurParamInfo("");
                return;
            }

            try {
                // 加载任务时，如果用户勾选了"使用预设"，先取消勾选以便加载任务配置
                if (usePresetParams) {
                    usePresetParams = false;
                }

                var config = JSON.parse(configJson);

                // 先保存当前公式类型
                var oldFormulaType = selectedFormulaType;
                var formulaTypeChanged = false;

                // 读取并应用公式类型（严格按照JSON中的来）
                if (config && config.formula_type) {
                    formulaTypeChanged = (oldFormulaType !== config.formula_type);
                    selectedFormulaType = config.formula_type;

                    // 如果公式类型没变，需要手动触发相关更新
                    if (!formulaTypeChanged) {
                        // 更新 previousFormulaType 以确保下次能正常切换
                        previousFormulaType = config.formula_type;
                        // 手动调用更新函数
                        updateTestFunctionOptions();
                    }
                }

                // 然后设置参数（会覆盖公式类型切换时加载的默认参数）
                if (config && config.parameters) {
                    setCurParamInfo(JSON.stringify(config.parameters));
                } else {
                    // 配置存在但没有参数，清空参数显示
                    setCurParamInfo("");
                }
            } catch (e) {
                console.error("JSON解析错误:", e);
                // 解析失败时清空参数显示
                setCurParamInfo("");
            }

            // 当任务数据加载时，同时刷新文件列表
            loadFileList();
        }
    }

    // 当模式改变时加载对应配置
    onSelctedTemplateChanged: {
        if (typeof backend !== 'undefined') {
            backend.load_task_config_by_mode_slot(selctedTemplate);
        }
    }
    property var expandGradient: Gradient {
        GradientStop {
            position: 1.0
            color: Qt.rgba(0, 87 / 255, 255 / 255, 0.0)
        }
        GradientStop {
            position: 0.0
            color: Qt.rgba(0, 87 / 255, 255 / 255, 0.5)
        }
    }
    // 1. 在 Item 里定义 subNodeMap
    property var subNodeMap: {
        "dataset_config": [
            {
                itemName: qsTr("训练样本数"),
                itemType: "train_samples",
                operateType: "textInput",
                operateIcon: "--",
                value: "1000",
                menuList: [],
                regex: "^[1-9]\\d*$"
            },
            {
                itemName: qsTr("测试样本数"),
                itemType: "test_samples",
                operateType: "textInput",
                operateIcon: "--",
                value: "1000",
                menuList: [],
                regex: "^[1-9]\\d*$"
            },
            {
                itemName: qsTr("函数离散化点数"),
                itemType: "discretization_points",
                operateType: "textInput",
                operateIcon: "--",
                value: "100",
                menuList: [],
                regex: "^[1-9]\\d*$"
            },
            {
                itemName: qsTr("训练采样点数"),
                itemType: "train_sampling_points",
                operateType: "textInput",
                operateIcon: "--",
                value: "10",
                menuList: [],
                regex: "^[1-9]\\d*$"
            },
            {
                itemName: qsTr("测试采样点数"),
                itemType: "test_sampling_points",
                operateType: "textInput",
                operateIcon: "--",
                value: "100",
                menuList: [],
                regex: "^[1-9]\\d*$"
            },
            {
                itemName: LanguageManager.uploadDataset,
                itemType: "dataset_upload_path",
                operateType: "fileSelected",
                operateIcon: "qrc:/image/openFile.png",
                value: "",
                menuList: [],
                nameFilters: ["*.npz"]
            }
        ],
        "input_layer": [
            {
                itemName: qsTr("分支网络输入大小"),
                itemType: "branch_input_size",
                operateType: "textDisplay",
                operateIcon: "--",
                value: "50",
                menuList: [],
                regex: "^[1-9]\\d*$",
                readOnly: true,
                tooltip: ""
            },
            {
                itemName: qsTr("主干网络输入大小"),
                itemType: "trunk_input_size",
                operateType: "textDisplay",
                operateIcon: "--",
                value: "1",
                menuList: [],
                regex: "^[1-9]\\d*$",
                readOnly: true,
                tooltip: ""
            }
        ],
        "quantum_layer": [
            {
                itemName: qsTr("量子比特数"),
                itemType: "n_qubits",
                operateType: "textInput",
                operateIcon: "--",
                value: "5",
                menuList: [],
                regex: "^[1-9]\\d*$",
                tooltip: ""
            },
            {
                itemName: qsTr("初始频率"),
                itemType: "init_coff",
                operateType: "textInput",
                operateIcon: "--",
                value: "0.01",
                menuList: [],
                regex: "^(0(\\.\\d+)?|[1-9]\\d*(\\.\\d+)?)$",
                tooltip: ""
            },
            {
                itemName: qsTr("训练变频技术"),
                itemType: "use_TF",
                operateType: "comboBox",
                operateIcon: "qrc:/image/rpush.png",
                value: "True",
                menuList: [
                    {
                        itemText: qsTr("True"),
                        operateType: "True",
                        itemType: "menuItem",
                        subMenu: false,
                        subMenuModel: []
                    },
                    {
                        itemText: qsTr("False"),
                        operateType: "False",
                        itemType: "menuItem",
                        subMenu: false,
                        subMenuModel: []
                    }
                ],
                tooltip: ""
            },
            {
                itemName: qsTr("输出值域"),
                itemType: "scale",
                operateType: "textInput",
                operateIcon: "--",
                value: "5.0",
                menuList: [],
                regex: "^(0(\\.\\d+)?|[1-9]\\d*(\\.\\d+)?)$",
                tooltip: ""
            }
        ],
        "nn_layer": [
            {
                itemName: qsTr("分支网络层数"),
                itemType: "n_branch_layers",
                operateType: "textInput",
                operateIcon: "--",
                value: "2",
                menuList: [],
                regex: "^[1-9]\\d*$"
            },
            {
                itemName: qsTr("主干网络层数"),
                itemType: "n_trunk_layers",
                operateType: "textInput",
                operateIcon: "",
                value: "1",
                menuList: [],
                regex: "^[1-9]\\d*$"
            },
            {
                itemName: qsTr("隐藏层数"),
                itemType: "n_hidden_layers",
                operateType: "textInput",
                operateIcon: "--",
                value: "2",
                menuList: [],
                regex: "^[1-9]\\d*$"
            }
        ],
        "training_config": [
            {
                itemName: qsTr("批次大小"),
                itemType: "batch_size",
                operateType: "textInput",
                operateIcon: "--",
                value: "100",
                menuList: [],
                regex: "^[1-9]\\d*$"
            },
            {
                itemName: qsTr("学习率"),
                itemType: "learning_rate",
                operateType: "textInput",
                operateIcon: "--",
                value: "0.0001",
                menuList: [],
                regex: "^(0(\\.\\d+)?|[1-9]\\d*(\\.\\d+)?)$"
            },
            {
                itemName: qsTr("训练轮数"),
                itemType: "epochs",
                operateType: "textInput",
                operateIcon: "--",
                value: "100",
                menuList: [],
                regex: "^[1-9]\\d*$"
            }
        ],
        "formula_params": [
            {
                itemName: qsTr("CCC"),
                itemType: "formula_param_value",
                operateType: "textInput",
                operateIcon: "--",
                value: "0.025",
                menuList: [],
                regex: "^-?(0(\\.\\d+)?|[1-9]\\d*(\\.\\d+)?)$",
                tooltip: ""
            }
        ]
    }

    // 不同公式类型对应的测试函数选项映射（统一为 sin 与 linear）
    property var formulaTestFunctionMap: {
        "Antiderivative operator": [
            {
                itemText: qsTr("sin"),
                operateType: "sin",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            },
            {
                itemText: qsTr("linear"),
                operateType: "linear",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            }
        ],
        "Diffusion-reaction (D-R) System": [
            {
                itemText: qsTr("sin"),
                operateType: "sin",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            },
            {
                itemText: qsTr("linear"),
                operateType: "linear",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            }
        ],
        "Homogeneous ODE": [
            {
                itemText: qsTr("sin"),
                operateType: "sin",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            },
            {
                itemText: qsTr("linear"),
                operateType: "linear",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            }
        ],
        "Nonlinear ODE": [
            {
                itemText: qsTr("sin"),
                operateType: "sin",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            },
            {
                itemText: qsTr("linear"),
                operateType: "linear",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            }
        ],
        "Advection": [
            {
                itemText: qsTr("sin"),
                operateType: "sin",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            },
            {
                itemText: qsTr("linear"),
                operateType: "linear",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            }
        ],
        "Burgers": [
            {
                itemText: qsTr("sin"),
                operateType: "sin",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            },
            {
                itemText: qsTr("linear"),
                operateType: "linear",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            }
        ],
        "Heat": [
            {
                itemText: qsTr("sin"),
                operateType: "sin",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            },
            {
                itemText: qsTr("linear"),
                operateType: "linear",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            }
        ]
    }

    // 各公式类型的默认参数映射（可按需调整）
    property var formulaDefaultsMap: {
        "Antiderivative operator": {
            dataset_config: {
                train_samples: "1000",
                test_samples: "1000",
                discretization_points: "100",
                train_sampling_points: "10",
                test_sampling_points: "100",
                dataset_upload_path: ""
            },
            input_layer: {
                branch_input_size: "100",
                trunk_input_size: "1"
            },
            quantum_layer: {
                n_qubits: "5",
                init_coff: "0.001",
                use_TF: "True",
                scale: "5.0"
            },
            nn_layer: {
                n_branch_layers: "40",
                n_trunk_layers: "10",
                n_hidden_layers: "2"
            },
            training_config: {
                batch_size: "100",
                learning_rate: "0.0001",
                epochs: "100"
            },
            formula_params: {
                formula_param_value: "0.01"
            }
        },
        "Diffusion-reaction (D-R) System": {
            dataset_config: {
                train_samples: "1000",
                test_samples: "1000",
                discretization_points: "100",
                train_sampling_points: "100",
                test_sampling_points: "1000",
                dataset_upload_path: ""
            },
            input_layer: {
                branch_input_size: "100",
                trunk_input_size: "2"
            },
            quantum_layer: {
                n_qubits: "5",
                init_coff: "0.001",
                use_TF: "True",
                scale: "3.0"
            },
            nn_layer: {
                n_branch_layers: "40",
                n_trunk_layers: "20",
                n_hidden_layers: "2"
            },
            training_config: {
                batch_size: "100",
                learning_rate: "0.0001",
                epochs: "100"
            },
            formula_params: {
                formula_param_value: "0.01"
            }
        },
        "Homogeneous ODE": {
            dataset_config: {
                train_samples: "1000",
                test_samples: "1000",
                discretization_points: "100",
                train_sampling_points: "10",
                test_sampling_points: "100",
                dataset_upload_path: ""
            },
            input_layer: {
                branch_input_size: "100",
                trunk_input_size: "2"
            },
            quantum_layer: {
                n_qubits: "5",
                init_coff: "0.001",
                use_TF: "True",
                scale: "5.0"
            },
            nn_layer: {
                n_branch_layers: "40",
                n_trunk_layers: "20",
                n_hidden_layers: "2"
            },
            training_config: {
                batch_size: "100",
                learning_rate: "0.0001",
                epochs: "100"
            },
            formula_params: {
                formula_param_value: "0.01"
            }
        },
        "Nonlinear ODE": {
            dataset_config: {
                train_samples: "1000",
                test_samples: "1000",
                discretization_points: "100",
                train_sampling_points: "10",
                test_sampling_points: "100",
                dataset_upload_path: ""
            },
            input_layer: {
                branch_input_size: "100",
                trunk_input_size: "2"
            },
            quantum_layer: {
                n_qubits: "5",
                init_coff: "0.001",
                use_TF: "True",
                scale: "5.0"
            },
            nn_layer: {
                n_branch_layers: "40",
                n_trunk_layers: "20",
                n_hidden_layers: "2"
            },
            training_config: {
                batch_size: "100",
                learning_rate: "0.0001",
                epochs: "100"
            },
            formula_params: {
                formula_param_value: "0.01"
            }
        },
        "Advection": {
            dataset_config: {
                train_samples: "1000",
                test_samples: "1000",
                discretization_points: "100",
                train_sampling_points: "100",
                test_sampling_points: "1000",
                dataset_upload_path: ""
            },
            input_layer: {
                branch_input_size: "100",
                trunk_input_size: "2"
            },
            quantum_layer: {
                n_qubits: "5",
                init_coff: "0.001",
                use_TF: "True",
                scale: "5.0"
            },
            nn_layer: {
                n_branch_layers: "40",
                n_trunk_layers: "20",
                n_hidden_layers: "2"
            },
            training_config: {
                batch_size: "100",
                learning_rate: "0.0001",
                epochs: "100"
            },
            formula_params: {
                formula_param_value: "1"
            }
        },
        "Burgers": {
            dataset_config: {
                train_samples: "1000",
                test_samples: "1000",
                discretization_points: "100",
                train_sampling_points: "100",
                test_sampling_points: "1000",
                dataset_upload_path: ""
            },
            input_layer: {
                branch_input_size: "100",
                trunk_input_size: "2"
            },
            quantum_layer: {
                n_qubits: "5",
                init_coff: "0.001",
                use_TF: "True",
                scale: "5.0"
            },
            nn_layer: {
                n_branch_layers: "40",
                n_trunk_layers: "20",
                n_hidden_layers: "2"
            },
            training_config: {
                batch_size: "100",
                learning_rate: "0.0001",
                epochs: "100"
            },
            formula_params: {
                formula_param_value: "0.02"
            }
        },
        "Heat": {
            dataset_config: {
                train_samples: "1000",
                test_samples: "1000",
                discretization_points: "100",
                train_sampling_points: "100",
                test_sampling_points: "1000",
                dataset_upload_path: ""
            },
            input_layer: {
                branch_input_size: "100",
                trunk_input_size: "2"
            },
            quantum_layer: {
                n_qubits: "5",
                init_coff: "0.001",
                use_TF: "True",
                scale: "5.0"
            },
            nn_layer: {
                n_branch_layers: "40",
                n_trunk_layers: "20",
                n_hidden_layers: "2"
            },
            training_config: {
                batch_size: "100",
                learning_rate: "0.0001",
                epochs: "100"
            },
            formula_params: {
                formula_param_value: "0.025"
            }
        }
    }

    // 公式参数名称映射（根据公式类型显示不同的参数名称）
    property var formulaParamNameMap: {
        "Antiderivative operator": "参数A",
        "Diffusion-reaction (D-R) System": "参数D",
        "Homogeneous ODE": "参数H",
        "Nonlinear ODE": "参数N",
        "Advection": LanguageManager.advectionVelocity,
        "Burgers": LanguageManager.diffusionCoefficient,
        "Heat": LanguageManager.diffusionCoefficient
    }

    // 推理参数映射
    property var inferenceSubNodeMap: {
        "test_config": [
            {
                itemName: LanguageManager.testFunction,
                itemType: "test_function",
                operateType: "textInput",
                operateIcon: "--",
                value: "sin(pi*x)",
                menuList: []
            }
        ]
    }
    // 监听语言变化，更新所有ListModel的文本
    Connections {
        target: LanguageManager
        function onLanguageChanged() {
            updateListModelsLanguage();
            updateSubNodeMapLanguage();
        }
    }

    // 更新ListModel语言的函数
    function updateListModelsLanguage() {
        // 更新训练参数列表
        paramTemplateList.setProperty(0, "itemName", LanguageManager.formulaParams);
        paramTemplateList.setProperty(1, "itemName", LanguageManager.datasetConfig);
        paramTemplateList.setProperty(2, "itemName", LanguageManager.inputLayer);
        paramTemplateList.setProperty(3, "itemName", LanguageManager.quantumLayer);
        paramTemplateList.setProperty(4, "itemName", LanguageManager.nnLayer);
        paramTemplateList.setProperty(5, "itemName", LanguageManager.trainingConfig);

        // 更新推理参数列表
        paramInferenceList.setProperty(0, "itemName", LanguageManager.testConfig);

        // 更新自定义参数列表
        paramCustomList.setProperty(0, "itemName", LanguageManager.input);
        paramCustomList.setProperty(1, "itemName", LanguageManager.embeddingTemplates);
        paramCustomList.setProperty(2, "itemName", LanguageManager.layerTemplates);
        paramCustomList.setProperty(3, "itemName", LanguageManager.measurement);

        // 更新公式参数名称映射
        formulaParamNameMap = {
            "Antiderivative operator": "参数A",
            "Diffusion-reaction (D-R) System": "参数D",
            "Homogeneous ODE": "参数H",
            "Nonlinear ODE": "参数N",
            "Advection": LanguageManager.advectionVelocity,
            "Burgers": LanguageManager.diffusionCoefficient,
            "Heat": LanguageManager.diffusionCoefficient
        };
    }

    // 更新subNodeMap中所有参数项的语言
    function updateSubNodeMapLanguage() {
        var newSubNodeMap = {
            "dataset_config": [
                {
                    itemName: LanguageManager.trainSamples,
                    itemType: "train_samples",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["dataset_config"][0].value,
                    menuList: [],
                    regex: "^[1-9]\\d*$"
                },
                {
                    itemName: LanguageManager.testSamples,
                    itemType: "test_samples",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["dataset_config"][1].value,
                    menuList: [],
                    regex: "^[1-9]\\d*$"
                },
                {
                    itemName: LanguageManager.discretizationPoints,
                    itemType: "discretization_points",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["dataset_config"][2].value,
                    menuList: [],
                    regex: "^[1-9]\\d*$"
                },
                {
                    itemName: LanguageManager.trainSamplingPoints,
                    itemType: "train_sampling_points",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["dataset_config"][3].value,
                    menuList: [],
                    regex: "^[1-9]\\d*$"
                },
                {
                    itemName: LanguageManager.testSamplingPoints,
                    itemType: "test_sampling_points",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["dataset_config"][4].value,
                    menuList: [],
                    regex: "^[1-9]\\d*$"
                },
                {
                    itemName: LanguageManager.uploadDataset,
                    itemType: "dataset_upload_path",
                    operateType: "fileSelected",
                    operateIcon: "qrc:/image/openFile.png",
                    value: subNodeMap["dataset_config"][5].value,
                    menuList: [],
                    nameFilters: ["*.npz"]
                }
            ],
            "input_layer": [
                {
                    itemName: LanguageManager.branchInputSize,
                    itemType: "branch_input_size",
                    operateType: "textDisplay",
                    operateIcon: "--",
                    value: subNodeMap["input_layer"][0].value,
                    menuList: [],
                    regex: "^[1-9]\\d*$",
                    readOnly: true,
                    tooltip: LanguageManager.branchInputSizeTip
                },
                {
                    itemName: LanguageManager.trunkInputSize,
                    itemType: "trunk_input_size",
                    operateType: "textDisplay",
                    operateIcon: "--",
                    value: subNodeMap["input_layer"][1].value,
                    menuList: [],
                    regex: "^[1-9]\\d*$",
                    readOnly: true,
                    tooltip: LanguageManager.trunkInputSizeTip
                }
            ],
            "quantum_layer": [
                {
                    itemName: LanguageManager.nQubits,
                    itemType: "n_qubits",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["quantum_layer"][0].value,
                    menuList: [],
                    regex: "^[1-9]\\d*$",
                    tooltip: ""
                },
                {
                    itemName: LanguageManager.initCoff,
                    itemType: "init_coff",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["quantum_layer"][1].value,
                    menuList: [],
                    regex: "^(0(\\.\\d+)?|[1-9]\\d*(\\.\\d+)?)$",
                    tooltip: LanguageManager.initCoffTip
                },
                {
                    itemName: LanguageManager.useTF,
                    itemType: "use_TF",
                    operateType: "comboBox",
                    operateIcon: "qrc:/image/rpush.png",
                    value: subNodeMap["quantum_layer"][2].value,
                    menuList: [
                        {
                            itemText: "True",
                            operateType: "True",
                            itemType: "menuItem",
                            subMenu: false,
                            subMenuModel: []
                        },
                        {
                            itemText: "False",
                            operateType: "False",
                            itemType: "menuItem",
                            subMenu: false,
                            subMenuModel: []
                        }
                    ],
                    tooltip: LanguageManager.useTFTip
                },
                {
                    itemName: LanguageManager.scale,
                    itemType: "scale",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["quantum_layer"][3].value,
                    menuList: [],
                    regex: "^(0(\\.\\d+)?|[1-9]\\d*(\\.\\d+)?)$",
                    tooltip: LanguageManager.scaleTip
                }
            ],
            "nn_layer": [
                {
                    itemName: LanguageManager.nBranchLayers,
                    itemType: "n_branch_layers",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["nn_layer"][0].value,
                    menuList: [],
                    regex: "^[1-9]\\d*$"
                },
                {
                    itemName: LanguageManager.nTrunkLayers,
                    itemType: "n_trunk_layers",
                    operateType: "textInput",
                    operateIcon: "",
                    value: subNodeMap["nn_layer"][1].value,
                    menuList: [],
                    regex: "^[1-9]\\d*$"
                },
                {
                    itemName: LanguageManager.nHiddenLayers,
                    itemType: "n_hidden_layers",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["nn_layer"][2].value,
                    menuList: [],
                    regex: "^[1-9]\\d*$"
                }
            ],
            "training_config": [
                {
                    itemName: LanguageManager.batchSize,
                    itemType: "batch_size",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["training_config"][0].value,
                    menuList: [],
                    regex: "^[1-9]\\d*$"
                },
                {
                    itemName: LanguageManager.learningRate,
                    itemType: "learning_rate",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["training_config"][1].value,
                    menuList: [],
                    regex: "^(0(\\.\\d+)?|[1-9]\\d*(\\.\\d+)?)$"
                },
                {
                    itemName: LanguageManager.epochs,
                    itemType: "epochs",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["training_config"][2].value,
                    menuList: [],
                    regex: "^[1-9]\\d*$"
                }
            ],
            "formula_params": [
                {
                    itemName: formulaParamNameMap[selectedFormulaType] || "公式参数",
                    itemType: "formula_param_value",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: subNodeMap["formula_params"][0].value,
                    menuList: [],
                    regex: "^-?(0(\\.\\d+)?|[1-9]\\d*(\\.\\d+)?)$",
                    tooltip: (selectedFormulaType === "Advection") ? LanguageManager.advectionVelocityTip : (selectedFormulaType === "Burgers" || selectedFormulaType === "Heat") ? LanguageManager.diffusionCoefficientTip : ""
                }
            ]
        };
        subNodeMap = newSubNodeMap;

        // 同时更新推理参数的语言
        var newInferenceSubNodeMap = {
            "test_config": [
                {
                    itemName: LanguageManager.testFunction,
                    itemType: "test_function",
                    operateType: "textInput",
                    operateIcon: "--",
                    value: inferenceSubNodeMap["test_config"][0].value,
                    menuList: []
                }
            ]
        };
        inferenceSubNodeMap = newInferenceSubNodeMap;
    }

    // 2. ListModel 只存 key
    ListModel {
        id: paramTemplateList
        ListElement {
            itemName: "Formula Parameters"
            itemType: "formula_params"
            expanded: false
        }
        ListElement {
            itemName: "Dataset Config"
            itemType: "dataset_config"
            expanded: false
        }
        ListElement {
            itemName: "Input Layer"
            itemType: "input_layer"
            expanded: false
        }
        ListElement {
            itemName: "Quantum Layer"
            itemType: "quantum_layer"
            expanded: false
        }
        ListElement {
            itemName: "Neural Network Module"
            itemType: "nn_layer"
            expanded: false
        }
        ListElement {
            itemName: "Training Config"
            itemType: "training_config"
            expanded: false
        }
    }

    // 推理参数 ListModel
    ListModel {
        id: paramInferenceList
        ListElement {
            itemName: "推理条件"
            itemType: "test_config"
            expanded: false
        }
    }
    // 自定义参数列表改为 ListModel
    ListModel {
        id: paramCustomList
        ListElement {
            itemName: "Input"
            itemType: "Input"
            expanded: false
            enabled: true
        }
        ListElement {
            itemName: "Embedding templates"
            itemType: "Embedding templates"
            expanded: false
            enabled: true
        }
        ListElement {
            itemName: "Layer templates"
            itemType: "Layer templates"
            expanded: false
            enabled: true
        }
        ListElement {
            itemName: "Measurement"
            itemType: "Measurement"
            expanded: false
            enabled: true
        }
    }

    // 自定义子节点映射
    property var customSubNodeMap: {
        "Input": [
            {
                itemName: qsTr("QuantumInput"),
                itemType: "QuantumInput",
                shapeType: "square",
                itemIcon: "qrc:/image/input.png"
            }
        ],
        "Embedding templates": [
            {
                itemName: qsTr("AmplitudeEmbedding"),
                itemType: "AmplitudeEmbedding",
                shapeType: "rect",
                itemIcon: "qrc:/image/Amplitude.png"
            },
            {
                itemName: qsTr("AngleEmbedding"),
                itemType: "AngleEmbedding",
                shapeType: "rect",
                itemIcon: "qrc:/image/Angle.png"
            },
            {
                itemName: qsTr("BasisEmbedding"),
                itemType: "BasisEmbedding",
                shapeType: "rect",
                itemIcon: "qrc:/image/Basis.png"
            },
            {
                itemName: qsTr("IQPEmbedding"),
                itemType: "IQPEmbedding",
                shapeType: "rect",
                itemIcon: "qrc:/image/IQP.png"
            },
            {
                itemName: qsTr("QAOAEmbedding"),
                itemType: "QAOAEmbedding",
                shapeType: "rect",
                itemIcon: "qrc:/image/QAOA.png"
            }
        ],
        "Layer templates": [
            {
                itemName: qsTr("RandomLayers"),
                itemType: "RandomLayers",
                shapeType: "rect",
                itemIcon: "qrc:/image/Random.png"
            },
            {
                itemName: qsTr("StronglyEntanglingLayers"),
                itemType: "StronglyEntanglingLayers",
                shapeType: "rect",
                itemIcon: "qrc:/image/StronglyEntan.png"
            },
            {
                itemName: qsTr("SimplifiedTwoDesign"),
                itemType: "SimplifiedTwoDesign",
                shapeType: "rect",
                itemIcon: "qrc:/image/SimplifiedTwo.png"
            },
            {
                itemName: qsTr("BasicEntanglerLayers"),
                itemType: "BasicEntanglerLayers",
                shapeType: "rect",
                itemIcon: "qrc:/image/BasicEntangler.png"
            }
        ],
        "Measurement": [
            {
                itemName: qsTr("ExpvalMeasurement"),
                itemType: "ExpvalMeasurement",
                shapeType: "square",
                itemIcon: "qrc:/image/ExpvalMeasurement.png"
            },
            {
                itemName: qsTr("ProbMeasurement"),
                itemType: "ProbMeasurement",
                shapeType: "square",
                itemIcon: "qrc:/image/ProbMeasurement.png"
            }
        ]
    }

    // 文件列表模型已移到 FileCanvas 组件中

    Component.onCompleted: {
        // 初始化语言（必须在 loadFormulaParams 之前，因为会重新创建 subNodeMap）
        updateListModelsLanguage();
        updateSubNodeMapLanguage();

        // 初始化时加载默认参数（第一次加载，不会触发保存）
        loadFormulaParams(selectedFormulaType);
        updateTestFunctionOptions();

        // 加载文件列表
        loadFileList();

        // 初始化分支输入大小（根据离散化点数）
        if (subNodeMap["dataset_config"] && subNodeMap["dataset_config"][2]) {
            var discretizationPoints = subNodeMap["dataset_config"][2].value;
            if (subNodeMap["input_layer"] && subNodeMap["input_layer"][0]) {
                subNodeMap["input_layer"][0].value = discretizationPoints;
            }
        }
    }

    Column {
        anchors.fill: parent
        topPadding: 24
        spacing: 16
        Item {
            width: parent.width - 16 * 2
            anchors.horizontalCenter: parent.horizontalCenter
            height: 32
            Row {
                anchors.fill: parent
                spacing: 0

                // 模板标签
                Rectangle {
                    id: templateRect
                    width: parent.width / 2
                    height: parent.height
                    topLeftRadius: 6
                    bottomLeftRadius: 6
                    border.color: currentTabIndex === 0 ? "transparent" : Qt.rgba(1, 1, 1, 0.3)
                    color: if (currentTabIndex === 0) {
                        return templateMouse.containsMouse ? Qt.rgba(0x1A / 255, 0x68 / 255, 0xFF / 255, 1) : "#0057FF";
                    } else {
                        return templateMouse.containsMouse ? Qt.rgba(1, 1, 1, 0.1) : "transparent";
                    }
                    RowLayout {
                        anchors.fill: parent
                        spacing: 8
                        Item {
                            Layout.fillWidth: true
                        }
                        Image {
                            width: 14
                            height: 14
                            source: "qrc:/image/table.png"
                            fillMode: Image.PreserveAspectFit
                            Layout.alignment: Qt.AlignVCenter
                        }
                        Text {
                            text: LanguageManager.template
                            color: "#FFFFFF"
                            font {
                                family: LanguageManager.fontFamily
                                pixelSize: 14
                                weight: Font.Normal
                            }
                            Layout.topMargin: -2
                            elide: Text.ElideRight
                            Layout.maximumWidth: parent.width - 40
                        }
                        Item {
                            Layout.fillWidth: true
                        }
                    }
                    MouseArea {
                        id: templateMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        onClicked: {
                            if (currentTabIndex === 0)
                                return;
                            currentTabIndex = 0;
                            selctedTemplate = true;
                            templateModeChanged(true);
                            tabChanged(0);
                        }
                    }
                }

                // 自定义标签
                Rectangle {
                    id: customRect
                    visible: false
                    width: parent.width / 3
                    height: parent.height
                    border.color: currentTabIndex === 1 ? "transparent" : Qt.rgba(1, 1, 1, 0.3)
                    color: if (currentTabIndex === 1) {
                        return customMouse.containsMouse ? Qt.rgba(0x1A / 255, 0x68 / 255, 0xFF / 255, 1) : "#0057FF";
                    } else {
                        return customMouse.containsMouse ? Qt.rgba(1, 1, 1, 0.1) : "transparent";
                    }
                    RowLayout {
                        anchors.fill: parent
                        spacing: 8
                        Item {
                            Layout.fillWidth: true
                        }
                        Image {
                            width: 14
                            height: 14
                            source: "qrc:/image/edit.png"
                            fillMode: Image.PreserveAspectFit
                            Layout.alignment: Qt.AlignVCenter
                        }
                        Text {
                            text: LanguageManager.custom
                            color: "#FFFFFF"
                            font {
                                family: LanguageManager.fontFamily
                                pixelSize: 14
                                weight: Font.Normal
                            }
                            Layout.topMargin: -2
                            elide: Text.ElideRight
                            Layout.maximumWidth: parent.width - 40
                        }
                        Item {
                            Layout.fillWidth: true
                        }
                    }
                    MouseArea {
                        id: customMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        onClicked: {
                            if (currentTabIndex === 1)
                                return;
                            currentTabIndex = 1;
                            selctedTemplate = false;
                            templateModeChanged(false);
                            tabChanged(1);
                        }
                    }
                }

                // 文件标签
                Rectangle {
                    id: fileRect
                    width: parent.width / 2
                    height: parent.height
                    topRightRadius: 6
                    bottomRightRadius: 6
                    border.color: currentTabIndex === 2 ? "transparent" : Qt.rgba(1, 1, 1, 0.3)
                    color: if (currentTabIndex === 2) {
                        return fileMouse.containsMouse ? Qt.rgba(0x1A / 255, 0x68 / 255, 0xFF / 255, 1) : "#0057FF";
                    } else {
                        return fileMouse.containsMouse ? Qt.rgba(1, 1, 1, 0.1) : "transparent";
                    }
                    RowLayout {
                        anchors.fill: parent
                        spacing: 8
                        Item {
                            Layout.fillWidth: true
                        }
                        Image {
                            width: 14
                            height: 14
                            source: "qrc:/image/icon-folder-white@2x.png"
                            fillMode: Image.PreserveAspectFit
                            Layout.alignment: Qt.AlignVCenter
                        }
                        Text {
                            text: LanguageManager.file
                            color: "#FFFFFF"
                            font {
                                family: LanguageManager.fontFamily
                                pixelSize: 14
                                weight: Font.Normal
                            }
                            Layout.topMargin: -2
                            elide: Text.ElideRight
                            Layout.maximumWidth: parent.width - 40
                        }
                        Item {
                            Layout.fillWidth: true
                        }
                    }
                    MouseArea {
                        id: fileMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        onClicked: {
                            if (currentTabIndex === 2)
                                return;
                            currentTabIndex = 2;
                            tabChanged(2);
                            loadFileList(); // 切换到文件页面时刷新文件列表
                        }
                    }
                }
            }
        }
        SwipeView {
            width: parent.width
            anchors.horizontalCenter: parent.horizontalCenter
            height: paramterItem.height - 32 - 24 - 16
            clip: true
            currentIndex: paramterItem.currentTabIndex
            interactive: false
            Item {
                Column {
                    anchors.fill: parent
                    leftPadding: 16
                    rightPadding: 16
                    spacing: 10
                    Menu.ParamInfo {
                        width: parent.width - 16 * 2
                        height: 70
                        titleName: LanguageManager.networkType
                        operateType: "comboBox"
                        value: "QuanONet"
                        operateIcon: "qrc:/image/rpush.png"
                        titleFontWeight: Font.DemiBold
                        comboxModel: [
                            {
                                itemText: "QuanONet",
                                operateType: "QuanONet",
                                itemType: "menuItem",
                                subMenu: false,
                                subMenuModel: []
                            }
                        ]
                    }
                    Menu.ParamInfo {
                        width: parent.width - 16 * 2
                        height: 70
                        titleName: LanguageManager.formulaType
                        operateType: "comboBox"
                        value: selectedFormulaType
                        operateIcon: "qrc:/image/rpush.png"
                        titleFontWeight: Font.DemiBold
                        comboxModel: [
                            /*{
                                itemText: LanguageManager.antiderivativeOperator,
                                operateType: "Antiderivative operator",
                                itemType: "menuItem",
                                subMenu: false,
                                subMenuModel: []
                            },
                            {
                                itemText: LanguageManager.diffusionReaction,
                                operateType: "Diffusion-reaction (D-R) System",
                                itemType: "menuItem",
                                subMenu: false,
                                subMenuModel: []
                            },
                            {
                                itemText: LanguageManager.homogeneousODE,
                                operateType: "Homogeneous ODE",
                                itemType: "menuItem",
                                subMenu: false,
                                subMenuModel: []
                            },
                            {
                                itemText: LanguageManager.nonlinearODE,
                                operateType: "Nonlinear ODE",
                                itemType: "menuItem",
                                subMenu: false,
                                subMenuModel: []
                            }, */
                            /*{
                                itemText: LanguageManager.advection,
                                operateType: "Advection",
                                itemType: "menuItem",
                                subMenu: false,
                                subMenuModel: []
                            },
                            {
                                itemText: LanguageManager.burgers,
                                operateType: "Burgers",
                                itemType: "menuItem",
                                subMenu: false,
                                subMenuModel: []
                            },*/
                            {
                                itemText: LanguageManager.heat,
                                operateType: "Heat",
                                itemType: "menuItem",
                                subMenu: false,
                                subMenuModel: []
                            }
                        ]
                        onCurValueChanged: valueInfo => {
                            selectedFormulaType = valueInfo;
                            formulaTypeChanged(valueInfo);
                        }
                    }

                    // "使用预设"勾选按钮（勾选框固定在右侧）
                    Rectangle {
                        width: parent.width - 16 * 2
                        height: 40
                        color: usePresetMouseArea.containsMouse ? Qt.rgba(1, 1, 1, 0.05) : "transparent"
                        radius: 6

                        // 左侧文字
                        Text {
                            id: usePresetLabel
                            anchors.left: parent.left
                            anchors.leftMargin: 16
                            anchors.verticalCenter: parent.verticalCenter
                            text: LanguageManager.usePresetParams
                            color: "#FFFFFF"
                            font {
                                family: LanguageManager.fontFamily
                                pixelSize: 14
                            }
                        }

                        // 右侧勾选框（固定位置）
                        CheckBox {
                            id: usePresetCheckBox
                            anchors.right: parent.right
                            anchors.rightMargin: 16
                            anchors.verticalCenter: parent.verticalCenter
                            checked: usePresetParams

                            // 禁用默认的contentItem，只显示indicator
                            contentItem: Item {}

                            // 通过MouseArea控制，而不是CheckBox自己的点击
                            enabled: false
                        }

                        // 整个区域可点击
                        MouseArea {
                            id: usePresetMouseArea
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                var newState = !usePresetParams;
                                usePresetParams = newState;

                                // 使用 Qt.callLater 确保 usePresetParams 的值已经完全更新
                                Qt.callLater(function () {
                                    if (usePresetParams) {
                                        // 选中时，强制应用默认参数（包括训练参数和推理参数）
                                        loadFormulaParams(selectedFormulaType, true);
                                    } else {
                                        // 取消勾选时，恢复用户之前修改的参数
                                        loadFormulaParams(selectedFormulaType, false);
                                    }
                                });
                            }
                        }
                    }

                    Item {
                        width: parent.width
                        height: 5
                    }
                    Rectangle {
                        width: parent.width - 16 * 2
                        height: 1
                        color: "#FFF"
                        opacity: 0.1
                    }
                    Item {
                        width: parent.width
                        height: 5
                    }
                    Text {
                        text: LanguageManager.trainingNetworkParams
                        color: "#FFF"
                        font {
                            family: LanguageManager.fontFamily
                            pixelSize: 14
                            weight: Font.DemiBold
                        }
                    }
                    Item {
                        width: parent.width - 16 * 2
                        height: parent.height - 250
                        Flickable {
                            id: paramView
                            clip: true
                            anchors.fill: parent
                            boundsBehavior: Flickable.StopAtBounds
                            contentHeight: totalParamCol.implicitHeight
                            Column {
                                id: totalParamCol
                                width: paramView.width
                                spacing: 10
                                bottomPadding: 60
                                Repeater {
                                    model: paramTemplateList
                                    delegate: Column {
                                        id: perParamCol
                                        spacing: 8
                                        Rectangle {
                                            height: 30
                                            width: paramView.width
                                            Rectangle {
                                                anchors.fill: parent
                                                radius: parent.radius
                                                visible: expanded
                                                gradient: expandGradient
                                                layer.enabled: true
                                                layer.smooth: true
                                            }
                                            color: perParamTitleMouse.containsMouse ? Qt.rgba(1, 1, 1, 0.1) : "transparent"
                                            radius: 6
                                            Text {
                                                text: itemName
                                                color: "#FFF"
                                                font {
                                                    family: LanguageManager.fontFamily
                                                    pixelSize: 14
                                                    weight: Font.Normal
                                                }
                                                anchors {
                                                    left: parent.left
                                                    leftMargin: 16
                                                    right: parent.right
                                                    rightMargin: 40
                                                    verticalCenter: parent.verticalCenter
                                                }
                                                elide: Text.ElideRight
                                                maximumLineCount: 1
                                            }
                                            Image {
                                                source: "qrc:/image/rpush.png"
                                                width: 14
                                                height: 14
                                                anchors.verticalCenter: parent.verticalCenter
                                                anchors.right: parent.right
                                                anchors.rightMargin: 16
                                                rotation: expanded ? 90 : 0
                                            }
                                            MouseArea {
                                                id: perParamTitleMouse
                                                hoverEnabled: true
                                                anchors.fill: parent
                                                onClicked: {
                                                    paramTemplateList.setProperty(index, "expanded", !expanded);
                                                }
                                            }
                                        }
                                        Rectangle {
                                            id: detailParamView
                                            property var parentType: itemType
                                            width: paramView.width
                                            height: typeDetailCol.implicitHeight + 16
                                            color: Qt.rgba(1, 1, 1, 0.05)
                                            border.color: Qt.rgba(1, 1, 1, 0.1)
                                            visible: expanded && subNodeMap[itemType] && subNodeMap[itemType].length > 0
                                            radius: 6
                                            Column {
                                                id: typeDetailCol
                                                leftPadding: 16
                                                rightPadding: 16

                                                // 并排的"生成 / 上传"单选，仅在数据集配置中显示
                                                // ButtonGroup 确保互斥性
                                                ButtonGroup {
                                                    id: datasetModeGroup
                                                    buttons: [presetOption, uploadOption]
                                                    // 确保默认选中"生成"
                                                    Component.onCompleted: {
                                                        if (datasetMode === "generate") {
                                                            datasetModeGroup.checkedButton = presetOption;
                                                        }
                                                    }
                                                }

                                                Row {
                                                    id: datasetModeRow
                                                    spacing: 12
                                                    visible: detailParamView.parentType === "dataset_config"
                                                    // 使用预设时禁用模式切换
                                                    enabled: !usePresetParams
                                                    opacity: usePresetParams ? 0.5 : 1.0

                                                    RadioButton {
                                                        id: presetOption
                                                        text: qsTr("生成")
                                                        checked: datasetMode === "generate"
                                                        ButtonGroup.group: datasetModeGroup
                                                        onClicked: {
                                                            datasetMode = "generate";
                                                        }
                                                        contentItem: Text {
                                                            text: LanguageManager.presetOption
                                                            color: "#FFFFFF"
                                                            font.pixelSize: 14
                                                            leftPadding: presetOption.indicator.width + presetOption.spacing
                                                            verticalAlignment: Text.AlignVCenter
                                                        }
                                                        // 确保初始状态正确
                                                        Component.onCompleted: {
                                                            if (datasetMode === "generate") {
                                                                checked = true;
                                                            }
                                                        }
                                                    }

                                                    RadioButton {
                                                        id: uploadOption
                                                        text: qsTr("上传")
                                                        checked: datasetMode === "upload"
                                                        ButtonGroup.group: datasetModeGroup
                                                        onClicked: {
                                                            datasetMode = "upload";
                                                        }
                                                        contentItem: Text {
                                                            text: LanguageManager.uploadOption
                                                            color: "#FFFFFF"
                                                            font.pixelSize: 14
                                                            leftPadding: uploadOption.indicator.width + uploadOption.spacing
                                                            verticalAlignment: Text.AlignVCenter
                                                        }
                                                    }
                                                }

                                                Repeater {
                                                    model: subNodeMap[itemType]
                                                    delegate: Menu.ParamInfo {
                                                        width: detailParamView.width - 16 * 2
                                                        height: 62
                                                        titleName: modelData.itemName
                                                        operateType: modelData.operateType
                                                        value: modelData.value
                                                        operateIcon: modelData.operateIcon
                                                        valueHeight: 28
                                                        titlePixelSize: 12
                                                        comboxModel: modelData.operateType === "comboBox" ? modelData.menuList : []
                                                        nameFilters: modelData.nameFilters ? modelData.nameFilters : []
                                                        regex: modelData.regex ? modelData.regex : ""
                                                        msgTip: modelData.tooltip ? modelData.tooltip : ""
                                                        // 生成/上传切换逻辑：仅在数据集配置中生效
                                                        visible: detailParamView.parentType === "dataset_config" ? (datasetMode === "upload" ? (modelData.itemType === "dataset_upload_path") : (modelData.itemType !== "dataset_upload_path")) : true
                                                        // 使用预设时禁用参数编辑
                                                        enabled: !usePresetParams
                                                        opacity: usePresetParams ? 0.5 : 1.0
                                                        onCurValueChanged: valueInfo => {
                                                            value = valueInfo;
                                                            subNodeMap[itemType][index].value = valueInfo;
                                                            // 实时保存当前公式类型的参数到缓存
                                                            // 延迟验证和更新，避免输入时频繁触发
                                                            saveParamChangeTimer.restart();
                                                        }
                                                    }
                                                }

                                                // 生成数据集按钮（仅在数据集配置且预设模式下显示）
                                                Rectangle {
                                                    width: detailParamView.width - 16 * 2
                                                    height: 40
                                                    color: {
                                                        if (usePresetParams) {
                                                            return Qt.rgba(0, 87 / 255, 255 / 255, 0.3);  // 禁用状态的颜色
                                                        } else {
                                                            return generateDatasetBtn.containsMouse ? Qt.rgba(0, 87 / 255, 255 / 255, 0.8) : "#0057FF";
                                                        }
                                                    }
                                                    radius: 6
                                                    visible: detailParamView.parentType === "dataset_config" && datasetMode === "generate"
                                                    opacity: usePresetParams ? 0.5 : 1.0

                                                    Text {
                                                        anchors.centerIn: parent
                                                        text: LanguageManager.generateDataset
                                                        color: "#FFFFFF"
                                                        font {
                                                            family: LanguageManager.fontFamily
                                                            pixelSize: 14
                                                            weight: Font.Medium
                                                        }
                                                    }

                                                    MouseArea {
                                                        id: generateDatasetBtn
                                                        anchors.fill: parent
                                                        hoverEnabled: !usePresetParams
                                                        cursorShape: usePresetParams ? Qt.ArrowCursor : Qt.PointingHandCursor
                                                        enabled: !usePresetParams
                                                        onClicked: {
                                                            if (!usePresetParams) {
                                                                generateDataset();
                                                            }
                                                        }
                                                    }
                                                }

                                                // 按钮下方留空间
                                                Item {
                                                    width: detailParamView.width - 16 * 2
                                                    height: 8
                                                    visible: detailParamView.parentType === "dataset_config" && datasetMode === "generate"
                                                }
                                            }
                                        }
                                    }
                                }

                                // 推理参数部分
                                Item {
                                    width: paramView.width
                                    height: 5
                                }
                                Rectangle {
                                    width: paramView.width - 16 * 2
                                    height: 1
                                    color: "#FFF"
                                    opacity: 0.1
                                    anchors.horizontalCenter: parent.horizontalCenter
                                }
                                Item {
                                    width: paramView.width
                                    height: 5
                                }
                                Text {
                                    text: LanguageManager.inferenceConfigParams
                                    color: "#FFF"
                                    font {
                                        family: LanguageManager.fontFamily
                                        pixelSize: 14
                                        weight: Font.DemiBold
                                    }
                                }
                                // 统一：标题下不再额外留 10px 间距，保持与上方一致

                                // 推理参数折叠展开列表
                                Repeater {
                                    model: paramInferenceList
                                    delegate: Column {
                                        id: perInferenceParamCol
                                        spacing: 8
                                        Rectangle {
                                            height: 30
                                            width: paramView.width
                                            Rectangle {
                                                anchors.fill: parent
                                                radius: parent.radius
                                                visible: expanded
                                                gradient: expandGradient
                                                layer.enabled: true
                                                layer.smooth: true
                                            }
                                            color: perInferenceParamTitleMouse.containsMouse ? Qt.rgba(1, 1, 1, 0.1) : "transparent"
                                            radius: 6
                                            Text {
                                                text: itemName
                                                color: "#FFF"
                                                font {
                                                    family: LanguageManager.fontFamily
                                                    pixelSize: 14
                                                    weight: Font.Normal
                                                }
                                                anchors {
                                                    left: parent.left
                                                    leftMargin: 16
                                                    right: parent.right
                                                    rightMargin: 40
                                                    verticalCenter: parent.verticalCenter
                                                }
                                                elide: Text.ElideRight
                                                maximumLineCount: 1
                                            }
                                            Image {
                                                source: "qrc:/image/rpush.png"
                                                width: 14
                                                height: 14
                                                anchors.verticalCenter: parent.verticalCenter
                                                anchors.right: parent.right
                                                anchors.rightMargin: 16
                                                rotation: expanded ? 90 : 0
                                            }
                                            MouseArea {
                                                id: perInferenceParamTitleMouse
                                                hoverEnabled: true
                                                anchors.fill: parent
                                                onClicked: {
                                                    paramInferenceList.setProperty(index, "expanded", !expanded);
                                                }
                                            }
                                        }
                                        Rectangle {
                                            id: inferenceDetailParamView
                                            property var parentType: itemType
                                            width: paramView.width
                                            height: inferenceTypeDetailCol.implicitHeight + 16
                                            color: Qt.rgba(1, 1, 1, 0.05)
                                            border.color: Qt.rgba(1, 1, 1, 0.1)
                                            visible: expanded && inferenceSubNodeMap[itemType] && inferenceSubNodeMap[itemType].length > 0
                                            radius: 6
                                            Column {
                                                id: inferenceTypeDetailCol
                                                leftPadding: 16
                                                rightPadding: 16
                                                Repeater {
                                                    model: inferenceSubNodeMap[itemType]
                                                    delegate: Menu.ParamInfo {
                                                        width: inferenceDetailParamView.width - 16 * 2
                                                        height: 62
                                                        titleName: modelData.itemName
                                                        operateType: modelData.operateType
                                                        value: modelData.value
                                                        operateIcon: modelData.operateIcon
                                                        valueHeight: 28
                                                        titlePixelSize: 12
                                                        comboxModel: modelData.operateType === "comboBox" ? modelData.menuList : []
                                                        regex: modelData.regex ? modelData.regex : ""
                                                        msgTip: modelData.tooltip ? modelData.tooltip : ""
                                                        // 使用预设时禁用参数编辑
                                                        enabled: !usePresetParams
                                                        opacity: usePresetParams ? 0.5 : 1.0
                                                        onCurValueChanged: valueInfo => {
                                                            inferenceSubNodeMap[itemType][index].value = valueInfo;
                                                            // 实时保存当前公式类型的参数到缓存
                                                            saveParamChangeTimer.restart();
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                        //滚动条
                        VerticalScrollBar {
                            anchors.right: parent.right
                            anchors.rightMargin: -15
                            anchors.top: paramView.top
                            height: paramView.height
                            scrollView: paramView
                            autoHide: true
                        }
                    }
                }
            }
            Item {
                Column {
                    anchors.fill: parent
                    leftPadding: 16
                    rightPadding: 16
                    spacing: 10
                    Item {
                        width: parent.width
                        height: 10
                    }
                    Rectangle {
                        width: parent.width - 16 * 2
                        height: 1
                        color: "#FFF"
                        opacity: 0.1
                    }
                    Item {
                        width: parent.width
                        height: 5
                    }
                    Text {
                        text: LanguageManager.moduleArea
                        color: "#FFF"
                        font {
                            family: LanguageManager.fontFamily
                            pixelSize: 14
                            weight: Font.DemiBold
                        }
                    }
                    Item {
                        width: parent.width - 16 * 2
                        height: parent.height - 95
                        Flickable {
                            id: customParamView
                            clip: true
                            anchors.fill: parent
                            boundsBehavior: Flickable.StopAtBounds
                            interactive: false
                            contentHeight: customParamCol.implicitHeight

                            // 添加鼠标滚轮支持（使用 MouseArea 以提高 Mac 平台兼容性）
                            MouseArea {
                                anchors.fill: parent
                                propagateComposedEvents: true
                                preventStealing: false

                                onWheel: function (wheel) {
                                    var delta = wheel.angleDelta.y;
                                    // Mac 触控板滚动优化：使用更小的系数来降低灵敏度
                                    var scrollAmount = delta * 0.3; // 降低灵敏度系数（0.2-0.5 之间调整）
                                    var newY = customParamView.contentY - scrollAmount;

                                    // 限制滚动范围
                                    newY = Math.max(0, Math.min(newY, customParamView.contentHeight - customParamView.height));
                                    customParamView.contentY = newY;

                                    wheel.accepted = true;
                                }

                                onPressed: function (mouse) {
                                    mouse.accepted = false;
                                }

                                onReleased: function (mouse) {
                                    mouse.accepted = false;
                                }
                            }

                            Column {
                                id: customParamCol
                                spacing: 10
                                bottomPadding: 60
                                Repeater {
                                    model: paramCustomList
                                    delegate: Column {
                                        id: perCustomParamCol
                                        spacing: 8
                                        Rectangle {
                                            height: 30
                                            width: customParamView.width
                                            Rectangle {
                                                anchors.fill: parent
                                                radius: parent.radius
                                                visible: expanded
                                                gradient: expandGradient
                                                layer.enabled: true
                                                layer.smooth: true
                                            }
                                            color: perCustomParamTitleMouse.containsMouse ? Qt.rgba(1, 1, 1, 0.1) : "transparent"
                                            radius: 6
                                            Text {
                                                text: itemName
                                                color: "#FFF"
                                                font {
                                                    family: LanguageManager.fontFamily
                                                    pixelSize: 14
                                                    weight: Font.Normal
                                                }
                                                anchors {
                                                    left: parent.left
                                                    leftMargin: 16
                                                    right: parent.right
                                                    rightMargin: 40
                                                    verticalCenter: parent.verticalCenter
                                                }
                                                elide: Text.ElideRight
                                                maximumLineCount: 1
                                            }
                                            Image {
                                                source: "qrc:/image/rpush.png"
                                                width: 14
                                                height: 14
                                                anchors.verticalCenter: parent.verticalCenter
                                                anchors.right: parent.right
                                                anchors.rightMargin: 16
                                                rotation: expanded ? 90 : 0
                                            }
                                            MouseArea {
                                                id: perCustomParamTitleMouse
                                                hoverEnabled: true
                                                anchors.fill: parent
                                                onClicked: {
                                                    paramCustomList.setProperty(index, "expanded", !expanded);
                                                }
                                            }
                                        }
                                        Rectangle {
                                            id: customDetailParamView
                                            property var parentType: itemType
                                            width: customParamView.width
                                            height: gridFlow.implicitHeight + 20
                                            color: Qt.rgba(1, 1, 1, 0.05)
                                            border.color: Qt.rgba(1, 1, 1, 0.1)
                                            visible: expanded
                                            radius: 6
                                            Column {
                                                id: customTypeDetailCol
                                                leftPadding: 16
                                                rightPadding: 16
                                            }
                                            Flow {
                                                id: gridFlow
                                                anchors.fill: parent
                                                leftPadding: 16
                                                rightPadding: 16
                                                topPadding: 16
                                                spacing: 8
                                                Repeater {
                                                    model: customSubNodeMap[itemType]
                                                    delegate: Rectangle {
                                                        id: componentItem
                                                        width: 101
                                                        height: 65 + 20
                                                        radius: 6
                                                        color: Qt.rgba(1, 1, 1, 0.1)
                                                        border.color: perCustomParamMouse.containsMouse ? Qt.rgba(1, 1, 1, 0.2) : Qt.rgba(1, 1, 1, 0.1)
                                                        scale: perCustomParamMouse.containsMouse ? 1.05 : 1.0
                                                        Image {
                                                            width: modelData.shapeType === "square" ? 65 : 101
                                                            height: 65
                                                            anchors.top: parent.top
                                                            anchors.horizontalCenter: parent.horizontalCenter
                                                            source: modelData.itemIcon
                                                            smooth: true
                                                            antialiasing: true
                                                            mipmap: true
                                                        }
                                                        Behavior on scale {
                                                            NumberAnimation {
                                                                duration: 100
                                                            }
                                                        }
                                                        Rectangle {
                                                            width: parent.width
                                                            height: 20
                                                            bottomLeftRadius: 6
                                                            bottomRightRadius: 6
                                                            color: Qt.rgba(1, 1, 1, 0.15)
                                                            anchors.bottom: parent.bottom
                                                            Text {
                                                                text: modelData.itemName
                                                                color: "#FFF"
                                                                anchors.centerIn: parent
                                                                elide: Text.ElideRight
                                                                width: parent.width
                                                                horizontalAlignment: Text.AlignHCenter
                                                                verticalAlignment: Text.AlignVCenter
                                                                leftPadding: 4
                                                                rightPadding: 4
                                                                font {
                                                                    family: LanguageManager.fontFamily
                                                                    pixelSize: 12
                                                                }
                                                            }
                                                        }
                                                        MouseArea {
                                                            id: perCustomParamMouse
                                                            anchors.fill: parent
                                                            hoverEnabled: true
                                                            cursorShape: Qt.PointingHandCursor
                                                            onPressed: {
                                                                if (globalDragPreview) {
                                                                    var globalPos = mapToItem(null, mouseX, mouseY);
                                                                    globalDragPreview.componentType = modelData.itemType;
                                                                    globalDragPreview.componentName = modelData.itemName;
                                                                    globalDragPreview.componentIcon = modelData.itemIcon;
                                                                    globalDragPreview.shapeType = modelData.shapeType;
                                                                    globalDragPreview.visible = true;
                                                                    globalDragPreview.x = globalPos.x;
                                                                    globalDragPreview.y = globalPos.y;
                                                                }
                                                            }

                                                            onReleased: {
                                                                if (globalDragPreview && globalDragPreview.visible && customCanvas) {
                                                                    var canvasPos = checkIfInCanvas(globalDragPreview.x, globalDragPreview.y);
                                                                    if (canvasPos.inCanvas) {
                                                                        componentDroppedToCanvas(globalDragPreview.componentType, globalDragPreview.componentName, globalDragPreview.componentIcon, customDetailParamView.parentType, canvasPos.x, canvasPos.y);
                                                                    }
                                                                }
                                                                if (globalDragPreview) {
                                                                    globalDragPreview.visible = false;
                                                                }
                                                            }

                                                            onPositionChanged: {
                                                                if (globalDragPreview && globalDragPreview.visible) {
                                                                    // 将坐标转换为窗口全局坐标
                                                                    var globalPos = mapToItem(null, mouseX, mouseY);
                                                                    globalDragPreview.x = globalPos.x;
                                                                    globalDragPreview.y = globalPos.y;
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                        //滚动条
                        VerticalScrollBar {
                            anchors.right: parent.right
                            anchors.rightMargin: -15
                            anchors.top: customParamView.top
                            height: customParamView.height
                            scrollView: customParamView
                            autoHide: true
                        }
                    }
                }
            }
            Item {
                // 文件页面 - 使用 FileCanvas 组件
                FileCanvas {
                    id: fileCanvas
                    anchors.fill: parent
                    anchors.margins: 8

                    onFileClicked: function (filePath, fileName) {}

                    onFolderClicked: function (folderPath, folderName) {}

                    onFileDoubleClicked: function (filePath, fileName) {
                        // 在右侧代码区显示文件内容
                        if (typeof rightPyCode !== 'undefined' && rightPyCode) {
                            rightPyCode.loadFileFromPath(filePath, fileName);
                        }
                    }
                }
            }
        }
    }

    // 当创建新任务时，清空文件树并刷新
    Connections {
        target: typeof backend !== 'undefined' ? backend : null
        function onTask_changed() {
            if (fileCanvas && currentTabIndex === 2) {
                fileCanvas.clearFileTree();
                // 可选：如果需要立即拉取新任务空文件列表
                fileCanvas.refreshFileTree();
            } else if (fileCanvas) {
                // 即使当前不在文件页，也清空，以便切换到文件页时是空
                fileCanvas.clearFileTree();
            }
        }
    }

    function setCurParamInfo(jsonStr) {
        // 兼容空字符串、对象、异常 JSON 字符串
        if (jsonStr === null || jsonStr === undefined) {
            return;
        }

        var jsonObj = null;
        try {
            if (typeof jsonStr === 'string') {
                var trimmed = jsonStr.trim();
                if (trimmed.length === 0) {
                    return;
                }
                jsonObj = JSON.parse(trimmed);
            } else if (typeof jsonStr === 'object') {
                jsonObj = jsonStr; // 已是对象
            } else {
                return;
            }
        } catch (e) {
            console.error("setCurParamInfo 解析错误:", e, "原数据:", jsonStr);
            return;
        }

        if (!jsonObj || typeof jsonObj !== 'object') {
            return;
        }

        // 兼容三种类型标识
        var t = jsonObj.type;
        if (t === "dynamic_quantum_nn" || t === "custom") {
            // 自定义模式：params 可能是对象或数组，这里仅存储引用避免报错
            try {
                if (jsonObj.params && typeof jsonObj.params === 'object') {
                    // 若为对象可转 Map；若为数组则跳过 Map 转换
                    if (!Array.isArray(jsonObj.params)) {
                        customMap = new Map(Object.entries(jsonObj.params));
                    }
                }
            } catch (e1) {
                console.warn('custom 参数处理失败:', e1);
            }
        } else if (t === "qDeepOnet" || t === "qdeeponet") {
            try {
                templateMap = new Map(Object.entries(jsonObj.params || {}));
                var newSubNodeMap = JSON.parse(JSON.stringify(subNodeMap));
                var newInferenceSubNodeMap = JSON.parse(JSON.stringify(inferenceSubNodeMap));

                if (jsonObj.params) {
                    // 更新训练参数
                    for (var i = 0; i < paramTemplateList.count; i++) {
                        updatesubNodeMap(paramTemplateList.get(i).itemType, jsonObj.params, newSubNodeMap);
                    }
                    subNodeMap = newSubNodeMap;

                    // 更新推理参数
                    if (jsonObj.params.inference_layer) {
                        for (var j = 0; j < paramInferenceList.count; j++) {
                            updateInferenceSubNodeMap(paramInferenceList.get(j).itemType, jsonObj.params.inference_layer, newInferenceSubNodeMap);
                        }
                        inferenceSubNodeMap = newInferenceSubNodeMap;
                    }
                }
            } catch (e2) {
                console.warn('template 参数处理失败:', e2);
            }
        }
    }

    function updatesubNodeMap(itemType, jsonObj, mapToUpdate) {
        if (!mapToUpdate[itemType] || !jsonObj[itemType]) {
            return;
        }
        for (var i = 0; i < mapToUpdate[itemType].length; i++) {
            var subType = mapToUpdate[itemType][i].itemType;
            if (jsonObj[itemType][subType] !== undefined) {
                mapToUpdate[itemType][i].value = jsonObj[itemType][subType];
            }
        }
    }

    function updateInferenceSubNodeMap(itemType, inferenceJsonObj, mapToUpdate) {
        if (!mapToUpdate[itemType]) {
            return;
        }
        for (var i = 0; i < mapToUpdate[itemType].length; i++) {
            var subType = mapToUpdate[itemType][i].itemType;
            if (inferenceJsonObj[subType] !== undefined) {
                mapToUpdate[itemType][i].value = inferenceJsonObj[subType];
            }
        }
    }

    function updateParamInfoByTaskChanged() {
        if (typeof backend !== 'undefined') {
            backend.load_task_config_by_mode_slot(selctedTemplate);
        }
    }

    // 更新测试函数选项（现已改为输入框，此函数保留但简化）
    function updateTestFunctionOptions() {
        try {
            // 测试函数已改为自由输入框，保持默认值为 "sin(pi*x)"
            var newInferenceSubNodeMap = JSON.parse(JSON.stringify(inferenceSubNodeMap));

            // 更新测试函数的默认值（如果需要）
            if (newInferenceSubNodeMap["test_config"] && newInferenceSubNodeMap["test_config"].length > 0) {
                var testFunctionItem = newInferenceSubNodeMap["test_config"][0];
                if (testFunctionItem && testFunctionItem.itemType === "test_function")
                // 保持用户输入的值，不覆盖
                {}
            }

            // 重新赋值整个对象来触发UI更新
            inferenceSubNodeMap = newInferenceSubNodeMap;
        } catch (error) {
            console.error("更新测试函数配置时出错:", error);
        }
    }

    // 保存当前参数到缓存
    function saveCurrentParams(formulaType) {
        try {
            if (!selctedTemplate || !formulaType) {
                return;
            }

            // 如果启用了"使用预设"，不保存参数到缓存
            if (usePresetParams) {
                return;
            }

            // 深拷贝当前参数
            var savedParams = {};
            for (var groupKey in subNodeMap) {
                savedParams[groupKey] = {};
                var groupItems = subNodeMap[groupKey];
                for (var i = 0; i < groupItems.length; i++) {
                    var itemType = groupItems[i].itemType;
                    savedParams[groupKey][itemType] = groupItems[i].value;
                }
            }

            // 同时保存推理参数
            savedParams.inference_layer = {};
            for (var inferenceGroupKey in inferenceSubNodeMap) {
                var inferenceGroupItems = inferenceSubNodeMap[inferenceGroupKey];
                for (var j = 0; j < inferenceGroupItems.length; j++) {
                    var inferenceItemType = inferenceGroupItems[j].itemType;
                    savedParams.inference_layer[inferenceItemType] = inferenceGroupItems[j].value;
                }
            }

            // 保存到缓存对象
            var cache = userModifiedParams;
            cache[formulaType] = savedParams;
            userModifiedParams = cache;
        } catch (e) {
            console.error("保存参数失败:", e);
        }
    }

    // 加载公式类型对应的参数
    // forceUseDefaults: 可选参数，明确指定是否强制使用默认值（用于"使用预设"按钮）
    function loadFormulaParams(formulaType, forceUseDefaults) {
        try {
            if (!selctedTemplate) {
                return;
            }

            // 检查是否有用户修改的参数
            var userParams = userModifiedParams[formulaType];
            var defaults = formulaDefaultsMap[formulaType];

            if (!defaults) {
                return;
            }

            var newSubNodeMap = JSON.parse(JSON.stringify(subNodeMap));

            // 如果没有明确指定 forceUseDefaults，则使用全局的 usePresetParams
            var shouldUseDefaults = (forceUseDefaults !== undefined) ? forceUseDefaults : usePresetParams;

            // 遍历所有参数组
            for (var groupKey in newSubNodeMap) {
                var groupItems = newSubNodeMap[groupKey];
                var groupDefaults = defaults[groupKey] || {};
                var groupUserParams = userParams ? (userParams[groupKey] || {}) : {};

                for (var i = 0; i < groupItems.length; i++) {
                    var itemType = groupItems[i].itemType;
                    var oldValue = groupItems[i].value;

                    // 如果启用了"使用预设"，只使用默认值；否则优先使用用户修改的值
                    if (shouldUseDefaults) {
                        // 使用预设时，只加载默认值
                        if (groupDefaults[itemType] !== undefined) {
                            groupItems[i].value = groupDefaults[itemType];
                        }
                    } else {
                        // 未使用预设时，优先使用用户修改的值，其次使用默认值
                        if (groupUserParams[itemType] !== undefined) {
                            groupItems[i].value = groupUserParams[itemType];
                        } else if (groupDefaults[itemType] !== undefined) {
                            groupItems[i].value = groupDefaults[itemType];
                        }
                    }

                    // 特别处理公式参数：更新名称
                    if (groupKey === "formula_params" && itemType === "formula_param_value") {
                        groupItems[i].itemName = formulaParamNameMap[formulaType] || "公式参数";
                    }
                }
            }

            subNodeMap = newSubNodeMap;

            // 根据离散化点数自动更新分支输入大小
            if (newSubNodeMap["dataset_config"] && newSubNodeMap["dataset_config"][2]) {
                var discretizationPoints = newSubNodeMap["dataset_config"][2].value;
                if (newSubNodeMap["input_layer"] && newSubNodeMap["input_layer"][0]) {
                    newSubNodeMap["input_layer"][0].value = discretizationPoints;
                    subNodeMap = newSubNodeMap;
                }
            }

            // 加载推理参数
            if (shouldUseDefaults) {
                // 使用预设时，强制恢复推理参数为默认值
                var newInferenceSubNodeMap = JSON.parse(JSON.stringify(inferenceSubNodeMap));
                for (var inferenceGroupKey in newInferenceSubNodeMap) {
                    var inferenceGroupItems = newInferenceSubNodeMap[inferenceGroupKey];
                    for (var j = 0; j < inferenceGroupItems.length; j++) {
                        var inferenceItemType = inferenceGroupItems[j].itemType;
                        // 强制恢复为默认值
                        if (inferenceItemType === "test_function") {
                            inferenceGroupItems[j].value = "sin(pi*x)";
                        }
                    }
                }
                inferenceSubNodeMap = newInferenceSubNodeMap;
            } else if (userParams && userParams.inference_layer) {
                var newInferenceSubNodeMap = JSON.parse(JSON.stringify(inferenceSubNodeMap));
                for (var inferenceGroupKey in newInferenceSubNodeMap) {
                    var inferenceGroupItems = newInferenceSubNodeMap[inferenceGroupKey];
                    for (var j = 0; j < inferenceGroupItems.length; j++) {
                        var inferenceItemType = inferenceGroupItems[j].itemType;
                        if (userParams.inference_layer[inferenceItemType] !== undefined) {
                            inferenceGroupItems[j].value = userParams.inference_layer[inferenceItemType];
                        }
                    }
                }
                inferenceSubNodeMap = newInferenceSubNodeMap;
            }
        } catch (e) {
            console.error("加载公式参数失败:", e);
        }
    }

    // 按公式类型应用对应默认参数到 subNodeMap（已废弃，保留以兼容旧代码）
    function applyFormulaDefaults(formulaType) {
    // 此函数已被 loadFormulaParams 替代
    }

    // 根据文件类型获取对应图标
    function getFileIcon(fileType) {
        switch (fileType) {
        case "Python":
            return "qrc:/image/icon-python@2x.png";
        case "JSON":
            return "qrc:/image/icon-json@2x.png";
        case "PyTorch Model":
            return "qrc:/image/icon-unknown@2x.png";
        case "NumPy Archive":
        case "NumPy Array":
            return "qrc:/image/icon-unknown@2x.png";
        case "Text":
            return "qrc:/image/icon-text@2x.png";
        case "Markdown":
            return "qrc:/image/icon-Markdown@2x.png";
        case "YAML":
            return "qrc:/image/icon-unknown@2x.png";
        case "Image":
        case "PNG":
        case "JPG":
        case "JPEG":
            return "qrc:/image/icon-picture@2x.png";
        case "PDF":
            return "qrc:/image/icon-pdf@2x.png";
        case "CSV":
            return "qrc:/image/icon-text@2x.png";
        case "Log":
            return "qrc:/image/icon-text@2x.png";
        default:
            return "qrc:/image/icon-unknown@2x.png";
        }
    }

    // 加载文件列表
    function loadFileList() {
        // 通知 FileCanvas 组件刷新文件树
        if (currentTabIndex === 2 && fileCanvas) {
            fileCanvas.refreshFileTree();
        }
    }

    // 重置参数到默认值（当关闭最后一个任务时）
    function resetToDefaults() {
        try {
            // 恢复默认公式类型
            selectedFormulaType = "Heat";

            // 应用默认参数
            applyFormulaDefaults(selectedFormulaType);

            // 更新测试函数选项
            updateTestFunctionOptions();

            // 清空文件列表
            if (fileCanvas && typeof fileCanvas.clearFileTree === 'function') {
                fileCanvas.clearFileTree();
            }
        } catch (e) {
            console.error("重置参数失败:", e);
        }
    }

    // 收集当前参数并生成对应的JSON配置
    function collectParameters() {
        try {
            var configData = {};

            if (selctedTemplate) {
                // 模板模式：生成qDeepOnet配置
                configData.type = "qDeepOnet";
                // 直接使用首字母大写的公式类型
                configData.formula_type = selectedFormulaType;  // 添加公式类型（首字母大写格式）
                configData.params = {
                    dataset_config: {},
                    input_layer: {},
                    quantum_layer: {},
                    nn_layer: {},
                    training_config: {},
                    formula_params: {},
                    inference_layer: {}
                };

                // 收集各个分组的参数
                for (var groupKey in subNodeMap) {
                    var groupItems = subNodeMap[groupKey];
                    for (var i = 0; i < groupItems.length; i++) {
                        var item = groupItems[i];
                        var value = item.value;

                        // 根据参数类型进行数据转换
                        if (item.itemType === "n_qubits" || item.itemType === "n_branch_layers" || item.itemType === "n_trunk_layers" || item.itemType === "n_hidden_layers" || item.itemType === "branch_input_size" || item.itemType === "trunk_input_size" || item.itemType === "train_samples" || item.itemType === "test_samples" || item.itemType === "discretization_points" || item.itemType === "train_sampling_points" || item.itemType === "test_sampling_points" || item.itemType === "batch_size" || item.itemType === "epochs") {
                            value = parseInt(value) || 0;
                        } else if (item.itemType === "init_coff" || item.itemType === "scale" || item.itemType === "learning_rate" || item.itemType === "formula_param_value") {
                            value = parseFloat(value) || 0.0;
                        } else if (item.itemType === "use_TF") {
                            value = (value === "True" || value === true);
                        }

                        // 特殊处理 dataset_upload_path：根据 datasetMode 决定是否使用上传路径
                        if (item.itemType === "dataset_upload_path") {
                            // 如果是"生成"模式，强制设置为空字符串
                            if (datasetMode === "generate") {
                                value = "";
                            } else
                            // 如果是"上传"模式，使用用户选择的路径
                            {}
                        }

                        // 分配到对应的分组
                        if (groupKey === "dataset_config") {
                            configData.params.dataset_config[item.itemType] = value;
                        } else if (groupKey === "input_layer") {
                            configData.params.input_layer[item.itemType] = value;
                        } else if (groupKey === "quantum_layer") {
                            configData.params.quantum_layer[item.itemType] = value;
                        } else if (groupKey === "nn_layer") {
                            configData.params.nn_layer[item.itemType] = value;
                        } else if (groupKey === "training_config") {
                            configData.params.training_config[item.itemType] = value;
                        } else if (groupKey === "formula_params") {
                            configData.params.formula_params[item.itemType] = value;
                        }
                    }
                }

                // 收集推理参数
                for (var inferenceGroupKey in inferenceSubNodeMap) {
                    var inferenceGroupItems = inferenceSubNodeMap[inferenceGroupKey];
                    for (var j = 0; j < inferenceGroupItems.length; j++) {
                        var inferenceItem = inferenceGroupItems[j];
                        var inferenceValue = inferenceItem.value;

                        // 根据参数类型进行数据转换
                        if (inferenceItem.itemType === "test_data_size" || inferenceItem.itemType === "test_batch_size") {
                            inferenceValue = parseInt(inferenceValue) || 0;
                        } else if (inferenceItem.itemType === "save_results") {
                            inferenceValue = (inferenceValue === "True" || inferenceValue === true);
                        }

                        // 将推理参数添加到inference_layer中
                        configData.params.inference_layer[inferenceItem.itemType] = inferenceValue;
                    }
                }
            } else {
                // 自定义模式：生成custom配置
                configData.type = "custom";
                configData.params = {
                    n_qubits: 4,
                    batch_size: 2,
                    embedding_type: "AmplitudeEmbedding",
                    layer_type: "StronglyEntanglingLayers",
                    measurement_ops: "qml.probs(wires=[i for i in range(4)])",
                    n_layers: 1,
                    repeat_times: 1
                };

                // 这里可以根据自定义界面的实际控件来收集参数
                // 目前使用默认值，后续可以扩展
            }

            return JSON.stringify(configData, null, 2);
        } catch (error) {
            console.error("收集参数时出错:", error);
            return "";
        }
    }

    // 检查坐标是否在CustomCanvas绘制区域内
    function checkIfInCanvas(globalX, globalY) {
        if (!customCanvas) {
            return {
                inCanvas: false,
                x: 0,
                y: 0
            };
        }

        try {
            // 直接获取CustomCanvas的绘制区域引用
            var drawingCanvasArea = customCanvas.children[0].children[0].children[0]; // customContent -> customSplitView -> drawingCanvasArea

            if (!drawingCanvasArea) {
                return {
                    inCanvas: false,
                    x: 0,
                    y: 0
                };
            }

            // 将全局坐标转换为drawingCanvasArea的本地坐标
            var localPos = mapToItem(drawingCanvasArea, globalX, globalY - 60);

            // 检查是否在绘制区域边界内
            var inCanvas = (localPos.x >= 0 && localPos.y >= 0 && localPos.x <= drawingCanvasArea.width && localPos.y <= drawingCanvasArea.height);

            if (inCanvas) {
                return {
                    inCanvas: true,
                    x: localPos.x,
                    y: localPos.y
                };
            }
        } catch (error) {
            console.error("checkIfInCanvas 错误:", error);
        }

        return {
            inCanvas: false,
            x: 0,
            y: 0
        };
    }

    // 更新分支输入大小（根据函数离散化点数自动设置）
    function updateBranchInputSize(discretizationPoints) {
        try {
            var numPoints = parseInt(discretizationPoints) || 0;
            if (numPoints > 0 && subNodeMap["input_layer"] && subNodeMap["input_layer"][0]) {
                var currentValue = subNodeMap["input_layer"][0].value;
                var newValue = numPoints.toString();

                // 只在值真正变化时才更新
                if (currentValue !== newValue) {
                    subNodeMap["input_layer"][0].value = newValue;
                    // 触发UI更新（使用深拷贝重新赋值）
                    var newSubNodeMap = JSON.parse(JSON.stringify(subNodeMap));
                    subNodeMap = newSubNodeMap;
                }
            }
        } catch (error) {
            console.error("更新分支输入大小失败:", error);
        }
    }

    // 验证采样点数限制
    function validateSamplingPoints() {
        try {
            var datasetConfig = subNodeMap["dataset_config"];
            if (!datasetConfig || datasetConfig.length < 5) {
                return;
            }

            var discretizationPoints = parseInt(datasetConfig[2].value) || 0;
            var trainSamplingPoints = parseInt(datasetConfig[3].value) || 0;
            var testSamplingPoints = parseInt(datasetConfig[4].value) || 0;

            var maxSamplingPoints = discretizationPoints * discretizationPoints;
            var needsUpdate = false;

            // 检查训练采样点数
            if (trainSamplingPoints > maxSamplingPoints) {
                console.warn("Training sampling points (" + trainSamplingPoints + ") exceeds limit (" + maxSamplingPoints + ")");
                // 自动修正为最大值
                subNodeMap["dataset_config"][3].value = maxSamplingPoints.toString();
                needsUpdate = true;
            }

            // 检查测试采样点数
            if (testSamplingPoints > maxSamplingPoints) {
                console.warn("Test sampling points (" + testSamplingPoints + ") exceeds limit (" + maxSamplingPoints + ")");
                // 自动修正为最大值
                subNodeMap["dataset_config"][4].value = maxSamplingPoints.toString();
                needsUpdate = true;
            }

            // 只在有修正时才刷新UI（使用深拷贝重新赋值）
            if (needsUpdate) {
                var newSubNodeMap = JSON.parse(JSON.stringify(subNodeMap));
                subNodeMap = newSubNodeMap;
            }
        } catch (error) {
            console.error("Validation error:", error);
        }
    }

    // 生成数据集函数
    function generateDataset() {
        try {
            // 收集数据集配置参数
            var datasetConfig = subNodeMap["dataset_config"];
            var formulaParams = subNodeMap["formula_params"];

            if (!datasetConfig || !formulaParams) {
                console.error("参数配置不完整");
                return;
            }

            // 验证采样点数限制
            validateSamplingPoints();

            // 构建参数对象
            var params = {
                num_train: parseInt(datasetConfig[0].value) || 1000  // 训练样本数
                ,
                num_test: parseInt(datasetConfig[1].value) || 1000   // 测试样本数
                ,
                num_points: parseInt(datasetConfig[2].value) || 100  // 离散化点数
                ,
                train_sample_num: parseInt(datasetConfig[3].value) || 10  // 训练采样点数
                ,
                test_sample_num: parseInt(datasetConfig[4].value) || 100  // 测试采样点数
                ,
                length_scale: 0.2  // 默认长度尺度
                ,
                a: parseFloat(formulaParams[0].value) || 0.025  // 扩散系数
                ,
                formula_type: selectedFormulaType  // 当前选中的公式类型
            };

            // 调用后端生成数据集代码
            if (typeof backend !== 'undefined' && backend.generate_dataset_code) {
                backend.generate_dataset_code(JSON.stringify(params));
            } else {
                console.error("后端接口不可用");
            }
        } catch (error) {
            console.error("生成数据集失败:", error);
        }
    }
}
