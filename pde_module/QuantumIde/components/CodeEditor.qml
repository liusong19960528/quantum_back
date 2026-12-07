import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Qt5Compat.GraphicalEffects
import "../../UI/commonUI"
import ".."
Item {
    id: codeEditorRoot
    anchors.fill: parent
    signal closeWidget()
    signal focusNewItem(int row)
    
    // 保存可视化配置到parameters.json
    function saveVisualizedConfigToJson() {
        if (!algorithmPath || algorithmPath.length === 0) {
            console.log("Algorithm path is empty, cannot save visualized config")
            return false
        }

        try {
            var equationObj = {
                equation: {
                    equation: {}
                },
                boundaryCondition:[],
                discreteFormat:[],
                initialCondition:[],
                hamiltonian:[]
            }
            var currentEquationId = ""  // 存储当前方程ID

            // 遍历equationInfoList构建JSON对象
            for(var i = 0; i < equationInfoList.count; i++)
            {
                if(equationInfoList.get(i).itemType === "equation")
                {
                    var subItems = equationInfoList.get(i).subItems.get(0).subItems
                    for(var j = 0; j < subItems.count; j++)
                    {
                        if(subItems.get(j).itemType === "latex_display")
                        {
                            continue
                        }
                        if(subItems.get(j).itemType === "type")
                        {
                            currentEquationId = subItems.get(j).value  // 保存方程ID
                            equationObj.type = subItems.get(j).value
                            equationObj.equation[subItems.get(j).itemType] = "equation_" + subItems.get(j).value
                            continue
                        }
                        equationObj.equation[subItems.get(j).itemType] = subItems.get(j).value
                    }
                    equationObj.equation["customEquationPath"] = codeEditorRoot.algorithmPath
                    // 保存选中的分组
                    if (selectedGroupIndex && selectedGroupIndex.length > 0) {
                        equationObj.equation["groupIndex"] = selectedGroupIndex
                    }
                }
                else if(equationInfoList.get(i).itemType === "equation parameter")
                {
                    var par_fix = []
                    var subItems = equationInfoList.get(i).subItems
                    for(var j = 0; j < subItems.count; j++)
                    {
                        var parameterObj ={}
                        var parameters = subItems.get(j).subItems

                        for(var k = 0; k < parameters.count; k++)
                        {
                            if(parameters.get(k).itemType === "name")
                            {
                                parameterObj.name = parameters.get(k).value
                            }
                            else if(parameters.get(k).itemType === "description")
                            {
                                parameterObj.description = parameters.get(k).value
                            }
                            else if(parameters.get(k).itemType === "value")
                            {
                                parameterObj.value = parameters.get(k).value
                            }
                            else if(parameters.get(k).itemType === "help")
                            {
                                parameterObj.help = parameters.get(k).value
                            }
                        }
                        par_fix.push(parameterObj)
                    }
                    equationObj.equation.par_fix = par_fix
                }
                else if(equationInfoList.get(i).itemType === "custom function")
                {
                    var par_func = []
                    var subItems = equationInfoList.get(i).subItems
                    for(var j = 0; j < subItems.count; j++)
                    {
                        var funcObj = {}
                        var parameters = subItems.get(j).subItems

                        for(var k = 0; k < parameters.count; k++)
                        {
                            if(parameters.get(k).itemType === "name")
                            {
                                funcObj.name = parameters.get(k).value
                            }
                            else if(parameters.get(k).itemType === "description")
                            {
                                funcObj.description = parameters.get(k).value
                            }
                            else if(parameters.get(k).itemType === "value")
                            {
                                funcObj.value = parameters.get(k).value
                            }
                            else if(parameters.get(k).itemType === "help")
                            {
                                funcObj.help = parameters.get(k).value
                            }
                        }

                        // 处理函数参数
                        var funcParams = subItems.get(j).functionParameters
                        if(funcParams && funcParams.count > 0)
                        {
                            funcObj.par = []
                            for(var l = 0; l < funcParams.count; l++)
                            {
                                var paramObj = {}
                                var parameters = funcParams.get(l).parameters
                                for(var m = 0; m < parameters.count; m++)
                                {
                                    if(parameters.get(m).itemType === "name")
                                    {
                                        paramObj.name = parameters.get(m).value
                                    }
                                    else if(parameters.get(m).itemType === "value")
                                    {
                                        paramObj.value = parameters.get(m).value
                                    }
                                }
                                funcObj.par.push(paramObj)
                            }
                        }
                        par_func.push(funcObj)
                    }
                    equationObj.equation.par_func = par_func
                }
                else if(equationInfoList.get(i).itemType === "hamiltonian")
                {
                    var hamiltonianArray = []
                    var subItems = equationInfoList.get(i).subItems
                    for(var j = 0; j < subItems.count; j++)
                    {
                        var hamiltonianObj = {}
                        var parameters = subItems.get(j).subItems

                        for(var k = 0; k < parameters.count; k++)
                        {
                            if(parameters.get(k).itemType === "type")
                            {
                                hamiltonianObj.type = "hamiltonian_" + parameters.get(k).value
                            }
                            else if(parameters.get(k).itemType === "name")
                            {
                                hamiltonianObj.name = parameters.get(k).value
                            }
                            else if(parameters.get(k).itemType === "latex")
                            {
                                hamiltonianObj.latex = parameters.get(k).value
                            }
                            else if(parameters.get(k).itemType === "description")
                            {
                                hamiltonianObj.description = parameters.get(k).value
                            }
                        }

                        // 处理导数信息
                        var derivatives = subItems.get(j).derivatives
                        if(derivatives && derivatives.count > 0)
                        {
                            hamiltonianObj.derivative = []
                            for(var l = 0; l < derivatives.count; l++)
                            {
                                var derivativeObj = {}
                                var parameters = derivatives.get(l).parameters
                                for(var m = 0; m < parameters.count; m++)
                                {
                                    if(parameters.get(m).itemType === "parameter_indicator")
                                    {
                                        derivativeObj.parameter_indicator = parameters.get(m).value
                                    }
                                    else if(parameters.get(m).itemType === "parameter_coefficient")
                                    {
                                        derivativeObj.parameter_coefficient = parameters.get(m).value
                                    }
                                }
                                hamiltonianObj.derivative.push(derivativeObj)
                            }
                        }
                        hamiltonianArray.push(hamiltonianObj)
                    }
                    equationObj.hamiltonian = hamiltonianArray
                }
            }

            // 处理边界条件
            var selectedBoundaryConditions = []
            for(var i = 0; i < boundaryConditionModel.count; i++)
            {
                if(boundaryConditionModel.get(i).selected)
                {
                    try
                    {
                        var boundaryJson = JSON.parse(boundaryConditionModel.get(i).jsonStr)
                        selectedBoundaryConditions.push(boundaryJson)
                    }
                    catch(e)
                    {
                        console.log("Error parsing boundary condition JSON:", e)
                    }
                }
            }
            equationObj.boundaryCondition = selectedBoundaryConditions

            // 处理离散格式
            var selectedDiscreteFormats = []
            for(var i = 0; i < discreteFormatModel.count; i++)
            {
                if(discreteFormatModel.get(i).selected)
                {
                    try
                    {
                        var discreteJson = JSON.parse(discreteFormatModel.get(i).jsonStr)
                        selectedDiscreteFormats.push(discreteJson)
                    }
                    catch(e)
                    {
                        console.log("Error parsing discrete format JSON:", e)
                    }
                }
            }
            equationObj.discreteFormat = selectedDiscreteFormats

            // 处理初始条件
            for(var i = 0; i < initialConditions.count; i++)
            {
                if(initialConditions.get(i).itemType === "initial condition")
                {
                    var initialObj = {}
                    var subItems = initialConditions.get(i).subItems.get(0).subItems

                    for(var j = 0; j < subItems.count; j++)
                    {
                        if(subItems.get(j).itemType === "latex_display")
                        {
                            continue
                        }
                        if(subItems.get(j).itemType === "type")
                        {
                            initialObj.type = "initialCondition_" + subItems.get(j).value
                        }
                        else
                        {
                            initialObj[subItems.get(j).itemType] = subItems.get(j).value
                        }
                    }
                    equationObj.initialCondition.push(initialObj)
                }
                else if(initialConditions.get(i).itemType === "custom function")
                {
                    var subItems = initialConditions.get(i).subItems
                    for(var j = 0; j < subItems.count; j++)
                    {
                        var funcObj = {}
                        var parameters = subItems.get(j).subItems

                        for(var k = 0; k < parameters.count; k++)
                        {
                            if(parameters.get(k).itemType === "name")
                            {
                                funcObj.name = parameters.get(k).value
                            }
                            else if(parameters.get(k).itemType === "description")
                            {
                                funcObj.description = parameters.get(k).value
                            }
                            else if(parameters.get(k).itemType === "value")
                            {
                                funcObj.value = parameters.get(k).value
                            }
                            else if(parameters.get(k).itemType === "help")
                            {
                                funcObj.help = parameters.get(k).value
                            }
                        }

                        // 处理函数参数
                        var funcParams = subItems.get(j).functionParameters
                        if(funcParams && funcParams.count > 0)
                        {
                            funcObj.par = []
                            for(var l = 0; l < funcParams.count; l++)
                            {
                                var paramObj = {}
                                var parameters = funcParams.get(l).parameters
                                for(var m = 0; m < parameters.count; m++)
                                {
                                    if(parameters.get(m).itemType === "name")
                                    {
                                        paramObj.name = parameters.get(m).value
                                    }
                                    else if(parameters.get(m).itemType === "value")
                                    {
                                        paramObj.value = parameters.get(m).value
                                    }
                                }
                                funcObj.par.push(paramObj)
                            }
                        }

                        // 查找对应的初始条件并添加函数
                        for(var initIndex = 0; initIndex < equationObj.initialCondition.length; initIndex++)
                        {
                            if(!equationObj.initialCondition[initIndex].par_func)
                            {
                                equationObj.initialCondition[initIndex].par_func = []
                            }
                            equationObj.initialCondition[initIndex].par_func.push(funcObj)
                        }
                    }
                }
            }

            // 保存到parameters.json文件
            var paramsPath = joinPath(algorithmPath, "parameters.json")
            var jsonContent = JSON.stringify(equationObj, null, 2)
            var success = backend.writeFile(paramsPath, jsonContent)

            if (success) {
                console.log("Visualized config saved to parameters.json successfully")
                return currentEquationId  // 返回方程ID用于后续检查
            } else {
                console.log("Failed to save visualized config to parameters.json")
                return ""
            }

        } catch (error) {
            console.log("Error saving visualized config:", error)
            return ""
        }
    }

    // 检查自定义算法的统一函数
    function checkCustomAlgorithmStatus() {
        // 重置状态
        codeEditorRoot.hasCustomAlgorithm = false

        if (!algorithmPath || algorithmPath.length === 0) {
            console.log("Algorithm path is empty")
            return false
        }

        var paramsPath = joinPath(algorithmPath, "parameters.json")
        var equationId = ""

        // 首先检查parameters.json是否存在且有内容
        if (backend.pathExists(paramsPath)) {
            var jsonContent = backend.readFile(paramsPath)
            if (jsonContent && jsonContent.length > 0) {
                try {
                    var jsonData = JSON.parse(jsonContent)
                    if (jsonData.equation && jsonData.equation.type) {
                        // 获取方程ID（去掉前缀）
                        equationId = jsonData.equation.type.replace(/^equation_/, "")
                    }
                } catch (error) {
                    console.log("Error parsing parameters.json:", error)
                }
            }
        }
        if (!isNewlyCreated && (!equationId || equationId.length === 0)) 
        {          
            equationId = saveVisualizedConfigToJson()
        } 
        else if (isNewlyCreated) 
        {
            
        }
        // 检查是否存在对应的.py文件
        if (equationId && equationId.length > 0) {
            var expectedPyFileName = equationId + ".py"
            var pyFilePath = joinPath(algorithmPath, expectedPyFileName)

            if (backend && backend.pathExists(pyFilePath)) {
                codeEditorRoot.hasCustomAlgorithm = true              
                return true
            } else {
                console.log("No custom algorithm file found for:", equationId)
            }
        } else {
            console.log("No valid equationId available")
        }

        return false
    }

    // 删除整个工程文件夹的函数
    function cleanupProjectFolder()
    {
        if (!algorithmPath || algorithmPath.length === 0) {
            return
        }
        if (!backend) {
            return
        }
        if (!isNewlyCreated) {
            return
        }

        if (hasSuccessfullyApplied) {
            return
        }
                      
        try {
            // 检查文件夹是否存在
            if (!backend.pathExists(algorithmPath)) {            
                return
            }
            
            // 首先关闭所有打开的文件
            openFiles = []
            currentTabIndex = -1
                                
            var folderDeleted = false
            
            if (backend.removeDirectory) {              
                try {
                    folderDeleted = backend.removeDirectory(algorithmPath)                 
                } catch (e) {
                    console.log("removeDirectory failed:", e)
                }
            } else {
                console.log("removeDirectory method not available")
            }
            
            if (folderDeleted) {
                console.log("Successfully cleaned up project folder:", algorithmPath)
            } else {              
                
                // 删除文件夹中的所有文件
                var files = backend.getPythonFiles(algorithmPath) || []            
                for (var i = 0; i < files.length; i++) {
                    var filePath = joinPath(algorithmPath, files[i])
                    if (backend.pathExists(filePath)) {                      
                        backend.deleteFile(filePath)
                    }
                }
                
                // 删除其他常见文件
                var commonFiles = ["parameters.json", "README.md", "base_plugin.py"]
                for (var j = 0; j < commonFiles.length; j++) {
                    var commonFilePath = joinPath(algorithmPath, commonFiles[j])
                    if (backend.pathExists(commonFilePath)) {
                        console.log("Deleting common file:", commonFilePath)
                        backend.deleteFile(commonFilePath)
                    }
                }
                
                // 尝试删除空文件夹
                if (backend.removeEmptyDirectory) {
                    console.log("Trying to remove empty directory")
                    var emptyDirDeleted = backend.removeEmptyDirectory(algorithmPath)
                    console.log("removeEmptyDirectory result:", emptyDirDeleted)                 
                } 
            }
            
        } catch (error) {
            console.log("Error during cleanup:", error)
        }
        
        // 清空algorithmPath
        algorithmPath = ""
    }
    
    // 监听closeWidget信号，在关闭时清理整个工程文件夹
    onCloseWidget: {      
        cleanupProjectFolder()
    }
    
    // 组件销毁时也进行清理，作为备选方案
    Component.onDestruction: {       
        cleanupProjectFolder()
    }   
   
    ListModel
    {
        id:fileModel      
    }
    ListModel
    {
        id:pythonVersionModel        
    }
    ListModel
    {
        id:paramTypeModel
        ListElement
        {
            itemName:qsTr("group management") // 分组管理
            selected:false
            itemType:"groupManagement"
        }
        ListElement
        {
            itemName:qsTr("equation type") // 方程类型
            selected:true
            itemType:"equation"
        }
        ListElement
        {
            itemName:qsTr("boundary condition") // 边界条件
            selected:false            
            itemType:"boundaryCondition"
        }
        ListElement
        {
            itemName: qsTr("initial condition")// 初始条件
            selected:false           
            itemType:"initialCondition"
        }       
        ListElement
        {
            itemName:qsTr("discrete format") // 离散格式
            selected:false           
            itemType:"discreteFormat"
        }
    }
    ListModel
    {
        id:boundaryConditionModel
    }
    ListModel
    {
        id:discreteFormatModel
    }
    ListModel
    {
        id:groupModel
    }
    property string currentParamType: "equation"
    property string selectedGroupIndex: ""  // 用户选中的单个分组（单选）
    property string currentSetupFile: "setup-0.json"  // 当前的setup文件名
    property var groupDataCache: ({})  // 缓存所有setup文件的分组数据
    ListModel 
    {
        id: equationInfoList
        ListElement {
            itemType: "equation"
            itemName: qsTr("equation type") // 方程类型
            subItems: [
                ListElement {
                    subItems: [
                        ListElement {
                            itemType: "type"
                            title: qsTr("equation id *") // 方程ID
                            placeholder: qsTr("please input,such as: 'heat2D'")   // 请输入，例如：'heat2D'
                            operateType: "textInput"
                            value: ""                
                            errorText: qsTr("please input letters, numbers, and underscores,not start with a number.") // 请输入字母、数字和下划线，不能以数字开头
                            regex: "^[a-zA-Z_][a-zA-Z0-9_]*$"
                            forceError: false
                        },
                        ListElement {
                            itemType: "name"
                            title: qsTr("equation name *") // 方程名称
                            placeholder: qsTr("please input,such as:'2D heat equation'")   // 请输入，例如：'二维热传导方程'
                            operateType: "textInput"
                            value: ""                
                            errorText: qsTr("please not input special characters.") // 请勿输入特殊字符
                            regex: "^[a-zA-Z0-9\u4e00-\u9fa5\s_-]+$"
                            forceError: false
                        },
                        ListElement {
                            itemType: "latex"
                            title: qsTr("Latex expression *") // latex 表达式
                            placeholder: qsTr("please input,such as: 'u_t = u_xx'")   // 请输入，例如：'u_t = u_xx'
                            operateType: "textInput"
                            value: ""                           
                            errorText: qsTr("please input latex expression.") // 请输入latex表达式
                            regex: "^(?!\\s*$).+"
                            forceError: false
                        },
                        ListElement {
                            itemType: "latex_display"
                            title: qsTr("Preview results") // 预览结果
                            placeholder: ""   // 
                            operateType: "latexDisplay"
                            value: ""                
                            errorText: ""
                            regex: ""
                            forceError: false
                        }
                    ]
                }
            ]
        }
        ListElement {
            itemType: "hamiltonian" // 哈密顿量
            itemName: qsTr("preprocessing") // 预处理
            subItems: [
                ListElement {
                    itemType: ""
                    itemName: qsTr("preprocessing method") // 预处理方法
                    derivativeTitle: qsTr("preprocessing derivative") // 导数
                    subItems: [
                        ListElement {
                            itemType: "type"
                            title: qsTr("preprocessing id *")
                            placeholder: qsTr("please input,such as 'original'")   // 请输入，例如：'original'
                            operateType: "textInput"
                            value: ""                
                            errorText: qsTr("please input letters, numbers, and underscores,not start with a number.") // 请输入字母、数字和下划线，不能以数字开头
                            regex: "^[a-zA-Z_][a-zA-Z0-9_]*$"
                            forceError: false
                        },
                        ListElement {
                            itemType: "name"
                            title: qsTr("preprocessing name *")
                            placeholder: qsTr("please input,such as:'Homogenized form'")   // 请输入，例如：'齐次化形式'
                            operateType: "textInput"
                            value: ""                
                            errorText: qsTr("preprocessing name cannot be empty") // 预处理名称不能为空
                            regex: "^.+$"
                            forceError: false
                        },                      
                        ListElement {
                            itemType: "description"
                            title: qsTr("Preview description") // 预处理描述  
                            placeholder: qsTr("please input preprocessing description")   // 请输入预处理描述
                            operateType: "textInput"
                            value: ""
                            errorText: ""
                            regex: ""
                            forceError: false
                        }
                    ]
                    derivatives: [
                        ListElement {
                            parameters: [
                                ListElement {
                                    itemType: "parameter_indicator"
                                    title: qsTr("derivative indicators *") // 导数指标
                                    placeholder: qsTr("please input")   // 请输入
                                    value: ""       
                                    errorText: qsTr("")
                                    regex: ""
                                    forceError: false
                                },
                                ListElement {
                                    itemType: "parameter_coefficient"
                                    title: qsTr("derivative coefficient *") // 导数系数
                                    placeholder: qsTr("please input")  // 请输入
                                    value: ""       
                                    errorText: qsTr("")
                                    regex: ""
                                    forceError: false
                                }
                            ]
                        }
                    ]  
                }
            ]
        }
        ListElement {
            itemType: "equation parameter" // 方程参数 
            itemName: qsTr("equation parameter") // 方程参数
            subItems: [
                ListElement {                  
                    subItems: [                      
                        ListElement {
                            itemType: "name"
                            title: qsTr("parameter id *") // 参数名称
                            placeholder: qsTr("please input,such as: 'a'")   // 请输入，例如：'a'
                            operateType: "textInput"
                            value: ""                
                            errorText: qsTr("please input letters and numbers, cannot start with number") // 请输入字母和数字，不能以数字开头
                            regex: "^[a-zA-Z][a-zA-Z0-9]*$"
                            forceError: false
                        },
                        ListElement {
                            itemType: "description"
                            title: qsTr("parameter name *") // 参数名称
                            placeholder: qsTr("please input,such as:'Diffusion coefficient'")   // 请输入，例如：'扩散系数'
                            operateType: "textInput"
                            value: ""                
                            errorText: qsTr("parameter name cannot be empty") // 参数名称不能为空
                            regex: "^.+$"
                            forceError: false
                        },
                        ListElement {
                            itemType: "value"
                            title: qsTr("parameter value *") // 参数值
                            placeholder: qsTr("please input,such as:'0.1','1'")   // 请输入，例如：'0.1','1'
                            operateType: "textInput"
                            value: ""                
                            errorText: qsTr("please input numbers and decimal points.") // 请输入数字和小数点
                            regex: "^\\d+(\\.\\d+)?$"
                            forceError: false
                        },                      
                        ListElement {
                            itemType: "help"
                            title: qsTr("parameter help") // 参数描述 
                            placeholder: qsTr("please input parameter help")   // 请输入参数帮助信息
                            operateType: "textInput"
                            value: ""
                            errorText: ""
                            regex: ""
                            forceError: false
                        }
                    ]
                }
            ]
        }
        ListElement {
            itemType: "custom function" // 自定义函数
            itemName: qsTr("custom function") // 自定义函数
            subItems: [
                ListElement {
                    itemType: ""
                    itemName: qsTr("custom function")
                    subItems: [
                        ListElement {
                            itemType: "name"
                            title: qsTr("function id *") // 函数ID
                            placeholder: qsTr("please input,such as:'f(x)'")   // 请输入，例如：'f(x)'
                            operateType: "textInput"
                            value: ""   
                            errorText: qsTr("please input letters, numbers and mathematical symbols.") // 请输入字母、数字和数学符号
                            regex: "^[a-zA-Z_][a-zA-Z0-9_()\\+\\-\\*\\/\\^\\=\\<\\>\\.,\\s]*$"
                            forceError: false
                        },
                        ListElement {
                            itemType: "description"
                            title: qsTr("function name *") // 函数名称
                            placeholder: qsTr("please input,such as:'Source term function'")   // 请输入，例如：'源项函数'
                            operateType: "textInput"
                            value: ""
                            errorText: qsTr("function name cannot be empty.") // 函数名称不能为空
                            regex: "^.+$"
                            forceError: false
                        },
                        ListElement {
                            itemType: "value"
                            title: qsTr("function definition *") // 函数定义
                            placeholder: qsTr("please input,such as:'b * sin(x)'")   // 请输入，例如：'b * sin(x)'
                            operateType: "textInput"
                            value: ""
                            errorText: qsTr("please input letters, numbers and mathematical symbols.") // 请输入字母、数字和数学符号
                            regex: "^[a-zA-Z_][a-zA-Z0-9_()\\+\\-\\*\\/\\^\\=\\<\\>\\.,\\s]*$"
                            forceError: false
                        },
                        ListElement {
                            itemType: "help"
                            title: qsTr("function help") // 函数描述
                            placeholder: qsTr("please input function help")   // 请输入函数帮助信息
                            operateType: "textInput"
                            value: ""
                            errorText: ""
                            regex: ""
                            forceError: false
                        }
                    ]
                    functionTitle: qsTr("custom parameters")
                    functionParameters: [
                        ListElement {
                            parameters: [
                                ListElement {
                                    itemType: "name"
                                    title: qsTr("parameter id *") // 参数名称
                                    placeholder: qsTr("please input")   // 请输入
                                    operateType: "textInput"
                                    value: ""                
                                    errorText: qsTr("please input letters and numbers")
                                    regex: "^[a-zA-Z][a-zA-Z0-9]*$"
                                    forceError: false
                                },
                                ListElement {
                                    itemType: "value"
                                    title: qsTr("parameter value *") // 参数值
                                    placeholder: qsTr("please input")   // 请输入
                                    operateType: "textInput"
                                    value: ""                
                                    errorText: qsTr("please input numbers") // 请输入数字
                                    regex: "^\\d+(\\.\\d+)?$"
                                    forceError: false
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    }
    ListModel {
        id: initialConditions
        ListElement {
            itemType: "initial condition"
            itemName: qsTr("initial condition") // 初始条件
            subItems: [
                ListElement {
                    subItems: [
                        ListElement {
                            itemType: "type"
                            title: qsTr("initial condition ID *") // 初始条件ID
                            placeholder: qsTr("please input,such as: 'sin'")   // 请输入，例如：'sin'
                            operateType: "textInput"
                            value: ""                
                            errorText: qsTr("please input letters, numbers.,not start with a number.") // 请输入字母、数字，不能以数字开头
                            regex: "^[a-zA-Z_][a-zA-Z0-9_]*$"
                            forceError: false
                        },
                        ListElement {
                            itemType: "name"
                            title: qsTr("initial condition name *") // 初始条件名称
                            placeholder: qsTr("please input,such as:'Sine function'")   // 请输入，例如：'正弦函数'
                            operateType: "textInput"
                            value: ""                
                            errorText: qsTr("please not input special characters.") // 请勿输入特殊字符
                            regex: "^[a-zA-Z0-9\u4e00-\u9fa5\s_-]+$"
                            forceError: false
                        },
                        ListElement {
                            itemType: "latex"
                            title: qsTr("Latex expression *") // latex 表达式
                            placeholder: qsTr("please input,such as: 'u_t = u_xx'")   // 请输入，例如：'u_t = u_xx'
                            operateType: "textInput"
                            value: ""
                            errorText: qsTr("please input latex expression.")
                            regex: "^(?!\\s*$).+"
                            forceError: false
                        },
                        ListElement {
                            itemType: "latex_display"
                            title: qsTr("Preview results") // 预览结果
                            placeholder: ""   // 
                            operateType: "latexDisplay"
                            value: ""                
                            errorText: ""
                            regex: ""
                            forceError: false
                        }
                    ]
                }
            ]
        }
        ListElement {
            itemType: "custom function" // 自定义函数
            itemName: qsTr("custom function") // 自定义函数
            subItems: [
                ListElement {
                    itemType: ""
                    itemName: qsTr("custom function")
                    subItems: [
                        ListElement {
                            itemType: "name"
                            title: qsTr("function id *") // 函数ID
                            placeholder: qsTr("please input,such as:'f(x)'")   // 请输入，例如：'f(x)'
                            operateType: "textInput"
                            value: ""   
                            errorText: qsTr("please input letters, numbers and mathematical symbols.") // 请输入字母、数字和数学符号
                            regex: "^[a-zA-Z_][a-zA-Z0-9_()\\+\\-\\*\\/\\^\\=\\<\\>\\.,\\s]*$"
                            forceError: false
                        },
                        ListElement {
                            itemType: "description"
                            title: qsTr("function name *") // 函数名称
                            placeholder: qsTr("please input,such as:'Source term function'")   // 请输入，例如：'源项函数'
                            operateType: "textInput"
                            value: ""
                            errorText: qsTr("function name cannot be empty.") // 函数名称不能为空
                            regex: "^.+$"
                            forceError: false
                        },
                        ListElement {
                            itemType: "value"
                            title: qsTr("function definition *") // 函数定义
                            placeholder: qsTr("please input,such as:'b * sin(x)'")   // 请输入，例如：'b * sin(x)'
                            operateType: "textInput"
                            value: ""
                            errorText: qsTr("please input letters, numbers and mathematical symbols.") // 请输入字母、数字和数学符号
                            regex: "^[a-zA-Z_][a-zA-Z0-9_()\\+\\-\\*\\/\\^\\=\\<\\>\\.,\\s]*$"
                            forceError: false
                        },
                        ListElement {
                            itemType: "help"
                            title: qsTr("function help") // 函数描述
                            placeholder: qsTr("please input function help")   // 请输入函数帮助信息
                            operateType: "textInput"
                            value: ""
                            errorText: ""
                            regex: ""
                            forceError: false
                        }
                    ]
                    functionTitle: qsTr("custom parameters")
                    functionParameters: [
                        ListElement {
                            parameters: [
                                ListElement {
                                    itemType: "name"
                                    title: qsTr("parameter id *") // 参数名称
                                    placeholder: qsTr("please input")   // 请输入
                                    operateType: "textInput"
                                    value: ""                
                                    errorText: qsTr("please input letters and numbers") // 请输入字母和数字
                                    regex: "^[a-zA-Z][a-zA-Z0-9]*$"
                                    forceError: false
                                },
                                ListElement {
                                    itemType: "value"
                                    title: qsTr("parameter value *") // 参数值
                                    placeholder: qsTr("please input")   // 请输入
                                    operateType: "textInput"
                                    value: ""                
                                    errorText: qsTr("please input numbers") // 请输入数字
                                    regex: "^\\d+(\\.\\d+)?$"
                                    forceError: false
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    }
    property var algorithmPath: ""
    property bool isEditJson: false
    property bool hasCustomAlgorithm: false  // 跟踪是否新增了自定义算法
    property bool hasSuccessfullyApplied: false  // 跟踪是否已经成功Apply
    property bool isNewlyCreated: false  // 跟踪是否是新创建的文件夹
    // 调试与断点状态
    // 每个文件独立的断点集合：{ filePath(string): [lineNumbers...] }
    property var fileBreakpoints: ({})
    property var breakpointLines: []    // 当前文件的断点（1-based）
    property int currentDebugLine: 0
    property bool isDebugging: false
    // 文件浏览与多标签
    property var openFiles: [] // [{ path, title, content, isDirty }]
    property int currentTabIndex: -1
    property string currentDir: ""
    property string workspaceDir: ""

    MouseArea
    {
        anchors.fill: parent
        onClicked:{}        
    }

    function createParameterConfig(parameterType) {
        switch(parameterType) {
            case "equation parameter":
                return {
                    subItems: [
                        {
                            itemType: "name",
                            title: qsTr("parameter id *"), // 参数名称
                            placeholder: qsTr("please input,such as:'a'"),   // 请输入，例如：'a'
                            operateType: "textInput",
                            value: "",                
                            errorText: qsTr("please input letters and numbers, cannot start with number"), // 请输入字母和数字，不能以数字开头
                            regex: "^[a-zA-Z][a-zA-Z0-9]*$",
                            forceError: false
                        },
                        {
                            itemType: "description",
                            title: qsTr("parameter name *"), // 参数名称
                            placeholder: qsTr("please input,such as:'Diffusion coefficient'"),   // 请输入，例如：'扩散系数'
                            operateType: "textInput",
                            value: "",                
                            errorText: qsTr("parameter name cannot be empty"), // 参数名称不能为空
                            regex: "^.+$",
                            forceError: false
                        },
                        {
                            itemType: "value",
                            title: qsTr("parameter value *"), // 参数值
                            placeholder: qsTr("please input,such as:'0.1','1'"),   // 请输入，例如：'0.1','1'
                            operateType: "textInput",
                            value: "",                
                            errorText: qsTr("please input numbers and decimal points."), // 请输入数字和小数点
                            regex: "^\\d+(\\.\\d+)?$",
                            forceError: false
                        },                      
                        {
                            itemType: "help",
                            title: qsTr("parameter help"), // 参数描述 
                            placeholder: qsTr("please input parameter help"),   // 请输入参数帮助信息
                            operateType: "textInput",
                            value: "",
                            errorText: "",
                            regex: "",
                            forceError: false
                        }
                    ]
                };
            case "custom function":
                return {
                    subItems: [
                        {
                            itemType: "name",
                            title: qsTr("function id *"), // 函数ID
                            placeholder: qsTr("please input,such as:'f(x)'"),   // 请输入，例如：'f(x)'
                            operateType: "textInput",
                            value: "",                
                            errorText: qsTr("please input letters, numbers and mathematical symbols."), // 函数ID可以包含字母、数字、下划线、括号和数学符号
                            regex: "^[a-zA-Z_][a-zA-Z0-9_()\\+\\-\\*\\/\\^\\=\\<\\>\\.,\\s]*$",
                            forceError: false
                        },
                        {
                            itemType: "description",
                            title: qsTr("function name *"), // 函数名称
                            placeholder: qsTr("please input,such as:'Source term function'"),   // 请输入，例如：'源项函数'
                            operateType: "textInput",
                            value: "",                
                            errorText: qsTr("function name cannot be empty."), // 函数名称不能为空。
                            regex: "^.+$",
                            forceError: false
                        },
                        {
                            itemType: "value",
                            title: qsTr("function definition *"), // 函数定义
                            placeholder: qsTr("please input,such as:'b * sin(x)'"),   // 请输入，例如：'b * sin(x)'
                            operateType: "textInput",
                            value: "",                
                            errorText: qsTr("please input letters, numbers and mathematical symbols."), // 函数定义可以包含字母、数字、下划线、括号和数学符号
                            regex: "^[a-zA-Z_][a-zA-Z0-9_()\\+\\-\\*\\/\\^\\=\\<\\>\\.,\\s]*$",
                            forceError: false
                        },
                        {
                            itemType: "help",
                            title: qsTr("function help"), // 函数描述
                            placeholder: qsTr("please input function help"),   // 请输入函数帮助信息
                            operateType: "textInput",
                            value: "",
                            errorText: "",
                            regex: "",
                            forceError: false
                        }
                    ],
                    functionTitle:qsTr("custom parameters"),
                    functionParameters:[
                        {
                            parameters:[
                                {
                                    itemType:"name",
                                    title:qsTr("parameter id *"), // 参数名称
                                    placeholder:qsTr("please input"),   // 请输入
                                    operateType:"textInput",
                                    value:"",                
                                    errorText:qsTr("please input letters and numbers"), // 参数名称只能包含字母和数字，不能以数字开头
                                    regex: "^[a-zA-Z][a-zA-Z0-9]*$",
                                    forceError: false
                                },
                                {
                                    itemType:"value",
                                    title:qsTr("parameter value *"), // 参数值
                                    placeholder:qsTr("please input"),   // 请输入
                                    operateType:"textInput",
                                    value:"",                
                                    errorText:qsTr("please input numbers"), // 参数值只能包含数字和小数点。
                                    regex: "^\\d+(\\.\\d+)?$",
                                    forceError: false
                                }
                            ]
                        }
                    ]
                }           
            case "hamiltonian":
                return {
                    itemType: "",
                    itemName: qsTr("preprocessing method"), // 预处理方式
                    derivativeTitle: qsTr("preprocessing derivative"), // 导数
                    subItems: [
                        {
                            itemType: "type",
                            title: qsTr("preprocessing id *"),
                            placeholder: qsTr("please input,such as:'original'"),   // 请输入，例如：'original'
                            operateType: "textInput",
                            value: "",                
                            errorText: qsTr("please input letters and numbers, cannot start with number"), // 方程ID只能包含字母、数字和下划线，且不能以数字开头。
                            regex: "^[a-zA-Z_][a-zA-Z0-9_]*$", 
                            forceError: false
                        },
                        {
                            itemType: "name",
                            title: qsTr("preprocessing name *"),
                            placeholder: qsTr("please input,such as:'Homogenized form'"),   // 请输入，例如：'齐次化形式'
                            operateType: "textInput",
                            value: "",                
                            errorText: qsTr("preprocessing name cannot be empty."), // 预处理名称不能为空
                            regex: "^.+$", 
                            forceError: false
                        },                      
                        {
                            itemType: "description",
                            title: qsTr("Preview description"), // 预处理描述  
                            placeholder: qsTr("please input preprocessing description"),   // 请输入预处理描述
                            operateType: "textInput",
                            value: "",
                            errorText: "",
                            regex: "",
                            forceError: false
                        }
                    ],
                    derivatives: [
                        {
                            parameters: [
                                {
                                    itemType: "parameter_indicator",
                                    title: qsTr("derivative indicators *"), // 导数指标
                                    placeholder: qsTr("please input"),   // 请输入
                                    value: "",       
                                    errorText: qsTr("please input letters and numbers, cannot start with number"),
                                    regex: "",
                                    forceError: false
                                },
                                {
                                    itemType: "parameter_coefficient",
                                    title: qsTr("derivative coefficient *"), // 导数系数
                                    placeholder: qsTr("please input"),    // 请输入
                                    value: "",       
                                    errorText: qsTr(""),
                                    regex: "",
                                    forceError: false
                                }
                            ]
                        }
                    ]  
                }
            default:
                console.warn("Unknown parameter type:", parameterType);
                return null;
        }
    }

    // 去掉ID前缀的辅助函数
    function removePrefix(id, prefix) {
        if (!id || !prefix) return id
        if (id.startsWith(prefix)) {
            return id.substring(prefix.length)
        }
        return id
    }

    // 从parameters.json加载数据到可视化配置模型
    function loadParametersFromJson(jsonContent) {
        try {
            var jsonData = JSON.parse(jsonContent)

            // 检查JSON是否为空对象或无效
            var isEmpty = true
            var hasContent = false

            // 检查各个字段是否有内容
            if (jsonData.equation) {
                if (jsonData.equation.equation && Object.keys(jsonData.equation.equation).length > 0) {
                    hasContent = true
                }
                if (jsonData.equation.type || jsonData.equation.name || jsonData.equation.latex) {
                    hasContent = true
                }
            }
            if (jsonData.boundaryCondition && jsonData.boundaryCondition.length > 0) {
                hasContent = true
            }
            if (jsonData.discreteFormat && jsonData.discreteFormat.length > 0) {
                hasContent = true
            }
            if (jsonData.initialCondition && jsonData.initialCondition.length > 0) {
                hasContent = true
            }
            if (jsonData.hamiltonian && jsonData.hamiltonian.length > 0) {
                hasContent = true
            }

            // 检查是否有任何需要加载的内容（边界条件和离散格式除外）
            var hasEquationContent = false
            if (jsonData.equation) {
                if (jsonData.equation.equation && Object.keys(jsonData.equation.equation).length > 0) {
                    hasEquationContent = true
                }
                if (jsonData.equation.type || jsonData.equation.name || jsonData.equation.latex) {
                    hasEquationContent = true
                }
            }
            var hasInitialConditionContent = jsonData.initialCondition && jsonData.initialCondition.length > 0
            var hasHamiltonianContent = jsonData.hamiltonian && jsonData.hamiltonian.length > 0

            // 只有当有方程、初始条件或哈密顿量内容时才清空equation相关模型
            if (hasEquationContent || hasInitialConditionContent || hasHamiltonianContent) {
                clearAllModels()
            } else {
                
            }

            // 加载方程信息
            if (jsonData.equation) {
                loadEquationData(jsonData.equation)
            }

            // 加载边界条件（总是加载所有选项）
            loadBoundaryConditionData(jsonData.boundaryCondition || [])

            // 加载离散格式（总是加载所有选项）
            loadDiscreteFormatData(jsonData.discreteFormat || [])

            // 加载初始条件
            if (jsonData.initialCondition && jsonData.initialCondition.length > 0) {
                loadInitialConditionData(jsonData.initialCondition)
            }

            // 加载哈密顿量
            if (jsonData.hamiltonian && jsonData.hamiltonian.length > 0) {
                loadHamiltonianData(jsonData.hamiltonian)
            }
            
            // 加载选中的分组（从equation.groupIndex）
            if (jsonData.equation && jsonData.equation.groupIndex) {
                selectedGroupIndex = jsonData.equation.groupIndex
                // 更新groupModel中的选中状态
                for (var i = 0; i < groupModel.count; i++) {
                    var groupIndex = groupModel.get(i).groupIndex
                    groupModel.setProperty(i, "selected", groupIndex === selectedGroupIndex)
                }
            }
            
            return true
        } catch (error) {
            console.log("Error loading parameters from JSON:", error)

            // 显示错误消息给用户
            if (OperateApi && OperateApi.postMsgInfo) {
                OperateApi.postMsgInfo(2, qsTr("Invalid JSON format in parameters.json file. Please check the file format."))
            } else if (showMsg) {
                showMsg(2, qsTr("Invalid JSON format in parameters.json file. Please check the file format."))
            }

            return false
        }
    }

    // 清空所有模型
    function clearAllModels() {
        // 清空equationInfoList，保留基本结构
        while (equationInfoList.count > 0) {
            equationInfoList.remove(0)
        }

        // 清空boundaryConditionModel
        while (boundaryConditionModel.count > 0) {
            boundaryConditionModel.remove(0)
        }

        // 清空discreteFormatModel
        while (discreteFormatModel.count > 0) {
            discreteFormatModel.remove(0)
        }

        // 清空initialConditions
        while (initialConditions.count > 0) {
            initialConditions.remove(0)
        }
    }

    // 加载方程数据
    function loadEquationData(equationData) 
    {
        var actualEquationData = equationData.equation || equationData

        // 加载基本方程信息
        if (actualEquationData.type || actualEquationData.name || actualEquationData.latex) {
            var equationItem = {
                itemType: "equation",
                itemName: qsTr("equation type"),
                subItems: [
                    {
                        subItems: [
                            {
                                itemType: "type",
                                title: qsTr("equation id *"),
                                placeholder: qsTr("please input,such as: 'heat2D'"),
                                operateType: "textInput",
                                value: removePrefix(actualEquationData.type || "", "equation_"),
                                errorText: qsTr("please input letters, numbers, and underscores,not start with a number."),
                                regex: "^[a-zA-Z_][a-zA-Z0-9_]*$",
                                forceError: false
                            },
                            {
                                itemType: "name",
                                title: qsTr("equation name *"),
                                placeholder: qsTr("please input,such as:'2D heat equation'"),
                                operateType: "textInput",
                                value: actualEquationData.name || "",
                                errorText: qsTr("please not input special characters."),
                                regex: "^[a-zA-Z0-9\\u4e00-\\u9fa5\\s_-]+$",
                                forceError: false
                            },
                            {
                                itemType: "latex",
                                title: qsTr("Latex expression *"),
                                placeholder: qsTr("please input,such as: 'u_t = u_xx'"),
                                operateType: "textInput",
                                value: actualEquationData.latex || "",
                                errorText: qsTr("please input latex expression."),
                                regex: "^(?!\\s*$).+",
                                forceError: false
                            },
                            {
                                itemType: "latex_display",
                                title: qsTr("Preview results"),
                                placeholder: "",
                                operateType: "latexDisplay",
                                value: actualEquationData.latex || "",
                                errorText: "",
                                regex: "",
                                forceError: false
                            }
                        ]
                    }
                ]
            }
            equationInfoList.append(equationItem)
        }

        // 加载方程参数
        var paramItem = {
            itemType: "equation parameter",
            itemName: qsTr("equation parameter"),
            subItems: []
        }

        if (actualEquationData.par_fix && actualEquationData.par_fix.length > 0) {
            for (var i = 0; i < actualEquationData.par_fix.length; i++) {
                var param = actualEquationData.par_fix[i]
                var subItem = {
                    subItems: [
                        {
                            itemType: "name",
                            title: qsTr("parameter id *"),
                            placeholder: qsTr("please input,such as: 'a'"),
                            operateType: "textInput",
                            value: param.name || "",
                            errorText: qsTr("please input letters and numbers, cannot start with number"),
                            regex: "^[a-zA-Z][a-zA-Z0-9]*$",
                            forceError: false
                        },
                        {
                            itemType: "description",
                            title: qsTr("parameter name *"),
                            placeholder: qsTr("please input,such as:'Diffusion coefficient'"),
                            operateType: "textInput",
                            value: param.description || "",
                            errorText: qsTr("parameter name cannot be empty"),
                            regex: "^.+$",
                            forceError: false
                        },
                        {
                            itemType: "value",
                            title: qsTr("parameter value *"),
                            placeholder: qsTr("please input,such as:'0.1','1'"),
                            operateType: "textInput",
                            value: param.value || "",
                            errorText: qsTr("please input numbers and decimal points."),
                            regex: "^\\d+(\\.\\d+)?$",
                            forceError: false
                        },
                        {
                            itemType: "help",
                            title: qsTr("parameter help"),
                            placeholder: qsTr("please input parameter help"),
                            operateType: "textInput",
                            value: param.help || "",
                            errorText: "",
                            regex: "",
                            forceError: false
                        }
                    ]
                }
                paramItem.subItems.push(subItem)
            }
        }
        // 始终添加方程参数模块，即使为空也显示空状态
        equationInfoList.append(paramItem)

        // 加载自定义函数
        var funcItem = {
            itemType: "custom function",
            itemName: qsTr("custom function"),
            subItems: []
        }

        if (actualEquationData.par_func && actualEquationData.par_func.length > 0) {
            for (var j = 0; j < actualEquationData.par_func.length; j++) {
                var func = actualEquationData.par_func[j]
                var funcSubItem = {
                    itemType: "",
                    itemName: qsTr("custom function"),
                    subItems: [
                        {
                            itemType: "name",
                            title: qsTr("function id *"),
                            placeholder: qsTr("please input,such as:'f(x)'"),
                            operateType: "textInput",
                            value: func.name || "",
                            errorText: qsTr("please input letters, numbers and mathematical symbols."),
                            regex: "^[a-zA-Z_][a-zA-Z0-9_()\\+\\-\\*\\/\\^=\\<\\>\\.,\\s]*$",
                            forceError: false
                        },
                        {
                            itemType: "description",
                            title: qsTr("function name *"),
                            placeholder: qsTr("please input,such as:'Source term function'"),
                            operateType: "textInput",
                            value: func.description || "",
                            errorText: qsTr("function name cannot be empty."),
                            regex: "^.+$",
                            forceError: false
                        },
                        {
                            itemType: "value",
                            title: qsTr("function definition *"),
                            placeholder: qsTr("please input,such as:'b * sin(x)'"),
                            operateType: "textInput",
                            value: func.value || "",
                            errorText: qsTr("please input letters, numbers and mathematical symbols."),
                            regex: "^[a-zA-Z_][a-zA-Z0-9_()\\+\\-\\*\\/\\^=\\<\\>\\.,\\s]*$",
                            forceError: false
                        },
                        {
                            itemType: "help",
                            title: qsTr("function help"),
                            placeholder: qsTr("please input function help"),
                            operateType: "textInput",
                            value: func.help || "",
                            errorText: "",
                            regex: "",
                            forceError: false
                        }
                    ],
                    functionTitle: qsTr("custom parameters"),
                    functionParameters: []
                }

                // 加载函数参数
                if (func.par && func.par.length > 0) {
                    for (var k = 0; k < func.par.length; k++) {
                        var par = func.par[k]
                        funcSubItem.functionParameters.push({
                            parameters: [
                                {
                                    itemType: "name",
                                    title: qsTr("parameter id *"),
                                    placeholder: qsTr("please input,such as:'a'"),
                                    operateType: "textInput",
                                    value: par.name || "",
                                    errorText: qsTr("please input letters and numbers, cannot start with number"),
                                    regex: "^[a-zA-Z][a-zA-Z0-9]*$",
                                    forceError: false
                                },
                                {
                                    itemType: "value",
                                    title: qsTr("parameter value *"),
                                    placeholder: qsTr("please input,such as:'0.1','1'"),
                                    operateType: "textInput",
                                    value: par.value || "",
                                    errorText: qsTr("please input numbers and decimal points."),
                                    regex: "^\\d+(\\.\\d+)?$",
                                    forceError: false
                                }
                            ]
                        })
                    }
                }

                funcItem.subItems.push(funcSubItem)
            }
        }
        // 始终添加自定义函数模块，即使为空也显示空状态
        equationInfoList.append(funcItem)
    }

    // 加载边界条件数据
    function loadBoundaryConditionData(boundaryData) {
        // 首先获取所有可用的边界条件
        if (backend && backend.getBoundaryConditions) {
            var allBoundaryConditions = backend.getBoundaryConditions()

            // 清空模型并加载所有边界条件
            boundaryConditionModel.clear()

            // 创建一个已选择的边界条件类型集合，用于快速查找
            var selectedTypes = {}
            for (var j = 0; j < boundaryData.length; j++) {
                if (boundaryData[j].type) {
                    selectedTypes[boundaryData[j].type] = true
                }
            }

            // 加载所有边界条件，标记已在JSON中的为选中
            for (var k = 0; k < allBoundaryConditions.length; k++) {
                var boundary = allBoundaryConditions[k]
                var isSelected = selectedTypes[boundary.type] || false

                boundaryConditionModel.append({
                    name: OperateApi ? OperateApi.getParamTsInfo(boundary.name, OperateApi.getCurrentLanguageType()) || boundary.name : boundary.name,
                    type: boundary.type || "",
                    jsonStr: JSON.stringify(boundary, null, 2),
                    selected: isSelected
                })
            }
        }
    }

    // 加载离散格式数据
    function loadDiscreteFormatData(discreteData) {
        // 首先获取所有可用的离散格式
        if (backend && backend.getDiscreteFormatList) {
            var allDiscreteFormats = backend.getDiscreteFormatList()

            // 清空模型并加载所有离散格式
            discreteFormatModel.clear()

            // 创建一个已选择的离散格式类型集合，用于快速查找
            var selectedTypes = {}
            for (var j = 0; j < discreteData.length; j++) {
                if (discreteData[j].type) {
                    selectedTypes[discreteData[j].type] = true
                }
            }

            // 加载所有离散格式，标记已在JSON中的为选中
            for (var k = 0; k < allDiscreteFormats.length; k++) {
                var discrete = allDiscreteFormats[k]
                var isSelected = selectedTypes[discrete.type] || false

                discreteFormatModel.append({
                    name: OperateApi ? OperateApi.getParamTsInfo(discrete.name, OperateApi.getCurrentLanguageType()) || discrete.name : discrete.name,
                    type: discrete.type || "",
                    jsonStr: JSON.stringify(discrete, null, 2),
                    selected: isSelected
                })
            }
        }
    }

    // 加载初始条件数据
    function loadInitialConditionData(initialData) {
        for (var i = 0; i < initialData.length; i++) {
            var initial = initialData[i]

            // 加载初始条件基本信息
            if (initial.type || initial.name || initial.latex) {
                var initialItem = {
                    itemType: "initial condition",
                    itemName: qsTr("initial condition"),
                    subItems: [
                        {
                            subItems: [
                                {
                                    itemType: "type",
                                    title: qsTr("initial condition ID *"),
                                    placeholder: qsTr("please input,such as: 'sin'"),
                                    operateType: "textInput",
                                    value: removePrefix(initial.type || "", "initialCondition_"),
                                    errorText: qsTr("please input letters, numbers.,not start with a number."),
                                    regex: "^[a-zA-Z_][a-zA-Z0-9_]*$",
                                    forceError: false
                                },
                                {
                                    itemType: "name",
                                    title: qsTr("initial condition name *"),
                                    placeholder: qsTr("please input,such as:'Sine function'"),
                                    operateType: "textInput",
                                    value: initial.name || "",
                                    errorText: qsTr("please not input special characters."),
                                    regex: "^[a-zA-Z0-9\\u4e00-\\u9fa5\\s_-]+$",
                                    forceError: false
                                },
                                {
                                    itemType: "latex",
                                    title: qsTr("Latex expression *"),
                                    placeholder: qsTr("please input,such as: 'u_t = u_xx'"),
                                    operateType: "textInput",
                                    value: initial.latex || "",
                                    errorText: qsTr("please input latex expression."),
                                    regex: "^(?!\\s*$).+",
                                    forceError: false
                                },
                                {
                                    itemType: "latex_display",
                                    title: qsTr("Preview results"),
                                    placeholder: "",
                                    operateType: "latexDisplay",
                                    value: initial.latex || "",
                                    errorText: "",
                                    regex: "",
                                    forceError: false
                                }
                            ]
                        }
                    ]
                }
                initialConditions.append(initialItem)
            }

            // 加载初始条件的自定义函数
            var funcItem = {
                itemType: "custom function",
                itemName: qsTr("custom function"),
                subItems: []
            }

            if (initial.par_func && initial.par_func.length > 0) {
                for (var j = 0; j < initial.par_func.length; j++) {
                    var func = initial.par_func[j]
                    var funcSubItem = {
                        itemType: "",
                        itemName: qsTr("custom function"),
                        subItems: [
                            {
                                itemType: "name",
                                title: qsTr("function id *"),
                                placeholder: qsTr("please input,such as:'f(x)'"),
                                operateType: "textInput",
                                value: func.name || "",
                                errorText: qsTr("please input letters, numbers and mathematical symbols."),
                                regex: "^[a-zA-Z_][a-zA-Z0-9_()\\+\\-\\*\\/\\^=\\<\\>\\.,\\s]*$",
                                forceError: false
                            },
                            {
                                itemType: "description",
                                title: qsTr("function name *"),
                                placeholder: qsTr("please input,such as:'Source term function'"),
                                operateType: "textInput",
                                value: func.description || "",
                                errorText: qsTr("function name cannot be empty."),
                                regex: "^.+$",
                                forceError: false
                            },
                            {
                                itemType: "value",
                                title: qsTr("function definition *"),
                                placeholder: qsTr("please input,such as:'b * sin(x)'"),
                                operateType: "textInput",
                                value: func.value || "",
                                errorText: qsTr("please input letters, numbers and mathematical symbols."),
                                regex: "^[a-zA-Z_][a-zA-Z0-9_()\\+\\-\\*\\/\\^=\\<\\>\\.,\\s]*$",
                                forceError: false
                            },
                            {
                                itemType: "help",
                                title: qsTr("function help"),
                                placeholder: qsTr("please input function help"),
                                operateType: "textInput",
                                value: func.help || "",
                                errorText: "",
                                regex: "",
                                forceError: false
                            }
                        ],
                        functionTitle: qsTr("custom parameters"),
                        functionParameters: []
                    }

                    // 加载函数参数
                    if (func.par && func.par.length > 0) {
                        for (var k = 0; k < func.par.length; k++) {
                            var par = func.par[k]
                            funcSubItem.functionParameters.push({
                                parameters: [
                                    {
                                        itemType: "name",
                                        title: qsTr("parameter id *"),
                                        placeholder: qsTr("please input,such as:'a'"),
                                        operateType: "textInput",
                                        value: par.name || "",
                                        errorText: qsTr("please input letters and numbers, cannot start with number"),
                                        regex: "^[a-zA-Z][a-zA-Z0-9]*$",
                                        forceError: false
                                    },
                                    {
                                        itemType: "value",
                                        title: qsTr("parameter value *"),
                                        placeholder: qsTr("please input,such as:'0.1','1'"),
                                        operateType: "textInput",
                                        value: par.value || "",
                                        errorText: qsTr("please input numbers and decimal points."),
                                        regex: "^\\d+(\\.\\d+)?$",
                                        forceError: false
                                    }
                                ]
                            })
                        }
                    }

                    funcItem.subItems.push(funcSubItem)
                }
            }
            // 始终添加自定义函数模块，即使为空也显示空状态
            initialConditions.append(funcItem)
        }
    }

    // 加载哈密顿量数据
    function loadHamiltonianData(hamiltonianData) {
        var hamiltonianItem = {
            itemType: "hamiltonian",
            itemName: qsTr("preprocessing"),
            subItems: []
        }

        for (var i = 0; i < hamiltonianData.length; i++) {
            var hamiltonian = hamiltonianData[i]
            var hamiltonianSubItem = {
                itemType: "",
                itemName: qsTr("preprocessing method"),
                derivativeTitle: qsTr("preprocessing derivative"),
                subItems: [
                    {
                        itemType: "type",
                        title: qsTr("preprocessing id *"),
                        placeholder: qsTr("please input,such as 'original'"),
                        operateType: "textInput",
                        value: removePrefix(hamiltonian.type || "", "hamiltonian_"),
                        errorText: qsTr("please input letters and numbers, cannot start with number"),
                        regex: "^[a-zA-Z_][a-zA-Z0-9_]*$",
                        forceError: false
                    },
                    {
                        itemType: "name",
                        title: qsTr("preprocessing name *"),
                        placeholder: qsTr("please input,such as:'Homogenized form'"),
                        operateType: "textInput",
                        value: hamiltonian.name || "",
                        errorText: qsTr("preprocessing name cannot be empty"),
                        regex: "^.+$",
                        forceError: false
                    },                  
                    {
                        itemType: "description",
                        title: qsTr("Preview description"),
                        placeholder: qsTr("please input preprocessing description"),
                        operateType: "textInput",
                        value: hamiltonian.description || "",
                        errorText: "",
                        regex: "",
                        forceError: false
                    }
                ],
                derivatives: []
            }

            // 加载导数信息
            if (hamiltonian.derivative && hamiltonian.derivative.length > 0) {
                for (var j = 0; j < hamiltonian.derivative.length; j++) {
                    var derivative = hamiltonian.derivative[j]
                    hamiltonianSubItem.derivatives.push({
                        parameters: [
                            {
                                itemType: "parameter_indicator",
                                title: qsTr("derivative indicators *"),// 导数指标
                                placeholder: qsTr("please input"),
                                value: derivative.parameter_indicator || "",
                                errorText: qsTr(""),
                                regex: "",
                                forceError: false
                            },
                            {
                                itemType: "parameter_coefficient",
                                title: qsTr("derivative coefficient *"), // 导数系数
                                placeholder: qsTr("please input"),
                                value: derivative.parameter_coefficient || "",
                                errorText: qsTr(""),
                                regex: "",
                                forceError: false
                            }
                        ]
                    })
                }
            }

            hamiltonianItem.subItems.push(hamiltonianSubItem)
        }

        equationInfoList.append(hamiltonianItem)
    }

    // 加载并缓存所有分组数据
    function loadAllGroupData() {
        if (!backend) return
        
        try {
            // 优先从 OperateApi 获取路径
            var groupJsonPath = ""
            if (typeof OperateApi !== 'undefined' && OperateApi.getGroupJsonPath) {
                groupJsonPath = OperateApi.getGroupJsonPath(false)
            }         
            if (backend.pathExists(groupJsonPath)) {
                var groupContent = backend.readFile(groupJsonPath)
                if (groupContent && groupContent.length > 0) {
                    groupDataCache = JSON.parse(groupContent)                  
                }
            }
        } catch (error) {
            console.log("Error loading group data:", error)
        }
    }
    
    // 保存分组数据到文件
    function saveGroupDataToFile() 
    {
        if (!backend) return false       
        try {
            // 优先从 OperateApi 获取路径
            var groupJsonPath = ""
            if (typeof OperateApi !== 'undefined' && OperateApi.getGroupJsonPath) 
            {
                groupJsonPath = OperateApi.getGroupJsonPath(true)
            }            
            var jsonContent = JSON.stringify(groupDataCache, null, 4)
            var success = backend.writeFile(groupJsonPath, jsonContent)         
            if (success) {
                console.log("Group data saved successfully to:", groupJsonPath)
            } else {
                console.log("Failed to save group data to:", groupJsonPath)
            }
            return success
        } catch (error) {
            console.log("Error saving group data:", error)
            return false
        }
    }
    
    // 加载指定setup文件的分组到模型
    function loadGroupData(setupFileName) {
        groupModel.clear()
        
        if (!groupDataCache[setupFileName]) {
            console.log("No groups found for", setupFileName)
            return
        }
        
        var groups = groupDataCache[setupFileName]
        
        // 检查当前选中的分组是否在列表中
        var hasValidSelection = false
        if (selectedGroupIndex) {
            for (var j = 0; j < groups.length; j++) {
                if (groups[j].groupIndex === selectedGroupIndex) {
                    hasValidSelection = true
                    break
                }
            }
        }
        
        // 如果没有有效的选中项且有分组，则选中第一个
        if (!hasValidSelection && groups.length > 0) {
            selectedGroupIndex = groups[0].groupIndex           
        }
        
        for (var i = 0; i < groups.length; i++) {
            groupModel.append({
                groupIndex: groups[i].groupIndex,
                groupName: OperateApi.getParamTsInfo(groups[i].groupName,curTranslateType),
                parentIndex: groups[i].parentIndex,
                selfType: groups[i].selfType || "custom",  // 默认为custom
                selected: groups[i].groupIndex === selectedGroupIndex
            })
        }       
    }
    
    // 设置当前setup文件并加载分组
    function setCurrentSetupFile(setupFileName) {       
        currentSetupFile = setupFileName
        loadGroupData(setupFileName)
    }
    
    // 添加新分组
    function addNewGroup(groupIndex, groupName, parentIndex) {
        if (!groupDataCache[currentSetupFile]) {
            groupDataCache[currentSetupFile] = []
        }
        
        // 检查是否已存在
        var groups = groupDataCache[currentSetupFile]
        for (var i = 0; i < groups.length; i++) {
            if (groups[i].groupIndex === groupIndex) {
                console.log("Group already exists:", groupIndex)
                return false
            }
        }
        
        // 添加到缓存
        groupDataCache[currentSetupFile].push({
            groupIndex: groupIndex,
            groupName: OperateApi.getParamTsInfo(groupName,curTranslateType),
            parentIndex: parentIndex || "root",
            selfType: "custom"  // 新增分组默认为custom类型
        })
        
        // 添加到模型
        groupModel.append({
            groupIndex: groupIndex,
            groupName: OperateApi.getParamTsInfo(groupName,curTranslateType),
            parentIndex: parentIndex || "root",
            selfType: "custom",
            selected: false
        })
        
        // 保存到文件
        saveGroupDataToFile()
        return true
    }
    
    // 删除分组
    function deleteGroup(index) {
        if (index < 0 || index >= groupModel.count) {
            console.log("Invalid index:", index)
            return false
        }
        
        var groupIndex = groupModel.get(index).groupIndex
        console.log("Deleting group:", groupIndex, "at index:", index)
        
        // 从缓存中删除
        if (groupDataCache[currentSetupFile]) {
            var groups = groupDataCache[currentSetupFile]
            var newGroups = []
            for (var i = 0; i < groups.length; i++) {
                if (groups[i].groupIndex !== groupIndex) {
                    newGroups.push(groups[i])
                }
            }
            groupDataCache[currentSetupFile] = newGroups
            console.log("Removed from cache, remaining groups:", newGroups.length)
        }
        
        // 从模型中删除
        groupModel.remove(index)
        console.log("Removed from model, remaining count:", groupModel.count)
        
        // 如果删除的是选中的分组，处理选中状态
        if (selectedGroupIndex === groupIndex) {
            // 如果还有其他分组，自动选中第一个
            if (groupModel.count > 0) {
                selectedGroupIndex = groupModel.get(0).groupIndex
                groupModel.setProperty(0, "selected", true)
                console.log("Auto-selected first group after deletion:", selectedGroupIndex)
            } else {
                selectedGroupIndex = ""
                console.log("Cleared selected group - no groups left")
            }
        }
        
        // 保存到文件
        var saved = saveGroupDataToFile()
        console.log("Save result:", saved)
        return true
    }
    
    // 编辑分组
    function editGroup(index, newGroupName) {
        if (index < 0 || index >= groupModel.count) return false
        
        var groupIndex = groupModel.get(index).groupIndex
        
        // 更新缓存
        if (groupDataCache[currentSetupFile]) {
            var groups = groupDataCache[currentSetupFile]
            for (var i = 0; i < groups.length; i++) {
                if (groups[i].groupIndex === groupIndex) {
                    groups[i].groupName = newGroupName
                    break
                }
            }
        }
        
        // 更新模型
        groupModel.setProperty(index, "groupName", newGroupName)
        
        // 保存到文件
        saveGroupDataToFile()
        return true
    }

    function updateFileModel(algorithmPath)
    {        
        fileModel.clear()
        openFiles = []
        
        // 重置Apply状态
        hasSuccessfullyApplied = false
        
        if(algorithmPath === "")
        {
            // 新建模式：创建新的项目文件夹
            var dirName = "customEquation_" + generateTimestamp()
            var customEquationDir = joinPath(currentDir, dirName)             
            if (!backend.pathExists(customEquationDir)) {
                backend.makeDirs(customEquationDir)               
            }
            algorithmPath = normalizePath(customEquationDir)
            if (backend) {
                backend.setProjectRoot(algorithmPath)           
            }
            isNewlyCreated = true          
        } else {
            // 编辑模式：使用现有的项目文件夹
            isNewlyCreated = false
        }
        codeEditorRoot.algorithmPath = normalizePath(algorithmPath)

        // 设置项目根目录，这会触发Python解释器加载
        if (backend) {
            backend.setProjectRoot(algorithmPath)
        }       
        
        var files = backend.getPythonFiles(algorithmPath)
        if(!files || files.length === 0)
        {
            // 使用 backend.getResourcePath() 获取资源路径（支持打包后的程序）
            var resourcePath = backend ? backend.getResourcePath() : currentDir          
            
            var basePluginRel = "algorithm_plugins/base_plugin.py"
            var basePluginAbs = joinPath(resourcePath, basePluginRel)            
            if (backend.pathExists(basePluginAbs)) 
            {             
                backend.copyFile(basePluginAbs, joinPath(algorithmPath, "base_plugin.py"))
            }
            else
            {
                console.log("base_plugin.py not found at:", basePluginAbs)
            }
            
            var mdInfoRel = "algorithm_plugins/README.md"
            var mdInfoAbs = joinPath(resourcePath, mdInfoRel)           
            if (backend.pathExists(mdInfoAbs))
            {               
                backend.copyFile(mdInfoAbs, joinPath(algorithmPath, "README.md"))
            }
            else
            {
                console.log("README.md not found at:", mdInfoAbs)
            }
            
            var paramsPath = joinPath(algorithmPath, "parameters.json")
            if (!backend.pathExists(paramsPath)) {              
                backend.writeFile(paramsPath, "{}")
            }
            files = backend.getPythonFiles(algorithmPath)
        }        
        for(var i = 0; i < files.length; i++)
        {
            var file = files[i]
            fileModel.append({"fileName":file,"filePath":algorithmPath+"/"+file,"imageSource":"../../image/icon-python.png","isSelected":false,"isNew":false})
        }
        var paramsPath = joinPath(algorithmPath, "parameters.json")
        if (backend.pathExists(paramsPath)) 
        {
            fileModel.append({"fileName":"parameters.json","filePath":algorithmPath+"/parameters.json","imageSource":"../../image/icon-json.png","isSelected":false,"isNew":false})       
        }
        if(backend.pathExists(joinPath(algorithmPath, "README.md")))
        {
            fileModel.append({"fileName":"README.md","filePath":algorithmPath+"/README.md","imageSource":"../../image/icon-Markdown.png","isSelected":false,"isNew":false})
        }

        // 如果是编辑模式且当前未在JSON编辑模式，自动加载parameters.json到可视化配置
        if (!isNewlyCreated && !isEditJson) {
            var paramsPath = joinPath(algorithmPath, "parameters.json")
            if (backend.pathExists(paramsPath)) {
                var paramsContent = backend.readFile(paramsPath)
                if (paramsContent && paramsContent.length > 0) {
                    loadParametersFromJson(paramsContent)
                }
            }
        }

        // 检查自定义算法状态
        checkCustomAlgorithmStatus()
    }

    function setCurrentDirFromBackend() {
        if (backend) {
            var d = backend.getCwd()
            if (d && d.length > 0) currentDir = normalizePath(d)
        }
    }

    function ensureWorkspaceAndOpen() 
    {
        if (!backend) return
        
        // 获取用户主目录作为基础路径（跨平台支持）
        var userHome = backend.getUserHomePath ? backend.getUserHomePath() : ""
        var base = ""
        
        if (userHome && userHome.length > 0) {
            // 在用户主目录下创建工作目录
            base = userHome            
        } else if (currentDir && currentDir.length > 0) {
            base = currentDir          
        } else {
            base = backend.getCwd()           
        }
        
        base = normalizePath(base)
        var baseName = basename(base)
        var workDir = (baseName === "AlgorithmPlugin") ? base : joinPath(base, "AlgorithmPlugin")
              
        if (!backend.pathExists(workDir)) {            
            backend.makeDirs(workDir)
        }
        
        currentDir = workDir
        workspaceDir = workDir       
    }

    function basename(p) {
        if (!p) return ""
        var parts = p.split(/[/\\\\]/)
        return parts.length ? parts[parts.length - 1] : p
    }

    function normalizePath(p) {
        if (!p) return "";
        return ("" + p).replace(/\\/g, "/"); 
    }

    function toFileUrl(localPath) {
        var p = normalizePath(localPath)
        if (!p) return "file:///"
        if (/^[A-Za-z]:\//.test(p)) return "file:///" + p
        if (p.startsWith("/")) return "file://" + p
        return "file:///" + p
    }

    function joinPath(a, b) {
        var as = normalizePath(a)
        var bs = normalizePath(b)
        if (!as) return bs
        if (!bs) return as
        if (as.endsWith("/")) return as + bs
        return as + "/" + bs
    }
    function twoDigits(n) { return n < 10 ? ("0" + n) : ("" + n) }
    function generateTimestamp() 
    {
        var d = new Date()
        return d.getFullYear() + twoDigits(d.getMonth() + 1) + twoDigits(d.getDate()) + "_" + twoDigits(d.getHours()) + twoDigits(d.getMinutes()) + twoDigits(d.getSeconds())
    }

    function filesMatch(path1, path2) {
        if (!path1 || !path2) return false
        
        // 规范化路径（统一使用正斜杠）
        var p1 = normalizePath(path1)
        var p2 = normalizePath(path2)
        
        // 直接比较
        if (p1 === p2) return true
        
        // 比较文件名（用于处理绝对路径vs相对路径的情况）
        var name1 = basename(p1)
        var name2 = basename(p2)
        if (name1 === name2) {
            // 如果文件名相同，检查是否其中一个是绝对路径，另一个是相对路径
            var isAbs1 = p1.indexOf('/') === 0 || /^[A-Za-z]:\//.test(p1)
            var isAbs2 = p2.indexOf('/') === 0 || /^[A-Za-z]:\//.test(p2)
            
            if (isAbs1 !== isAbs2) {
                // 一个是绝对路径，一个是相对路径，检查绝对路径是否包含相对路径
                if (isAbs1) {
                    return p1.endsWith('/' + p2) || p1.includes('/' + p2)
                } else {
                    return p2.endsWith('/' + p1) || p2.includes('/' + p1)
                }
            }
        }
        
        return false
    }

    function ensurePy(filename) {
        if (!filename) return ""
        return filename.toLowerCase().endsWith(".py") ? filename : (filename + ".py")
    }

    function openFile(path) {
        if (!path) return
        for (var i = 0; i < openFiles.length; i++) {
            if (openFiles[i].path === path) {
                switchToTab(i)
                return
            }
        }
        var content = backend ? backend.readFile(path) : ""
        var fobj = { path: path, title: basename(path), content: content, isDirty: false }
        openFiles.push(fobj)
        currentTabIndex = openFiles.length - 1
        // force model update for ListView bound to JS array
        openFiles = openFiles.slice(0)
        editor.suppressCompletion = true
        editor.suppressDirtyFlag = true
        editor.text = content
        editor.suppressCompletion = false
        editor.suppressDirtyFlag = false
        editor.updateLineNumbers()
        if (backend) backend.setActiveFile(path)
        // 切换当前文件断点
        var saved = fileBreakpoints[path]
        breakpointLines = saved ? saved.slice(0) : []
        editor.updateLineNumbers()

        // 如果打开的是JSON文件且当前处于编辑模式，自动加载数据到可视化配置模型
        if (path.endsWith(".json") && !isEditJson) {
            loadParametersFromJson(content)
        }
    }

    function switchToTab(idx) {
        if (idx < 0 || idx >= openFiles.length) return
        currentTabIndex = idx
        var f = openFiles[idx]
        editor.suppressCompletion = true
        editor.suppressDirtyFlag = true
        editor.text = f.content || ""
        editor.suppressCompletion = false
        editor.suppressDirtyFlag = false
        editor.updateLineNumbers()
        if (backend) backend.setActiveFile(f.path || "")
        // 恢复该文件的断点
        var saved = fileBreakpoints[f.path || ""]
        breakpointLines = saved ? saved.slice(0) : []
        editor.updateLineNumbers()
    }

    function closeTab(idx) {
        if (idx < 0 || idx >= openFiles.length) return
        var wasCurrent = (idx === currentTabIndex)
        openFiles.splice(idx, 1)
        openFiles = openFiles.slice(0)
        if (openFiles.length === 0) {
            currentTabIndex = -1
            editor.suppressCompletion = true
            editor.suppressDirtyFlag = true
            editor.text = ""
            editor.suppressCompletion = false
            editor.suppressDirtyFlag = false
            editor.updateLineNumbers()
            return
        }
        if (wasCurrent) {
            var nextIdx = Math.min(idx, openFiles.length - 1)
            switchToTab(nextIdx)
        } else if (idx < currentTabIndex) {
            currentTabIndex = currentTabIndex - 1
        }
    }

    function markCurrentDirty() {
        if (currentTabIndex < 0 || currentTabIndex >= openFiles.length) return
        var f = openFiles[currentTabIndex]
        if (!f.isDirty) {
            f.isDirty = true
            openFiles[currentTabIndex] = f
            // force notify for Repeater bound to array
            openFiles = openFiles.slice(0)
        }
        f.content = editor.text
        openFiles[currentTabIndex] = f
        openFiles = openFiles.slice(0)
    }

    function saveCurrentFile() {
        if (currentTabIndex < 0 || currentTabIndex >= openFiles.length) return false
        var f = openFiles[currentTabIndex]
        if (!f.path) return false
        var ok = backend ? backend.writeFile(f.path, editor.text) : false
        if (ok) {
            f.isDirty = false
            f.content = editor.text
            openFiles[currentTabIndex] = f
            openFiles = openFiles.slice(0)
        }
        return ok
    }

    Timer {
        id: completionTimer
        interval: 300 // 300ms 延迟
        repeat: false
        onTriggered: {
            var cursorPos = editor.cursorPosition
            var text = editor.text
            
            if (cursorPos > 0) {
                var beforeCursor = text.substring(cursorPos - 1, cursorPos)
                var beforeThreeChars = cursorPos > 2 ? text.substring(cursorPos - 3, cursorPos) : ""
                
                // 更宽松的触发条件：字母、数字、下划线
                if (/[a-zA-Z0-9_]/.test(beforeCursor)) {
                    var lines = text.substring(0, cursorPos).split('\n')
                    var currentLine = lines.length - 1
                    var currentColumn = lines[lines.length - 1].length
                    if (backend) backend.requestCompletion(text, currentLine, currentColumn)
                }
            }
        }
    }

    Popup {
        id: completionPopup
        width: 300
        height: Math.min(completionView.contentHeight + 18, 400)
        padding: 8
        modal: false
        focus: false
        opacity: 0 // Initially invisible to prevent flicker
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
        
        // 动态定位在光标附近
        property point cursorPos: Qt.point(0, 0)
        
        function updatePosition() {
            // 使用与 CodeEditor 根相同的坐标系，避免坐标系不一致导致偏移
            var rect = editor.cursorRectangle
            var topLeft = editor.mapToItem(codeEditorRoot, rect.x, rect.y)
            var desiredX = Math.round(topLeft.x)
            var desiredY = Math.round(topLeft.y + rect.height + 8) // 下方 8px

            // 边界约束（窗口坐标系）
            var minMargin = 4
            var maxX = codeEditorRoot.width - width - minMargin
            var maxY = codeEditorRoot.height - height - minMargin

            var finalX = Math.max(minMargin, Math.min(desiredX, maxX))
            var finalY = desiredY
            // 如果下方容不下，则显示在上方 8px
            if (finalY > maxY) {
                finalY = Math.round(topLeft.y - height - 8)
            }
            finalY = Math.max(minMargin, Math.min(finalY, maxY))

            x = finalX
            y = finalY
        }
        
        background: Rectangle {
            color: "#2D3139"
            border.color: Qt.rgba(255/255, 255/255, 255/255, 0.2)
            border.width: 1
            radius: 6
            
            // 添加外层阴影效果
            Rectangle {
                anchors.fill: parent
                anchors.margins: -3
                color: "transparent"
                border.color: Qt.rgba(0, 0, 0, 0.4)
                border.width: 3
                radius: parent.radius + 3
                z: -1
            }
        }

        ListView {
            id: completionView
            anchors.fill: parent
            clip: true
            model: []
            currentIndex: 0
            focus: false
            keyNavigationEnabled: true
            highlightFollowsCurrentItem: true
            spacing: 2
            
            highlight: Rectangle {
                color: Qt.rgba(0/255, 87/255, 255/255, 0.2)
                radius: 4
                border.color: "#0057FF"
                border.width: 1
                
                Behavior on color {
                    ColorAnimation { duration: 150 }
                }
            }
            
            delegate: ItemDelegate {
                id: delegateItem
                width: completionView.width
                height: 30
                
                background: Rectangle {
                    color: delegateItem.hovered ? Qt.rgba(255/255, 255/255, 255/255, 0.1) : "transparent"
                    radius: 4
                    
                    Behavior on color {
                        ColorAnimation { duration: 100 }
                    }
                }
                
                Text {
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.leftMargin: 12
                    text: modelData
                    color: parent.ListView.isCurrentItem ? "#FFFFFF" : "#E0E0E0"
                    font.family: "Courier"
                    font.pointSize: 10
                    font.weight: parent.ListView.isCurrentItem ? Font.Medium : Font.Normal
                    
                    Behavior on color {
                        ColorAnimation { duration: 100 }
                    }
                }

                onClicked: {
                    completionView.currentIndex = index
                    editor.insertCompletion(modelData)
                    completionPopup.close()
                }
            }
            
            Keys.onPressed: (event) => {
                if (event.key === Qt.Key_Up) {
                    if (currentIndex > 0) currentIndex--
                    event.accepted = true
                } else if (event.key === Qt.Key_Down) {
                    if (currentIndex < model.length - 1) currentIndex++
                    event.accepted = true
                } else if (event.key === Qt.Key_Enter || event.key === Qt.Key_Return) {
                    if (currentIndex >= 0 && currentIndex < model.length) {
                        editor.insertCompletion(model[currentIndex])
                        completionPopup.close()
                    }
                    event.accepted = true
                } else if (event.key === Qt.Key_Escape) {
                    completionPopup.close()
                    editor.forceActiveFocus()
                    event.accepted = true
                }
            }
        }
        
        onOpened: {
            updatePosition()
            editor.forceActiveFocus()
            opacity = 1
        }
        onVisibleChanged: if (visible) updatePosition()
        onClosed: {
            opacity = 0
        }
    }

    Timer {
        id: progressiveOutputTimer
        interval: 5 
        repeat: true
        property string fullText: ""
        property var textLines: []
        property int currentLineIndex: 0
        property string currentDisplayText: ""
        
        onTriggered: {
            if (currentLineIndex >= textLines.length) 
            {
                stop()
                Qt.callLater(function() {
                    consoleScrollView.scrollToBottom()
                })
                return
            }
            
            if (currentLineIndex === 0) 
            {
                currentDisplayText = textLines[0]
            } 
            else 
            {
                currentDisplayText += "\n" + textLines[currentLineIndex]
            }
            
            consoleArea.text = currentDisplayText
            currentLineIndex++
                      
            consoleScrollView.scrollToBottom()
                      
        }
        
        function startProgressiveOutput(text) {
            fullText = text
            textLines = text.split('\n')
            currentLineIndex = 0
            currentDisplayText = ""
            interval = 5 // 重置为初始间隔
            start()
        }
    }

    // 监听参数文件切换信号
    Connections {
        target: typeof OperateApi !== 'undefined' ? OperateApi : null
        ignoreUnknownSignals: true
        
        function onSetupFileChanged(setupFileName) {
            console.log("Setup file changed to:", setupFileName)
            setCurrentSetupFile(setupFileName)
        }
    }
    
    Connections {
        target: backend
        ignoreUnknownSignals: true
        function onDebugStarted() { isDebugging = true }
        function onOutputReady(output) {
            if (progressiveOutputTimer.running) {
                progressiveOutputTimer.stop()
            }
            consoleArea.clear()
            consoleArea.color = "#f8f8f2"

            // 检查是否是Python解释器加载消息
            if (output && output.indexOf("python_version_config") !== -1) {
                // 更新pythonVersion文本显示
                var startIndex = output.indexOf(": ")
                if (startIndex !== -1) {
                    var pythonPath = output.substring(startIndex + 2);
                    pythonVersion.text = "Python " + backend.get_python_version(pythonPath);
                    pythonPathTextField.text = pythonPath;
                    pythonVersionPopup.currentIndex = 0;
                }
                return
            }
            
            bottomPanel.currentTabIndex = 0
            
            var fullOutputText = qsTr("--- output ---\n") + output
            
            var lines = fullOutputText.split('\n')
            if (lines.length <= 3) {
                consoleArea.text = fullOutputText
                consoleScrollView.scrollToBottom()
            } 
            else 
            {
                progressiveOutputTimer.startProgressiveOutput(fullOutputText)
            }
        }
        function onErrorReady(error) {
            // 停止之前的渐进输出
            if (progressiveOutputTimer.running) {
                progressiveOutputTimer.stop()
            }
            
            // 清除并准备新的错误输出
            consoleArea.clear()
            consoleArea.color = "#f92672"
            
            // 自动切换到输出 tab 显示错误信息
            bottomPanel.currentTabIndex = 0
            
            // 准备完整的错误文本
            var fullErrorText = qsTr("--- error ---\n") + error
            
            // 如果错误内容较短（少于3行），直接显示，否则使用渐进式
            var lines = fullErrorText.split('\n')
            if (lines.length <= 3) {
                consoleArea.text = fullErrorText
                consoleScrollView.scrollToBottom()
            } else {
                // 开始渐进式输出
                progressiveOutputTimer.startProgressiveOutput(fullErrorText)
            }
        }
        function onCompletionReady(suggestions) {
            if (suggestions.length > 0) {
                completionView.model = suggestions
                completionView.currentIndex = 0
                if (!completionPopup.visible) {
                    completionPopup.updatePosition()
                    completionPopup.open()
                }
            } else {
                completionPopup.close()
            }
        }
        function onDebugStopped(filePath, line, localsJson) {
            isDebugging = true
            currentDebugLine = line
            try {
                var arr = JSON.parse(localsJson)
                varsView.model = arr
                // 自动切换到变量 tab 显示调试信息
                bottomPanel.currentTabIndex = 1
            } catch (e) {
                varsView.model = []
            }
            
            // 处理多文件调试：检查是否需要切换到不同的文件
            var needSwitchFile = false
            var targetFilePath = ""
            
            if (filePath && filePath.length > 0) {
                // 规范化文件路径
                var normalizedFilePath = normalizePath(filePath)
                
                // 检查当前打开的文件是否匹配
                var currentFilePath = ""
                if (currentTabIndex >= 0 && currentTabIndex < openFiles.length && openFiles[currentTabIndex]) {
                    currentFilePath = normalizePath(openFiles[currentTabIndex].path)
                }
                
                // 如果当前文件不匹配，尝试找到匹配的文件
                if (!currentFilePath || !filesMatch(currentFilePath, normalizedFilePath)) {
                    // 首先在已打开的文件中查找
                    var foundTabIndex = -1
                    for (var i = 0; i < openFiles.length; i++) {
                        if (openFiles[i] && filesMatch(normalizePath(openFiles[i].path), normalizedFilePath)) {
                            foundTabIndex = i
                            break
                        }
                    }
                    
                    if (foundTabIndex >= 0) {
                        // 切换到已找到的标签
                        switchToTab(foundTabIndex)
                    } else {
                        // 尝试打开新文件
                        var possiblePaths = [
                            normalizedFilePath,
                            joinPath(algorithmPath, basename(normalizedFilePath)),
                            joinPath(currentDir, basename(normalizedFilePath)),
                            joinPath(workspaceDir, basename(normalizedFilePath))
                        ]
                        
                        var openedSuccessfully = false
                        for (var j = 0; j < possiblePaths.length; j++) {
                            var testPath = possiblePaths[j]
                            if (testPath && backend && backend.pathExists(testPath)) {
                                openFile(testPath)
                                openedSuccessfully = true
                                break
                            }
                        }
                        
                        if (!openedSuccessfully) {
                            // 如果无法找到文件，仍然更新调试状态，但在当前文件中显示
                            console.warn("Debug: Cannot find file to open:", normalizedFilePath)
                        }
                    }
                }
            }
            
            // 更新当前文件的调试行号和光标位置
            var pos = 0
            if (line > 1) {
                var parts = editor.text.split('\n')
                for (var i = 0; i < Math.min(line - 1, parts.length); i++) {
                    pos += parts[i].length + 1
                }
            }
            var prev = editor.cursorPosition
            editor.suppressCompletion = true
            editor.cursorPosition = pos
            completionPopup.close()
            editor.cursorPosition = prev
            editor.suppressCompletion = false
            editor.updateLineNumbers()
        }
        function onDebugFinished() {
            isDebugging = false
            currentDebugLine = 0
            varsView.model = []
            editor.updateLineNumbers()
        }
        function onPythonInterpreter(pythonInterpreter) 
        {
            pythonVersionPopup.isLoading = false
            for(var key in pythonInterpreter)
            {
                pythonVersionModel.append({versionInfo:pythonInterpreter[key].version,filePath:pythonInterpreter[key].path})
            }
        }
        function onPythonPathEmpty(isEmpty) {         
            pythonVersionRect.showBreathingEffect = isEmpty
        }
    }

    SplitView
    {
        orientation:Qt.Horizontal
        anchors.fill:parent
        spacing:1
        Rectangle
        {
            id:fileExplorerRect
            implicitWidth: 250
            height: codeEditorRoot.height
            topLeftRadius:20
            bottomLeftRadius:20
            color:Qt.rgba(255/255,255/255,255/255,0.1)
            SplitView.maximumWidth:320
            SplitView.minimumWidth:200    
            FileManagerPanel
            {
                id:fileManagerPanel
                anchors.fill:parent
                
                // 处理来自FileManagerPanel的信号
                onCheckCustomAlgorithm: {
                    console.log("Centralized custom algorithm checking started")
                    var hasCustom = checkCustomAlgorithmStatus()
                    console.log("Custom algorithm check result:", hasCustom)
                    if (hasCustom)
                    {
                        fileManagerPanel.executeApply()
                    }
                    else
                    {
                        noCustomAlgorithmDialog.open()
                    }
                }
                
                onExecuteApplyDirectly:
                {
                    var jsonContent = ""
                    var useEditorContent = false

                    // 尝试获取JSON内容
                    if (currentTabIndex >= 0 && currentTabIndex < openFiles.length && openFiles[currentTabIndex]) 
                    {
                        var currentFile = openFiles[currentTabIndex]

                        if (currentFile.path.endsWith(".json")) 
                        {                          
                            jsonContent = editor.text
                            useEditorContent = true                          
                        } 
                    } 
                    if (!useEditorContent && algorithmPath && algorithmPath.length > 0) 
                    {
                        var paramsPath = joinPath(algorithmPath, "parameters.json")
                        if (backend && backend.pathExists(paramsPath)) 
                        {
                            jsonContent = backend.readFile(paramsPath)                           
                        } else {
                            console.log("parameters.json file not found at:", paramsPath)
                        }
                    }

                    if (jsonContent && jsonContent.length > 0) 
                    {
                        try {
                            var jsonData = JSON.parse(jsonContent)                          
                            if (!jsonData.equation || Object.keys(jsonData.equation).length === 0) {
                                console.log("No equation data found in JSON")
                                if (OperateApi && OperateApi.postMsgInfo) {
                                    OperateApi.postMsgInfo(1, qsTr("No equation data found in parameters.json. Please configure the equation first."))
                                }
                                return
                            }

                            // 复制自定义算法到algorithm_plugins目录
                            if (codeEditorRoot.hasCustomAlgorithm && algorithmPath && algorithmPath.length > 0) {
                                if (backend && backend.copyCustomAlgorithmToPlugins) {
                                    try {
                                        var copySuccess = backend.copyCustomAlgorithmToPlugins(algorithmPath)
                                        if (!copySuccess) {
                                            console.log("Warning: Failed to copy custom algorithm to plugins directory")
                                        }
                                    } catch (error) {
                                        console.log("Error copying custom algorithm:", error.toString())
                                    }
                                }
                            }

                            if (OperateApi && OperateApi.addCustomEquationToConfig)
                            {
                                OperateApi.addCustomEquationToConfig(jsonContent)
                                hasSuccessfullyApplied = true
                            }                            
                        } 
                        catch (error) 
                        {
                            if (OperateApi && OperateApi.postMsgInfo) 
                            {
                                OperateApi.postMsgInfo(2, qsTr("Invalid JSON format: %1").arg(error.toString()))
                            }
                        }
                    } 
                    else 
                    {
                        if (OperateApi && OperateApi.postMsgInfo) 
                        {
                            OperateApi.postMsgInfo(1, qsTr("No equation data found in parameters.json. Please configure the equation first."))
                        }
                    }
                }
            }                   
        }
        handle: Rectangle {
            implicitWidth:6
            color: fileExplorerRect.color
            Rectangle {
                id: visualHandle
                width: 0
                height: parent.height
                color: "transparent"
                anchors.centerIn: parent
                Behavior on width { 
                    NumberAnimation { duration: 150 }
                }
            }               
            HoverHandler {
                acceptedDevices: PointerDevice.Mouse
                cursorShape:Qt.SizeHorCursor
                onHoveredChanged: {
                    if (hovered) {
                        visualHandle.color = Qt.rgba(255/255,255/255,255/255,0.2)
                        visualHandle.width = 8;
                    } else {
                        visualHandle.color = "transparent"
                        visualHandle.width = 0;
                    }
                }
            }
        }
        Item
        {
            id:editorRect      
            SplitView.fillWidth:true
            SplitView.fillHeight:true           
            ColumnLayout {
                anchors.fill: parent
                spacing: 0
                SplitView {
                    id: splitView
                    orientation: Qt.Vertical
                    Layout.fillWidth: true
                    Layout.fillHeight: true

                    RowLayout {
                        SplitView.fillWidth:true
                        SplitView.preferredHeight: editorRect.height *0.65
                        SplitView.maximumHeight: editorRect.height *0.8
                        SplitView.minimumHeight: editorRect.height *0.3
                        spacing: 0
                       
                        // 中央区域：标签栏 + 行号 + 编辑器
                        ColumnLayout {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            spacing: 0
                            Rectangle
                            {
                                id:openTabBarRect
                                Layout.preferredHeight: 55
                                Layout.minimumHeight: 55
                                Layout.maximumHeight: 55
                                Layout.fillWidth: true
                                color:Qt.rgba(255/255,255/255,255/255,0.05)                                                        
                                Item
                                {      
                                    height:parent.height
                                    anchors.left:parent.left
                                    anchors.right:runButton.left
                                    anchors.rightMargin:10
                                    ListView
                                    {
                                        id: tabList
                                        width:parent.width
                                        height:parent.height
                                        anchors.verticalCenter:parent.verticalCenter
                                        orientation:ListView.Horizontal
                                        flickableDirection: Flickable.HorizontalFlick
                                        model:openFiles
                                        clip:true
                                        z: 1
                                        delegate:Rectangle
                                        {
                                            width:tabTitle.implicitWidth + 10 + 10+ 10 + 16 + 26
                                            height:ListView.view.height
                                            color:if(index === currentTabIndex) 
                                            {
                                                return  Qt.rgba(255/255,255/255,255/255,0.2)
                                            }
                                            else
                                            {
                                                return perTabMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                            }
                                            MouseArea
                                            {
                                                id:perTabMouse
                                                anchors.fill:parent
                                                hoverEnabled: true                                                   
                                                onClicked:
                                                {
                                                    switchToTab(index)
                                                }                                                                                                                                             
                                                Image
                                                {
                                                    source: {
                                                        if (modelData.path.endsWith(".py")) {
                                                            "../../image/icon-python.png"
                                                        } else if (modelData.path.endsWith(".json")) {
                                                            "../../image/icon-json.png"
                                                        } else if (modelData.path.endsWith(".md")) {
                                                            "../../image/icon-Markdown.png"
                                                        } else {
                                                            "../../image/icon-file.png"
                                                        }
                                                    }
                                                    width:16
                                                    height:16
                                                    anchors.verticalCenter:parent.verticalCenter
                                                    anchors.left:parent.left
                                                    anchors.leftMargin:10
                                                }                                           
                                                Text
                                                {
                                                    id:tabTitle
                                                    text:modelData.title
                                                    color:"#FFF"
                                                    font.family:"微软雅黑"
                                                    font.pixelSize:14
                                                    anchors.verticalCenter:parent.verticalCenter
                                                    anchors.left:parent.left
                                                    anchors.leftMargin:16 + 10 + 10
                                                }
                                                Rectangle {
                                                    id:modifyTabRect
                                                    width: 8
                                                    height: 8
                                                    radius: 4
                                                    color: "#FFFFFF"
                                                    visible: modelData.isDirty && !perCloseTabMouse.containsMouse
                                                    anchors.centerIn:closeTabRect
                                                }
                                                Rectangle
                                                {
                                                    id:closeTabRect
                                                    width:18
                                                    height:18

                                                    visible:perTabMouse.containsMouse
                                                    color:perCloseTabMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                    anchors.verticalCenter:parent.verticalCenter
                                                    anchors.right:parent.right
                                                    anchors.rightMargin:10
                                                    radius:4
                                                    Image
                                                    {
                                                        source: "../../image/tabClose.png"
                                                        width:12
                                                        height:12
                                                        anchors.centerIn:parent
                                                        visible:!modifyTabRect.visible
                                                    }                                                  
                                                    MouseArea
                                                    {
                                                        id:perCloseTabMouse
                                                        anchors.fill:parent
                                                        hoverEnabled: true
                                                        cursorShape: Qt.PointingHandCursor
                                                        onClicked:
                                                        {
                                                            closeTab(index)
                                                        }
                                                    }
                                                }
                                            }                                                   
                                        }
                                        HoverHandler {
                                            id: tabListHover
                                            acceptedDevices: PointerDevice.Mouse
                                        }
                                        ScrollBar.horizontal: ScrollBar {
                                            id: hbar
                                            hoverEnabled: true
                                            interactive: true
                                            policy: ScrollBar.AsNeeded
                                            height: 8
                                            orientation: Qt.Horizontal
                                            background: null
                                            contentItem: Rectangle {
                                                visible: parent.size < 1.0 && parent.policy !== ScrollBar.AlwaysOff
                                                color: hbar.pressed ? "#505050" : (hbar.hovered ? "#707070" : Qt.rgba(1, 1, 1, 0.2))
                                                radius: height / 2
                                            }
                                            visible: (tabListHover.hovered || hbar.hovered || hbar.pressed) && tabList.contentWidth > tabList.width
                                        }
                                    }
                                }
                                Rectangle
                                {
                                    id:runButton
                                    visible: openFiles.length > 0 && currentTabIndex >= 0 && currentTabIndex < openFiles.length && openFiles[currentTabIndex] && openFiles[currentTabIndex].path.endsWith(".py")
                                    width:24
                                    height:24
                                    anchors.right:debugButton.left
                                    anchors.rightMargin:10
                                    anchors.verticalCenter:parent.verticalCenter
                                    color:runMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                    radius:4
                                    Image
                                    {
                                        source: "../../image/icon-run.png"
                                        width:18
                                        height:18
                                        anchors.centerIn:parent
                                    }                                   
                                    MouseArea
                                    {
                                        id:runMouse
                                        anchors.fill:parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        ToolTip
                                        {
                                            id: runTipControl
                                            visible: runMouse.containsMouse
                                            delay: 100
                                            y: parent.height + 6
                                            x: {
                                                var p = runMouse.mapToItem(codeEditorRoot, 0, 0)
                                                var centered = (parent.width - runTip.width) * 0.5
                                                var minX = -p.x
                                                var maxX = codeEditorRoot.width - p.x - runTip.width
                                                return Math.max(minX + 6, Math.min(centered, maxX - 6))
                                            }
                                            timeout: 2000
                                            background: CustomToolTip
                                            {
                                                id: runTip
                                                text: qsTr("run this python file")
                                                arrowPosition: 0
                                                arrowOffset: {
                                                    var targetCenter = runMouse.width * 0.5
                                                    return targetCenter - runTipControl.x - runTip.width * 0.5
                                                }
                                                arrowSize:6
                                                borderColor:Qt.rgba(1,1,1,0.07)
                                                backgroundColor: Qt.rgba(0,0,0)
                                                textColor: "#FFF"
                                            }
                                        }
                                        onClicked: {
                                            if (backend) {
                                                // 准备所有文件数据用于保存
                                                var filesData = []
                                                for (var i = 0; i < openFiles.length; i++) {
                                                    var file = openFiles[i]
                                                    if (file) {
                                                        var content = (i === currentTabIndex) ? editor.text : file.content
                                                        filesData.push({
                                                            path: file.path || "",
                                                            content: content,
                                                            isDirty: file.isDirty || false
                                                        })
                                                    }
                                                }
                                                
                                                // 获取当前文件信息
                                                var currentFilePath = ""
                                                var isDirty = false
                                                if (currentTabIndex >= 0 && currentTabIndex < openFiles.length && openFiles[currentTabIndex]) {
                                                    currentFilePath = openFiles[currentTabIndex].path || ""
                                                    isDirty = openFiles[currentTabIndex].isDirty || false
                                                }
                                                
                                                // 使用新的多文件运行方法
                                                backend.runCodeWithDependencies(editor.text, currentFilePath, isDirty, filesData)
                                                
                                                // 将所有文件标记为已保存
                                                for (var j = 0; j < openFiles.length; j++) {
                                                    if (openFiles[j] && openFiles[j].isDirty) {
                                                        openFiles[j].isDirty = false
                                                        if (j === currentTabIndex) {
                                                            openFiles[j].content = editor.text
                                                        }
                                                    }
                                                }
                                                openFiles = openFiles.slice(0) // 触发更新
                                            }
                                        }
                                    }
                                }
                                Rectangle
                                {
                                    id:debugButton
                                    visible: openFiles.length > 0 && currentTabIndex >= 0 && currentTabIndex < openFiles.length && openFiles[currentTabIndex] && openFiles[currentTabIndex].path.endsWith(".py")
                                    width:24
                                    height:24
                                    anchors.right:parent.right
                                    anchors.rightMargin:10
                                    anchors.verticalCenter:parent.verticalCenter
                                    color:debugMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                    radius:4
                                    Image
                                    {
                                        source: isDebugging ? "../../image/icon-stop.png" : "../../image/icon-debug.png"
                                        width:18
                                        height:18
                                        anchors.centerIn:parent
                                    }
                                    MouseArea
                                    {
                                        id:debugMouse
                                        anchors.fill:parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        ToolTip
                                        {
                                            id: debugTipControl
                                            visible: debugMouse.containsMouse
                                            delay: 100
                                            y: parent.height + 6
                                            x: {
                                                var p = debugMouse.mapToItem(codeEditorRoot, 0, 0)
                                                var centered = (parent.width - debugTip.width) * 0.5
                                                var minX = -p.x
                                                var maxX = codeEditorRoot.width - p.x - debugTip.width
                                                return Math.max(minX + 6, Math.min(centered, maxX - 6))
                                            }
                                            timeout: 2000
                                            background: CustomToolTip
                                            {
                                                id: debugTip
                                                text: qsTr("debug this python file")
                                                arrowPosition: 0
                                                arrowOffset: {
                                                    var targetCenter = debugMouse.width * 0.5
                                                    return targetCenter - debugTipControl.x - debugTip.width * 0.5
                                                }
                                                arrowSize:6
                                                borderColor:Qt.rgba(1,1,1,0.07)
                                                backgroundColor: Qt.rgba(0,0,0)
                                                textColor: "#FFF"
                                            }
                                        }
                                        onClicked:{
                                            if (!backend) return 
                                            if(isDebugging)
                                            {
                                                backend.debugStop()                                             
                                            }
                                            else 
                                            {
                                                // 准备所有文件数据用于保存
                                                var filesData = []
                                                for (var i = 0; i < openFiles.length; i++) {
                                                    var file = openFiles[i]
                                                    if (file) {
                                                        var content = (i === currentTabIndex) ? editor.text : file.content
                                                        filesData.push({
                                                            path: file.path || "",
                                                            content: content,
                                                            isDirty: file.isDirty || false
                                                        })
                                                    }
                                                }
                                                
                                                // 获取当前文件信息
                                                var currentFilePath = ""
                                                var isDirty = false
                                                if (currentTabIndex >= 0 && currentTabIndex < openFiles.length && openFiles[currentTabIndex]) {
                                                    currentFilePath = openFiles[currentTabIndex].path || ""
                                                    isDirty = openFiles[currentTabIndex].isDirty || false
                                                }
                                                
                                                // 使用新的多文件调试方法
                                                backend.startDebugWithDependencies(editor.text, breakpointLines, currentFilePath, isDirty, filesData)                                               
                                                // 将所有文件标记为已保存
                                                for (var j = 0; j < openFiles.length; j++) {
                                                    if (openFiles[j] && openFiles[j].isDirty) {
                                                        openFiles[j].isDirty = false
                                                        if (j === currentTabIndex) {
                                                            openFiles[j].content = editor.text
                                                        }
                                                    }
                                                }
                                                openFiles = openFiles.slice(0) // 触发更新                                                                                           
                                            }
                                        }
                                    }
                                }                                  
                                Rectangle
                                {
                                    id:editJsonButton
                                    visible: openFiles.length > 0 && currentTabIndex >= 0 && currentTabIndex < openFiles.length && openFiles[currentTabIndex] && openFiles[currentTabIndex].path.endsWith(".json")
                                    width:24
                                    height:24
                                    anchors.right:saveJsonButton.left
                                    anchors.rightMargin:10
                                    anchors.verticalCenter:parent.verticalCenter
                                    color:editJsonMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                    radius:4
                                    Image
                                    {
                                        source: "../../image/icon-edit.png"
                                        width:16
                                        height:16
                                        anchors.centerIn:parent
                                    }
                                    MouseArea
                                    {
                                        id:editJsonMouse
                                        anchors.fill:parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        ToolTip
                                        {
                                            id: editJsonTipControl
                                            visible: editJsonMouse.containsMouse
                                            delay: 100
                                            y: parent.height + 6
                                            x: {
                                                var p = editJsonMouse.mapToItem(codeEditorRoot, 0, 0)
                                                var centered = (parent.width - editJsonTip.width) * 0.5
                                                var minX = -p.x
                                                var maxX = codeEditorRoot.width - p.x - editJsonTip.width
                                                return Math.max(minX + 6, Math.min(centered, maxX - 6))
                                            }
                                            timeout: 2000
                                            background: CustomToolTip
                                            {
                                                id: editJsonTip
                                                text: qsTr("edit this json file")
                                                arrowPosition: 0
                                                arrowOffset: {
                                                    var targetCenter = editJsonMouse.width * 0.5
                                                    return targetCenter - editJsonTipControl.x - editJsonTip.width * 0.5
                                                }
                                                arrowSize:6
                                                borderColor:Qt.rgba(1,1,1,0.07)
                                                backgroundColor: Qt.rgba(0,0,0)
                                                textColor: "#FFF"
                                            }
                                        }
                                        onClicked:{
                                            isEditJson = !isEditJson

                                            // 当从编辑模式切换到可视化模式时，加载JSON数据到模型
                                            if (!isEditJson && openFiles.length > 0 && currentTabIndex >= 0 &&
                                                currentTabIndex < openFiles.length && openFiles[currentTabIndex] &&
                                                openFiles[currentTabIndex].path.endsWith(".json")) {

                                                // 获取当前编辑器中的JSON内容
                                                var jsonContent = editor.text

                                                // 加载JSON数据到可视化配置模型
                                                loadParametersFromJson(jsonContent)
                                            }
                                        }
                                    }
                                }
                                Rectangle
                                {
                                    id:saveJsonButton
                                    visible: openFiles.length > 0 && currentTabIndex >= 0 && currentTabIndex < openFiles.length && openFiles[currentTabIndex] && openFiles[currentTabIndex].path.endsWith(".json")
                                    width:24
                                    height:24
                                    anchors.right:parent.right
                                    anchors.rightMargin:10
                                    anchors.verticalCenter:parent.verticalCenter
                                    color:saveJsonMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                    radius:4
                                    Image
                                    {
                                        source: "../../image/save.png"
                                        width:16
                                        height:16
                                        anchors.centerIn:parent
                                    }
                                    MouseArea
                                    {
                                        id:saveJsonMouse
                                        anchors.fill:parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        ToolTip
                                        {
                                            id: saveJsonTipControl
                                            visible: saveJsonMouse.containsMouse
                                            delay: 100
                                            y: parent.height + 6
                                            x: {
                                                var p = saveJsonMouse.mapToItem(codeEditorRoot, 0, 0)
                                                var centered = (parent.width - saveJsonTip.width) * 0.5
                                                var minX = -p.x
                                                var maxX = codeEditorRoot.width - p.x - saveJsonTip.width
                                                return Math.max(minX + 6, Math.min(centered, maxX - 6))
                                            }
                                            timeout: 2000
                                            background: CustomToolTip
                                            {
                                                id: saveJsonTip
                                                text: qsTr("save this json file")
                                                arrowPosition: 0
                                                arrowOffset: {
                                                    var targetCenter = saveJsonMouse.width * 0.5
                                                    return targetCenter - saveJsonTipControl.x - saveJsonTip.width * 0.5
                                                }
                                                arrowSize:6
                                                borderColor:Qt.rgba(1,1,1,0.07)
                                                backgroundColor: Qt.rgba(0,0,0)
                                                textColor: "#FFF"
                                            }
                                        }
                                        onClicked:{
                                            console.log("Save button clicked")                                                                                                                    
                                            let equationObj = 
                                            {
                                                equation:{},
                                                boundaryCondition:[],
                                                discreteFormat:[],
                                                initialCondition:[],
                                                hamiltonian:[]
                                            }
                                            var currentEquationId = ""  // 存储当前方程ID
                                            for(var i = 0; i < equationInfoList.count; i++)
                                            {                                              
                                                if(equationInfoList.get(i).itemType === "equation")
                                                {
                                                    var subItems = equationInfoList.get(i).subItems.get(0).subItems                                                  
                                                    for(var j = 0; j < subItems.count; j++)
                                                    {
                                                        if(subItems.get(j).itemType === "latex_display")
                                                        {
                                                            continue
                                                        }    
                                                        // 只检查必填字段（标题包含*）的值是否为空
                                                        if(subItems.get(j).value === "" && (subItems.get(j).title || "").indexOf("*") !== -1)
                                                        {
                                                            subItems.get(j).forceError = true
                                                            for(var i = 0; i < paramTypeModel.count; i++)
                                                            {
                                                                paramTypeModel.setProperty(i,"selected",false)
                                                            }
                                                            paramTypeModel.setProperty(1,"selected",true)
                                                            currentParamType = paramTypeModel.get(1).itemType
                                                            showMsg(1,qsTr("parameter value cannot be empty,please check."))
                                                            return
                                                        }                                                     
                                                        if(subItems.get(j).itemType === "type")
                                                        {
                                                            currentEquationId = subItems.get(j).value  // 保存方程ID
                                                            equationObj.type = subItems.get(j).value
                                                            equationObj.equation[subItems.get(j).itemType] = "equation_" + subItems.get(j).value
                                                            continue
                                                        }                                                
                                                        equationObj.equation[subItems.get(j).itemType] = subItems.get(j).value
                                                    }
                                                    equationObj.equation["customEquationPath"] = codeEditorRoot.algorithmPath
                                                    // 保存选中的分组
                                                    if (selectedGroupIndex && selectedGroupIndex.length > 0) {
                                                        equationObj.equation["groupIndex"] = selectedGroupIndex
                                                    }
                                                }
                                                else if(equationInfoList.get(i).itemType === "equation parameter")
                                                {
                                                    var par_fix = []
                                                    var subItems = equationInfoList.get(i).subItems
                                                    for(var j = 0; j < subItems.count; j++)
                                                    {
                                                        var parameterObj ={}
                                                        var parameters = subItems.get(j).subItems
                                                         
                                                        for(var k = 0; k < parameters.count; k++)
                                                        {
                                                            // 只检查必填字段（标题包含*）的值是否为空
                                                            if(parameters.get(k).value === "" && (parameters.get(k).title || "").indexOf("*") !== -1)
                                                            {
                                                                parameters.get(k).forceError = true
                                                                for(var i = 0; i < paramTypeModel.count; i++)
                                                                {
                                                                    paramTypeModel.setProperty(i,"selected",false)
                                                                }
                                                                paramTypeModel.setProperty(1,"selected",true)
                                                                currentParamType = paramTypeModel.get(1).itemType
                                                                showMsg(1,qsTr("parameter value cannot be empty,please check."))
                                                                return
                                                            }  
                                                            parameterObj[parameters.get(k).itemType] = parameters.get(k).value                                                          
                                                        }
                                                        par_fix.push(parameterObj)
                                                    }
                                                    equationObj.equation.par_fix = par_fix
                                                }
                                                else if(equationInfoList.get(i).itemType === "custom function")
                                                {
                                                    var par_func = []
                                                    var functions = equationInfoList.get(i).subItems
                                                    for(var j = 0; j < functions.count; j++)
                                                    {
                                                        var parameterObj ={}
                                                        var funcInfos = functions.get(j).subItems
                                                        for(var k = 0; k < funcInfos.count; k++)
                                                        {
                                                            // 只检查必填字段（标题包含*）的值是否为空
                                                            if(funcInfos.get(k).value === "" && (funcInfos.get(k).title || "").indexOf("*") !== -1)
                                                            {
                                                                funcInfos.get(k).forceError = true
                                                                for(var i = 0; i < paramTypeModel.count; i++)
                                                                {
                                                                    paramTypeModel.setProperty(i,"selected",false)
                                                                }
                                                                paramTypeModel.setProperty(1,"selected",true)
                                                                currentParamType = paramTypeModel.get(1).itemType
                                                                showMsg(1,qsTr("parameter value cannot be empty,please check."))
                                                                return
                                                            }  
                                                            parameterObj[funcInfos.get(k).itemType] = funcInfos.get(k).value                                                          
                                                        }
                                                        var parList = []
                                                        var parItems = functions.get(j).functionParameters
                                                        for(var l = 0; l < parItems.count; l++)
                                                        {
                                                            var parDetailItems = parItems.get(l).parameters
                                                            var parDetailObj ={}
                                                            for(var m = 0; m < parDetailItems.count; m++)                                                      
                                                            {                                                              
                                                                // 只检查必填字段（标题包含*）的值是否为空
                                                                if(parDetailItems.get(m).value === "" && (parDetailItems.get(m).title || "").indexOf("*") !== -1)
                                                                {
                                                                    parDetailItems.get(m).forceError = true
                                                                    showMsg(1,qsTr("parameter value cannot be empty,please check."))
                                                                    return
                                                                }  
                                                                parDetailObj[parDetailItems.get(m).itemType] = parDetailItems.get(m).value                                                                                                                      
                                                            }
                                                            parList.push(parDetailObj)
                                                        }
                                                        parameterObj.par = parList
                                                        par_func.push(parameterObj)
                                                    }
                                                    equationObj.equation.par_func = par_func
                                                }
                                                else if(equationInfoList.get(i).itemType === "hamiltonian")
                                                {
                                                    var hamiltonian = []
                                                    var subItems = equationInfoList.get(i).subItems
                                                    var hamiltonianObj ={}
                                                    for(var j = 0; j < subItems.count; j++)
                                                    {                                                      
                                                        var parameters = subItems.get(j).subItems
                                                        hamiltonianObj["latex"] = "--"
                                                        for(var k = 0; k < parameters.count; k++)
                                                        {
                                                            if(parameters.get(k).itemType === "latex_display")
                                                            {
                                                                continue
                                                            } 
                                                            if(parameters.get(k).itemType === "type" && j === 0)
                                                            {
                                                                equationObj.equation["hamiltonian"] = "hamiltonian_" + parameters.get(k).value                                                              
                                                            }
                                                            // 只检查必填字段（标题包含*）的值是否为空
                                                            if(parameters.get(k).value === "" && (parameters.get(k).title || "").indexOf("*") !== -1)
                                                            {
                                                                parameters.get(k).forceError = true
                                                                for(var i = 0; i < paramTypeModel.count; i++)
                                                                {
                                                                    paramTypeModel.setProperty(i,"selected",false)
                                                                }
                                                                paramTypeModel.setProperty(1,"selected",true)
                                                                currentParamType = paramTypeModel.get(1).itemType
                                                                showMsg(1,qsTr("parameter value cannot be empty,please check."))
                                                                return
                                                            }  
                                                            if(parameters.get(k).itemType === "type")
                                                            {
                                                                hamiltonianObj[parameters.get(k).itemType] = "hamiltonian_" + parameters.get(k).value
                                                                continue
                                                            }
                                                            hamiltonianObj[parameters.get(k).itemType] = parameters.get(k).value                                                          
                                                        }
                                                        var derivatives = subItems.get(j).derivatives
                                                        if(derivatives && derivatives.count > 0)
                                                        {
                                                            var derivativeList = []
                                                            for(var l = 0; l < derivatives.count; l++)
                                                            {
                                                                var  derivativeObj = {}
                                                                var  derivativeItems = derivatives.get(l).parameters
                                                                for(var m = 0; m < derivativeItems.count; m++)
                                                                {
                                                                    // 只检查必填字段（标题包含*）的值是否为空
                                                                    if(derivativeItems.get(m).value === "" && (derivativeItems.get(m).title || "").indexOf("*") !== -1)
                                                                    {
                                                                        derivativeItems.get(m).forceError = true
                                                                        for(var i = 0; i < paramTypeModel.count; i++)
                                                                        {
                                                                            paramTypeModel.setProperty(i,"selected",false)
                                                                        }
                                                                        paramTypeModel.setProperty(1,"selected",true)
                                                                        currentParamType = paramTypeModel.get(1).itemType
                                                                        showMsg(1,qsTr("parameter value cannot be empty,please check."))
                                                                        return
                                                                    }  
                                                                    derivativeObj[derivativeItems.get(m).itemType] = derivativeItems.get(m).value                                                          
                                                                }
                                                                derivativeList.push(derivativeObj)
                                                            }
                                                            hamiltonianObj.derivative = derivativeList
                                                        }
                                                        hamiltonian.push(hamiltonianObj)
                                                    }
                                                    equationObj.hamiltonian = hamiltonian
                                                }
                                            }                                          
                                            // 离散格式
                                            var formatCount = 0
                                            for(var i = 0; i < discreteFormatModel.count; i++)
                                            {
                                                if(discreteFormatModel.get(i).selected)
                                                {
                                                    if(formatCount === 0)
                                                    {
                                                        equationObj.equation["discreteFormat"] = discreteFormatModel.get(i).type
                                                    }
                                                    equationObj.discreteFormat.push(JSON.parse(discreteFormatModel.get(i).jsonStr))
                                                    formatCount++
                                                }
                                            }
                                            // 边界条件
                                            var boundaryConditionCount = 0
                                            for(var i = 0; i < boundaryConditionModel.count; i++)
                                            {
                                                if(boundaryConditionModel.get(i).selected)
                                                {
                                                    if(boundaryConditionCount === 0)
                                                    {
                                                        equationObj.equation["boundaryCondition"] = boundaryConditionModel.get(i).type
                                                    }
                                                    equationObj.boundaryCondition.push(JSON.parse(boundaryConditionModel.get(i).jsonStr))
                                                    boundaryConditionCount++
                                                }
                                            }
                                            // 初始条件
                                            var initialConditionObj ={}
                                            for(var i = 0; i < initialConditions.count; i++)
                                            {                              
                                                if(initialConditions.get(i).itemType === "initial condition")
                                                {
                                                    var subItems = initialConditions.get(i).subItems.get(0).subItems 
                                                    for(var j = 0; j < subItems.count; j++)
                                                    {
                                                        if(subItems.get(j).itemType === "latex_display")
                                                        {
                                                            continue
                                                        } 
                                                        if(subItems.get(j).itemType === "type")
                                                        {
                                                            equationObj.equation["initialCondition"] = "initialCondition_" + subItems.get(j).value                                                           
                                                        }
                                                        // 只检查必填字段（标题包含*）的值是否为空
                                                        if(subItems.get(j).value === "" && (subItems.get(j).title || "").indexOf("*") !== -1)
                                                        {
                                                            subItems.get(j).forceError = true
                                                            for(var i = 0; i < paramTypeModel.count; i++)
                                                            {
                                                                paramTypeModel.setProperty(i,"selected",false)
                                                            }
                                                            paramTypeModel.setProperty(3,"selected",true)
                                                            currentParamType = paramTypeModel.get(3).itemType
                                                            showMsg(1,qsTr("parameter value cannot be empty,please check."))                                                            
                                                            return
                                                        }    
                                                        if(subItems.get(j).itemType === "type")
                                                        {
                                                            initialConditionObj[subItems.get(j).itemType] = "initialCondition_" + subItems.get(j).value
                                                            continue
                                                        }                                                
                                                        initialConditionObj[subItems.get(j).itemType] = subItems.get(j).value
                                                    }                                                
                                                }
                                                else if(initialConditions.get(i).itemType === "custom function")
                                                {                                                    
                                                    var functions = initialConditions.get(i).subItems
                                                    var par_func = []
                                                    for(var j = 0; j < functions.count; j++)
                                                    {
                                                        var parameterObj ={}
                                                        var funcInfos = functions.get(j).subItems
                                                        for(var k = 0; k < funcInfos.count; k++)
                                                        {
                                                            // 只检查必填字段（标题包含*）的值是否为空
                                                            if(funcInfos.get(k).value === "" && (funcInfos.get(k).title || "").indexOf("*") !== -1)
                                                            {
                                                                funcInfos.get(k).forceError = true
                                                                for(var i = 0; i < paramTypeModel.count; i++)
                                                                {
                                                                    paramTypeModel.setProperty(i,"selected",false)
                                                                }
                                                                paramTypeModel.setProperty(3,"selected",true)
                                                                currentParamType = paramTypeModel.get(3).itemType
                                                                showMsg(1,qsTr("parameter value cannot be empty,please check."))
                                                                return
                                                            }  
                                                            parameterObj[funcInfos.get(k).itemType] = funcInfos.get(k).value                                                          
                                                        }
                                                        var par_par = []
                                                        var parItems = functions.get(j).functionParameters
                                                        for(var l = 0; l < parItems.count; l++)
                                                        {
                                                            var parDetailItems = parItems.get(l).parameters
                                                            var parDetailObj ={}
                                                            for(var m = 0; m < parDetailItems.count; m++)                                                      
                                                            {                                                              
                                                                // 只检查必填字段（标题包含*）的值是否为空
                                                                if(parDetailItems.get(m).value === "" && (parDetailItems.get(m).title || "").indexOf("*") !== -1)
                                                                {
                                                                    parDetailItems.get(m).forceError = true
                                                                    for(var i = 0; i < paramTypeModel.count; i++)
                                                                    {
                                                                        paramTypeModel.setProperty(i,"selected",false)
                                                                    }
                                                                    paramTypeModel.setProperty(3,"selected",true)
                                                                    currentParamType = paramTypeModel.get(3).itemType
                                                                    showMsg(1,qsTr("parameter value cannot be empty,please check."))
                                                                    return
                                                                }  
                                                                parDetailObj[parDetailItems.get(m).itemType] = parDetailItems.get(m).value                                                                                                                      
                                                            }
                                                            par_par.push(parDetailObj)
                                                        }                                                      
                                                        parameterObj.par = par_par
                                                        par_func.push(parameterObj)
                                                    }
                                                    initialConditionObj.par_fix = []
                                                    initialConditionObj.par_func = par_func                                                                                                                                                       
                                                }                                              
                                            }
                                            equationObj.initialCondition.push(initialConditionObj)
                                            var filePath = openFiles[currentTabIndex].path
                                            var fileContent = JSON.stringify(equationObj,null,2)
                                            backend.writeFile(filePath, fileContent)
                                            
                                            // 更新编辑器中的内容
                                            editor.suppressCompletion = true
                                            editor.suppressDirtyFlag = true
                                            editor.text = fileContent
                                            editor.suppressCompletion = false
                                            editor.suppressDirtyFlag = false
                                            
                                            // 更新当前文件的content并标记为已保存
                                            var f = openFiles[currentTabIndex]
                                            f.content = fileContent
                                            f.isDirty = false
                                            openFiles[currentTabIndex] = f
                                            openFiles = openFiles.slice(0)
                                            
                                            // 保存JSON文件成功，标记为已Apply
                                            hasSuccessfullyApplied = true
                                            console.log("JSON saved successfully - project folder will be preserved")                                        
                                        }
                                    }
                                }
                            }
                            Rectangle
                            {
                                id:visualizedConfigRect
                                Layout.fillWidth: true
                                Layout.fillHeight: true
                                visible:!isEditJson && openFiles.length > 0 && currentTabIndex >= 0 && currentTabIndex < openFiles.length && openFiles[currentTabIndex] && openFiles[currentTabIndex].path.endsWith(".json") 
                                color: "#161A22" 
                                VisualizedConfigPanel
                                {
                                    id: visualizedConfigPanel
                                    anchors.fill: parent
                                }                           
                            }
                            RowLayout {
                                id: editorRow
                                Layout.fillWidth: true
                                Layout.fillHeight: true
                                visible: !visualizedConfigRect.visible
                                spacing: 0
                                // 空状态显示
                                Item {
                                    id: emptyStateItem
                                    Layout.fillWidth: true
                                    Layout.fillHeight: true
                                    visible: openFiles.length === 0                                  
                                    Rectangle {
                                        anchors.fill: parent
                                        color: "#161A22"  
                                        Image {
                                            source: "../../image/dataEmpty.png"
                                            width: 134
                                            height: 134
                                            anchors.centerIn: parent
                                            opacity: 0.98
                                        } 
                                    }
                                }
                                ScrollView {
                                    id: lineNumberScrollView
                                    Layout.fillHeight: true
                                    Layout.preferredWidth: 64
                                    ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
                                    ScrollBar.vertical.policy: ScrollBar.AlwaysOff
                                    visible: openFiles.length > 0
                                    // 滚动同步：根据右侧滚动条位置计算 contentY，避免长文错位
                                    function syncY() {
                                        var pos = editorScrollView.ScrollBar.vertical.position
                                        var maxY = Math.max(0, lineNumbers.contentHeight - lineNumberScrollView.height)
                                        lineNumberScrollView.contentItem.contentY = pos * maxY
                                    }
                                    Component.onCompleted: syncY()
                                    Connections {
                                        target: editorScrollView.ScrollBar.vertical
                                        ignoreUnknownSignals: true
                                        function onPositionChanged() { lineNumberScrollView.syncY() }
                                        function onSizeChanged() { lineNumberScrollView.syncY() }
                                    }
                                    // 当编辑器内容高度变化时也同步一次，防止跨越分页后偏移
                                    Connections {
                                        target: editor
                                        ignoreUnknownSignals: true
                                        function onContentHeightChanged() { lineNumberScrollView.syncY() }
                                    }
                                    
                                    // 同步滚动位置
                                    ScrollBar.vertical.position: editorScrollView.ScrollBar.vertical.position
                                    ScrollBar.vertical.size: editorScrollView.ScrollBar.vertical.size
                                    
                                    TextArea {
                                        id: lineNumbers
                                        readOnly: true
                                        // 与编辑器内容高度保持一致，保证滚动映射一致
                                        height: editor.contentHeight
                                        
                                        color: "#8F8F8F"
                                        font.family: editor.font.family
                                        font.pointSize: editor.font.pointSize
                                        horizontalAlignment: TextArea.AlignRight
                                        verticalAlignment: TextArea.AlignTop
                                        selectByMouse: false
                                        wrapMode: TextArea.NoWrap
                                        // 保持与右侧编辑器一致的内边距与行高
                                        padding: editor.padding
                                        topPadding: editor.topPadding
                                        bottomPadding: editor.bottomPadding
                                        leftPadding: 8
                                        rightPadding: 8
                                        
                                        background: Rectangle {
                                            color: "#161A22"                                          
                                        }
                                        
                                        MouseArea {
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            acceptedButtons: Qt.LeftButton
                                            onClicked: (ev) => {
                                                // 使用编辑器当前行高，保证与右侧文本高度一致
                                                var lineHeight = editor.cursorRectangle.height > 0 ? editor.cursorRectangle.height : (lineNumbers.font.pixelSize > 0 ? lineNumbers.font.pixelSize + 2 : 16)
                                                var ln = Math.floor(ev.y / lineHeight) + 1
                                                if (ln < 1) ln = 1
                                                if (ln > editor.lineCount) ln = editor.lineCount
                                                var idx = breakpointLines.indexOf(ln)
                                                if (idx >= 0) breakpointLines.splice(idx, 1)
                                                else breakpointLines.push(ln)
                                                var curPath = (currentTabIndex >= 0 && openFiles[currentTabIndex]) ? openFiles[currentTabIndex].path : ""
                                                if (curPath && curPath.length > 0) {
                                                    fileBreakpoints[curPath] = breakpointLines.slice(0)
                                                }
                                                editor.updateLineNumbers()
                                            }
                                            onWheel: wheel => { wheel.accepted = false }
                                        }
                                    }
                                }
                                Rectangle {
                                    width: 1
                                    Layout.fillHeight: true
                                    visible: openFiles.length > 0
                                    color: Qt.rgba(255/255,255/255,255/255,0.1)
                                }                             
                                ScrollView {
                                    id: editorScrollView
                                    Layout.fillWidth: true
                                    Layout.fillHeight: true
                                    visible: openFiles.length > 0                                                                                                 
                                    // 悬浮调试控制面板
                                    Rectangle {
                                        id: debugControlPanel
                                        visible: isDebugging
                                        opacity: isDebugging ? 1.0 : 0.0
                                        scale: isDebugging ? 1.0 : 0.8
                                        width: 200
                                        height: 40
                                        z: 100                                      
                                        anchors.top: parent.top                                       
                                        anchors.right:parent.right
                                        
                                        
                                        color: "#3D424B"
                                        border.color: Qt.rgba(0,0,0,0.16)
                                        border.width: 1
                                        radius: 6
                                        
                                        // 添加平滑的显示/隐藏动画
                                        Behavior on opacity {
                                            NumberAnimation {
                                                duration: 200
                                                easing.type: Easing.OutCubic
                                            }
                                        }
                                        
                                        Behavior on scale {
                                            NumberAnimation {
                                                duration: 200
                                                easing.type: Easing.OutBack
                                            }
                                        }
                                        
                                        // 添加阴影效果
                                        Rectangle {
                                            anchors.fill: parent
                                            anchors.margins: -2
                                            color: "transparent"
                                            border.color: Qt.rgba(0,0,0,0.16)
                                            border.width: 2
                                            radius: parent.radius + 2
                                            z: -1
                                        }
                                        
                                        RowLayout {
                                            anchors.fill: parent
                                            anchors.margins: 8
                                            spacing: 6
                                            
                                            // 状态指示器
                                            Rectangle {
                                                Layout.preferredWidth: 8
                                                Layout.preferredHeight: 8
                                                Layout.alignment: Qt.AlignVCenter
                                                color: currentDebugLine > 0 ? "#00FF41" : "#FFD60A"
                                                radius: 4
                                                
                                                // 呼吸灯效果
                                                SequentialAnimation on opacity {
                                                    running: isDebugging && currentDebugLine > 0
                                                    loops: Animation.Infinite
                                                    NumberAnimation { to: 0.3; duration: 1000 }
                                                    NumberAnimation { to: 1.0; duration: 1000 }
                                                }
                                            }
                                            
                                            // 继续按钮
                                            Rectangle {
                                                Layout.preferredWidth: 24
                                                Layout.fillHeight: true
                                                color: continueMouseArea.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"                                               
                                                radius: 4
                                                scale: continueMouseArea.pressed ? 0.95 : 1.0
                                                
                                                Behavior on color { ColorAnimation { duration: 150 } }
                                                Behavior on scale { NumberAnimation { duration: 100 } }
                                                
                                                Image {
                                                    source: "../../image/icon-debugF5.png"
                                                    width: 16
                                                    height: 16
                                                    anchors.centerIn: parent
                                                }
                                                
                                                MouseArea {
                                                    id: continueMouseArea
                                                    anchors.fill: parent
                                                    hoverEnabled: true
                                                    cursorShape: Qt.PointingHandCursor
                                                    onClicked: {
                                                        if (backend) backend.debugContinue()
                                                    }
                                                    
                                                    ToolTip {
                                                        visible: parent.containsMouse                                                      
                                                        delay: 100
                                                        timeout: 2000
                                                        background: Rectangle {
                                                            color: "#000"
                                                            border.color: Qt.rgba(255/255, 255/255, 255/255, 0.16)
                                                            border.width: 1
                                                            radius: 6
                                                        }
                                                        contentItem: Text {
                                                            text: qsTr("Continue (F5)")
                                                            color: "#FFF"
                                                            font.family: "微软雅黑"
                                                            font.pixelSize: 14
                                                        }
                                                    }
                                                }
                                            }
                                            
                                            // 步入按钮
                                            Rectangle {
                                                Layout.preferredWidth: 24
                                                Layout.fillHeight: true
                                                color: stepInMouseArea.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"                                                                                          
                                                radius: 4
                                                scale: stepInMouseArea.pressed ? 0.95 : 1.0
                                                
                                                Behavior on color { ColorAnimation { duration: 150 } }
                                                Behavior on scale { NumberAnimation { duration: 100 } }
                                                
                                                Image {
                                                    source: "../../image/icon-debugF11.png"
                                                    width: 16
                                                    height: 16
                                                    anchors.centerIn: parent
                                                }
                                                
                                                MouseArea {
                                                    id: stepInMouseArea
                                                    anchors.fill: parent
                                                    hoverEnabled: true
                                                    cursorShape: Qt.PointingHandCursor
                                                    onClicked: {
                                                        if (backend) backend.debugStepIn()
                                                    }
                                                    
                                                    ToolTip {
                                                        visible: parent.containsMouse
                                                        background: Rectangle {
                                                            color: "#000"
                                                            border.color: Qt.rgba(255/255, 255/255, 255/255, 0.16)
                                                            border.width: 1
                                                            radius: 6
                                                        }
                                                        contentItem: Text {
                                                            text: qsTr("Step Into (F11)")
                                                            color: "#FFF"
                                                            font.family: "微软雅黑"
                                                            font.pixelSize: 14
                                                        }
                                                        delay: 100
                                                        timeout: 2000
                                                    }
                                                }
                                            }
                                            
                                            // 跳过按钮
                                            Rectangle {
                                                Layout.preferredWidth: 24
                                                Layout.fillHeight: true
                                                color: stepOverMouseArea.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"                                                                                          
                                                radius: 4
                                                scale: stepOverMouseArea.pressed ? 0.95 : 1.0
                                                
                                                Behavior on color { ColorAnimation { duration: 150 } }
                                                Behavior on scale { NumberAnimation { duration: 100 } }
                                                
                                                Image {
                                                    source: "../../image/icon-debugF10.png"
                                                    width: 16
                                                    height: 16
                                                    anchors.centerIn: parent
                                                }
                                                
                                                MouseArea {
                                                    id: stepOverMouseArea
                                                    anchors.fill: parent
                                                    hoverEnabled: true
                                                    cursorShape: Qt.PointingHandCursor
                                                    onClicked: {
                                                        if (backend) backend.debugStepOver()
                                                    }
                                                    
                                                    ToolTip {
                                                        visible: parent.containsMouse
                                                        background: Rectangle {
                                                            color: "#000"
                                                            border.color: Qt.rgba(255/255, 255/255, 255/255, 0.16)
                                                            border.width: 1
                                                            radius: 6
                                                        }   
                                                        contentItem: Text {
                                                            text: qsTr("Step Over (F10)")
                                                            color: "#FFF"
                                                            font.family: "微软雅黑"
                                                            font.pixelSize: 14
                                                        }
                                                        delay: 100
                                                        timeout: 2000
                                                    }
                                                }
                                            }
                                            
                                            // 跳出按钮
                                            Rectangle {
                                                Layout.preferredWidth: 24
                                                Layout.fillHeight: true
                                                color: stepOutMouseArea.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"                                                                                          
                                                radius: 4
                                                scale: stepOutMouseArea.pressed ? 0.95 : 1.0
                                                
                                                Behavior on color { ColorAnimation { duration: 150 } }
                                                Behavior on scale { NumberAnimation { duration: 100 } }
                                                
                                                Image {
                                                    source: "../../image/icon-debugShiftF11.png"
                                                    width: 16
                                                    height: 16
                                                    anchors.centerIn: parent
                                                }
                                                
                                                MouseArea {
                                                    id: stepOutMouseArea
                                                    anchors.fill: parent
                                                    hoverEnabled: true
                                                    cursorShape: Qt.PointingHandCursor
                                                    onClicked: {
                                                        if (backend) backend.debugStepOut()
                                                    }
                                                    
                                                    ToolTip {
                                                        visible: parent.containsMouse
                                                        background: Rectangle {
                                                            color: "#000"
                                                            border.color: Qt.rgba(255/255, 255/255, 255/255, 0.16)
                                                            border.width: 1
                                                            radius: 6
                                                        }
                                                        contentItem: Text {
                                                            text: qsTr("Step Out (Shift+F11)")
                                                            color: "#FFF"
                                                            font.family: "微软雅黑"
                                                            font.pixelSize: 14
                                                        }
                                                        delay: 100
                                                        timeout: 2000
                                                    }
                                                }
                                            }
                                                                                       
                                            
                                            // 停止按钮
                                            Rectangle {
                                                Layout.preferredWidth: 24
                                                Layout.fillHeight: true
                                                color: stopMouseArea.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"                                                                                          
                                                radius: 4
                                                scale: stopMouseArea.pressed ? 0.95 : 1.0
                                                
                                                Behavior on color { ColorAnimation { duration: 150 } }
                                                Behavior on scale { NumberAnimation { duration: 100 } }
                                                
                                                Image {
                                                    source: "../../image/icon-debugStop.png"
                                                    width: 16
                                                    height: 16
                                                    anchors.centerIn: parent
                                                }                                            
                                                
                                                MouseArea {
                                                    id: stopMouseArea
                                                    anchors.fill: parent
                                                    hoverEnabled: true
                                                    cursorShape: Qt.PointingHandCursor
                                                    onClicked: {
                                                        if (backend) backend.debugStop()
                                                    }
                                                    
                                                    ToolTip {
                                                        visible: parent.containsMouse
                                                        background: Rectangle {
                                                            color: "#000"
                                                            border.color: Qt.rgba(255/255, 255/255, 255/255, 0.16)
                                                            border.width: 1
                                                            radius: 6
                                                        }
                                                        contentItem: Text {
                                                            text: qsTr("Stop Debugging (Shift+F5)")
                                                            color: "#FFF"
                                                            font.family: "微软雅黑"
                                                            font.pixelSize: 14
                                                        }
                                                        delay: 100
                                                        timeout: 2000
                                                    }
                                                }
                                            }
                                        }
                                    }                                   
                                    TextArea {
                                        id: editor
                                        objectName: "editor"                                       
                                        wrapMode: Text.NoWrap
                                        font.family: "Courier"
                                        font.pointSize: 14
                                        color: "#FFF"
                                        tabStopDistance: font.pixelSize * 4  // Tab = 4 spaces
                                        selectByKeyboard: true
                                        selectByMouse: true
                                        background: Rectangle {
                                            color: "#161A22"                                          
                                        }
                                        Rectangle {
                                            id: currentLineHighlight
                                            x: 0
                                            width: parent.width
                                            y: editor.cursorRectangle.y
                                            height: Math.max(1, editor.cursorRectangle.height)
                                            color: Qt.rgba(1, 1, 1, 0.08)
                                            visible: true
                                            z: 1
                                            enabled: false
                                        }
                                        
                                        function insertCompletion(completionText) {
                                            suppressCompletion = true
                                            var cursorPos = cursorPosition
                                            var textBefore = text.substring(0, cursorPos)
                                            var wordMatch = textBefore.match(/[a-zA-Z_][a-zA-Z0-9_]*$/)
                                            if (wordMatch) {
                                                var wordStart = cursorPos - wordMatch[0].length
                                                remove(wordStart, cursorPos)
                                                insert(wordStart, completionText)
                                                cursorPosition = wordStart + completionText.length
                                            } else {
                                                insert(cursorPos, completionText)
                                                cursorPosition = cursorPos + completionText.length
                                            }
                                            completionPopup.close()
                                            editor.forceActiveFocus()
                                            completionTimer.stop()
                                        }
                                        
                                        property bool suppressCompletion: false
                                        property bool suppressDirtyFlag: false
                                        
                                        onTextChanged: {
                                            updateLineNumbers()
                                            if (!suppressDirtyFlag) {
                                                markCurrentDirty()
                                            }
                                            if (!suppressCompletion) {
                                                completionTimer.restart()
                                                completionPopup.updatePosition()
                                            }
                                        }
                                        
                                        onCursorPositionChanged: {
                                            if (suppressCompletion) {
                                                suppressCompletion = false
                                                return
                                            }
                                            completionTimer.interval = 200
                                            completionTimer.restart()
                                            completionTimer.interval = 300
                                            completionPopup.updatePosition()
                                        }
                                        
                                        Keys.onPressed: (event) => {
                                            // 保存: Ctrl+S
                                            if ((event.modifiers & Qt.ControlModifier) && (event.key === Qt.Key_S)) {
                                                saveCurrentFile()
                                                event.accepted = true
                                                return
                                            }
                                            
                                            // 调试快捷键
                                            if (isDebugging && backend) {
                                                // 先检查带修饰键的组合，避免被单独按键拦截
                                                
                                                // Shift+F11: 步出
                                                if ((event.modifiers & Qt.ShiftModifier) && (event.key === Qt.Key_F11)) {
                                                    backend.debugStepOut()
                                                    event.accepted = true
                                                    return
                                                }
                                                // Shift+F5: 停止调试
                                                if ((event.modifiers & Qt.ShiftModifier) && (event.key === Qt.Key_F5)) {
                                                    backend.debugStop()
                                                    event.accepted = true
                                                    return
                                                }
                                                
                                                // 然后检查单独按键
                                                
                                                // F5: 继续
                                                if (event.key === Qt.Key_F5 && !(event.modifiers & Qt.ShiftModifier)) {
                                                    backend.debugContinue()
                                                    event.accepted = true
                                                    return
                                                }
                                                // F10: 步过
                                                if (event.key === Qt.Key_F10) {
                                                    backend.debugStepOver()
                                                    event.accepted = true
                                                    return
                                                }
                                                // F11: 步入
                                                if (event.key === Qt.Key_F11 && !(event.modifiers & Qt.ShiftModifier)) {
                                                    backend.debugStepIn()
                                                    event.accepted = true
                                                    return
                                                }
                                            }
                                            
                                            // Tab 键：插入 4 个空格
                                            if (event.key === Qt.Key_Tab && !completionPopup.visible) {
                                                var pos = cursorPosition
                                                insert(pos, "    ")
                                                event.accepted = true
                                                return
                                            }
                                            if (completionPopup.visible) {
                                                if (event.key === Qt.Key_Up) {
                                                    if (completionView.currentIndex > 0) completionView.currentIndex--
                                                    event.accepted = true
                                                } else if (event.key === Qt.Key_Down) {
                                                    if (completionView.currentIndex < completionView.model.length - 1) completionView.currentIndex++
                                                    event.accepted = true
                                                } else if (event.key === Qt.Key_Tab) {
                                                    if (completionView.currentIndex >= 0 && completionView.currentIndex < completionView.model.length) {
                                                        insertCompletion(completionView.model[completionView.currentIndex])
                                                    }
                                                    event.accepted = true
                                                } else if (event.key === Qt.Key_Enter || event.key === Qt.Key_Return) {
                                                    if (completionView.currentIndex >= 0 && completionView.currentIndex < completionView.model.length) {
                                                        insertCompletion(completionView.model[completionView.currentIndex])
                                                    }
                                                    event.accepted = true
                                                } else if (event.key === Qt.Key_Escape) {
                                                    completionPopup.close()
                                                    event.accepted = true
                                                } else if (event.key === Qt.Key_Space || event.key === Qt.Key_Semicolon || 
                                                        event.key === Qt.Key_Comma || event.key === Qt.Key_ParenLeft ||
                                                        event.key === Qt.Key_ParenRight || event.key === Qt.Key_BracketLeft ||
                                                        event.key === Qt.Key_BracketRight) {
                                                    completionPopup.close()
                                                    event.accepted = false
                                                } else {
                                                    event.accepted = false
                                                }
                                            } else if (event.key === Qt.Key_Space && event.modifiers & Qt.ControlModifier) {
                                                completionTimer.stop()
                                                completionTimer.triggered()
                                                event.accepted = true
                                            }
                                        }
                                        
                                        onLineCountChanged: updateLineNumbers()
                                        
                                        function updateLineNumbers() {
                                            var lineCount = editor.lineCount || 1
                                            var lines = []
                                            var maxDigits = lineCount.toString().length
                                            for (var i = 1; i <= lineCount; i++) {
                                                var lineNum = i.toString()
                                                while (lineNum.length < maxDigits) lineNum = " " + lineNum
                                                var markerStr = " "
                                                if (i === currentDebugLine) {
                                                    markerStr = "▶"
                                                } else if (breakpointLines.indexOf(i) >= 0) {
                                                    markerStr = '<font color="#FF3B30">●</font>'
                                                }
                                                lines.push(markerStr + " " + lineNum)
                                            }
                                            lineNumbers.textFormat = TextEdit.RichText
                                            lineNumbers.text = lines.join("<br/>")
                                        }
                                        
                                        Component.onCompleted: {
                                            setCurrentDirFromBackend()
                                            // 初始打开空白文件
                                            openFiles = []
                                            currentTabIndex = -1
                                            editor.suppressDirtyFlag = true
                                            editor.text = ''
                                            editor.suppressDirtyFlag = false
                                            currentDir = normalizePath(currentDir)
                                            workspaceDir = normalizePath(workspaceDir)
                                            updateLineNumbers()
                                            if (typeof OperateApi !== 'undefined' && OperateApi.registerCodeEditor)
                                            {
                                                OperateApi.registerCodeEditor(editor)
                                            }                                               
                                            ensureWorkspaceAndOpen()
                                            
                                            // 加载并缓存所有分组数据，然后加载当前的setup文件
                                            Qt.callLater(function() {
                                                loadAllGroupData()
                                                // 从后端获取当前加载的参数文件名
                                                var currentSetupFile = "setup-0.json"
                                                if (typeof OperateApi !== 'undefined' && OperateApi.getCurrentSetupFileName) {
                                                    currentSetupFile = OperateApi.getCurrentSetupFileName()
                                                }
                                                setCurrentSetupFile(currentSetupFile)                                              
                                            })
                                        }
                                    }
                                }
                            }
                        }


                    }
                    handle: Rectangle {
                        implicitHeight:6
                        color: Qt.rgba(255,255,255,0.05)
                        Rectangle {
                            id: codeEditorHandle
                            width: parent.width
                            height: 0
                            color: "transparent"
                            anchors.centerIn: parent
                            Behavior on height { 
                                NumberAnimation { duration: 150 }
                            }
                        }               
                        HoverHandler {
                            acceptedDevices: PointerDevice.Mouse
                            cursorShape:Qt.SizeVerCursor
                            onHoveredChanged: {
                                if (hovered) {
                                    codeEditorHandle.color = Qt.rgba(255/255,255/255,255/255,0.2)
                                    codeEditorHandle.height = 8;
                                } else {
                                    codeEditorHandle.color = "transparent"
                                    codeEditorHandle.height = 0;
                                }
                            }
                        }
                    }                  
                    Rectangle {
                        id: bottomPanel
                        SplitView.fillWidth: true
                        SplitView.preferredHeight: editorRect.height * 0.35
                        SplitView.minimumHeight: 100
                        SplitView.maximumHeight: editorRect.height * 0.7
                        color: Qt.rgba(255,255,255,0.05)
                        
                        property int currentTabIndex: 0  // 0: 输出, 1: 变量
                        
                        ColumnLayout {
                            anchors.fill: parent                           
                            Rectangle {
                                Layout.fillWidth: true
                                Layout.preferredHeight: 40
                                color: "transparent"                             
                                RowLayout {
                                    anchors.fill: parent
                                    anchors.leftMargin: 10
                                    spacing: 0
                                    
                                    Rectangle {
                                        Layout.preferredWidth: outPutText.implicitWidth + 20
                                        Layout.fillHeight: true
                                        color: "transparent"
                                        Text {
                                            id:outPutText
                                            text: qsTr("OutPut")
                                            color: "#FFF"
                                            font.family: "微软雅黑"
                                            font.pixelSize:14
                                            anchors.centerIn: parent
                                        }
                                        Rectangle
                                        {
                                            width:parent.width
                                            height:2
                                            anchors.bottom:parent.bottom
                                            color:"#0057FF"
                                            visible:bottomPanel.currentTabIndex === 0
                                        }
                                        MouseArea {
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            cursorShape: Qt.PointingHandCursor
                                            onClicked: {
                                                bottomPanel.currentTabIndex = 0
                                            }
                                        }
                                    }
                                    
                                    Rectangle {
                                        Layout.preferredWidth: debugText.implicitWidth + 20
                                        Layout.fillHeight: true
                                        color: "transparent"
                                        
                                        Text {
                                            id:debugText
                                            text: qsTr("Debug")
                                            color: "#FFF"
                                            font.family: "微软雅黑"
                                            font.pixelSize: 14
                                            anchors.centerIn: parent
                                        }
                                        Rectangle
                                        {
                                            width:parent.width
                                            height:2
                                            anchors.bottom:parent.bottom
                                            color:"#0057FF"
                                            visible:bottomPanel.currentTabIndex === 1
                                        }
                                        MouseArea {
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            cursorShape: Qt.PointingHandCursor
                                            onClicked: {
                                                bottomPanel.currentTabIndex = 1
                                            }
                                        }
                                    }
                                    
                                    Item {
                                        Layout.fillWidth: true
                                    }
                                }
                            }
                            Item
                            {
                                Layout.preferredHeight:5
                                Layout.fillWidth:true
                            }
                            Rectangle {
                                id: consoleAreaRect
                                color:Qt.rgba(255/255,255/255,255/255,0.05)
                                Layout.preferredWidth:parent.width  -48
                                radius:12
                                Layout.fillHeight: true
                                Layout.alignment: Qt.AlignHCenter
                                
                                Flickable {
                                    id: consoleScrollView
                                    visible: bottomPanel.currentTabIndex === 0
                                    anchors.fill: parent
                                    boundsBehavior: Flickable.StopAtBounds
                                    contentHeight: consoleArea.implicitHeight
                                    contentWidth: consoleAreaRect.width
                                    clip: true                                  
                                    function scrollToBottom() {
                                        Qt.callLater(function() {
                                            if (consoleArea.contentHeight > height) {
                                                // 设置光标到文本末尾，这会触发自动滚动
                                                consoleArea.cursorPosition = consoleArea.length
                                                
                                                // 通过ScrollView内部的flickable进行滚动
                                                if (contentItem && contentItem.contentY !== undefined) {
                                                    var maxContentY = Math.max(0, consoleArea.contentHeight - height)
                                                    contentItem.contentY = maxContentY
                                                }
                                                
                                                // 备选方案：直接设置滚动条位置
                                                if (verticalScrollBar.size < 1.0) {
                                                    verticalScrollBar.position = 1.0 - verticalScrollBar.size
                                                }
                                            }
                                        })
                                    }
                                    
                                    ScrollBar.vertical: ScrollBar {
                                        id: verticalScrollBar
                                        hoverEnabled: true
                                        interactive: true
                                        policy: ScrollBar.AsNeeded
                                        active: true
                                        width: 12
                                        
                                        background: Rectangle {
                                            implicitWidth: 12
                                            color: "transparent"
                                        }
                                        
                                        contentItem: Rectangle {
                                            visible: parent.size < 1.0 && parent.policy !== ScrollBar.AlwaysOff
                                            implicitWidth: 8
                                            radius: 4
                                            color: verticalScrollBar.pressed ? "#66ffffff" : (verticalScrollBar.hovered ? "#44ffffff" : "#22ffffff")
                                        }
                                    }
                                                                                                         
                                    TextArea {
                                        id: consoleArea
                                        width:consoleAreaRect.width
                                        implicitHeight:contentHeight +12
                                        readOnly: true
                                        wrapMode: Text.Wrap
                                        font.family: "Courier"
                                        font.pointSize: 11
                                        color: "#f8f8f2"
                                        selectByMouse: true                                                                    
                                        onTextChanged: {
                                            if (!progressiveOutputTimer.running) {
                                                consoleScrollView.scrollToBottom()
                                            }
                                        }
                                    }
                                }                           
                                ColumnLayout {
                                    anchors.fill: parent
                                    anchors.margins: 10
                                    visible: bottomPanel.currentTabIndex === 1
                                    spacing: 6
                                    
                                    Text { 
                                        text: qsTr("Debug Variables")
                                        color: "#a6e22e"
                                        font.bold: true
                                        font.pointSize: 12
                                        Layout.alignment: Qt.AlignLeft
                                    }
                                    
                                    ListView {
                                        id: varsView
                                        Layout.fillWidth: true
                                        Layout.fillHeight: true
                                        clip: true
                                        model: [] // 数组: { name, type, value }
                                        delegate: Column {
                                            width: varsView.width
                                            spacing: 2
                                            Rectangle { width: varsView.width; height: 1; color: "#444" }
                                            Row {
                                                spacing: 6
                                                Text { text: modelData.name; color: "#f8f8f2"; font.family: "Courier"; font.pointSize: 11 }
                                                Text { text: '(' + modelData.type + ')'; color: "#75715e"; font.pointSize: 10 }
                                            }
                                            Text {
                                                width: varsView.width - 12
                                                text: modelData.value
                                                color: "#a6e22e"
                                                font.family: "Courier"
                                                wrapMode: Text.Wrap
                                            }
                                        }
                                        ScrollBar.vertical: ScrollBar { 
                                            contentItem: Rectangle { color: "#75715e"; radius: 2 }
                                        }
                                    }
                                    
                                    // 当不在调试状态时显示提示信息
                                    Text {
                                        visible: !isDebugging && varsView.model.length === 0
                                        text: qsTr("Start debugging to view variables")
                                        color: "#75715e"
                                        font.family: "微软雅黑"
                                        font.pixelSize: 12
                                        Layout.alignment: Qt.AlignHCenter
                                        Layout.topMargin: 20
                                    }
                                }
                            }
                            Item
                            {
                                Layout.preferredHeight:30
                                Layout.fillWidth:true
                                Rectangle
                                {
                                    id:pythonVersionRect
                                    property bool showBreathingEffect: false
                                    width:pythonVersion.implicitWidth + 40
                                    height:pythonVersion.implicitHeight + 10
                                    color: pythonVersionMouse.containsMouse ? Qt.rgba(255/255, 255/255, 255/255, 0.1) : "transparent"
                                    radius:6
                                    anchors.right:parent.right
                                    anchors.rightMargin:24
                                    anchors.verticalCenter:parent.verticalCenter
                                    
                                    // 呼吸效果覆盖层
                                    Rectangle {
                                        id: breathingOverlay
                                        anchors.fill: parent
                                        radius: parent.radius
                                        color: Qt.rgba(255/255, 165/255, 0/255, 0.5)
                                        visible: pythonVersionRect.showBreathingEffect
                                        
                                        SequentialAnimation {
                                            running: breathingOverlay.visible
                                            loops: Animation.Infinite
                                            
                                            NumberAnimation {
                                                target: breathingOverlay
                                                property: "opacity"
                                                from: 0.3
                                                to: 0.8
                                                duration: 500
                                                easing.type: Easing.InOutQuad
                                            }
                                            NumberAnimation {
                                                target: breathingOverlay
                                                property: "opacity"
                                                from: 0.8
                                                to: 0.3
                                                duration: 500
                                                easing.type: Easing.InOutQuad
                                            }
                                        }
                                    }
                                    
                                    Behavior on color
                                    {
                                        ColorAnimation
                                        {
                                            duration: 200
                                        }
                                    }
                                    Text
                                    {
                                        id:pythonVersion
                                        text:qsTr("no interpreter")
                                        anchors.left:parent.left
                                        anchors.leftMargin:10
                                        anchors.verticalCenter:parent.verticalCenter
                                        color:"#FFF"
                                        font.family:"微软雅黑"
                                        font.pixelSize:14
                                        font.weight:Font.Normal                                                                               
                                    }
                                    Image
                                    {
                                        id:pythonVersionImage
                                        source: "../../image/down.png"
                                        width:16
                                        height:16
                                        anchors.right:parent.right
                                        anchors.rightMargin:5
                                        anchors.verticalCenter:parent.verticalCenter
                                        rotation:-90
                                        Behavior on rotation
                                        {
                                            NumberAnimation
                                            {
                                                duration: 100
                                            }
                                        }
                                    }
                                    MouseArea
                                    {
                                        id:pythonVersionMouse
                                        anchors.fill:parent
                                        hoverEnabled:true
                                        cursorShape:Qt.PointingHandCursor
                                        onClicked:
                                        {
                                            pythonVersionImage.rotation = -180
                                            if(pythonVersionModel.count === 0 && !pythonVersionPopup.isLoading) 
                                            {
                                                backend.getPythonInterpreter()
                                                pythonVersionPopup.isLoading = true
                                            }
                                            pythonVersionPopup.open()
                                        }
                                    }
                                    Popup
                                    {
                                        id:pythonVersionPopup
                                        property int currentIndex:0
                                        property bool isLoading:false
                                        property string pythonInfo:qsTr("no interpreter")
                                        x:pythonVersion.x+pythonVersion.width -pythonVersionPopup.width+16
                                        y:pythonVersion.y -pythonVersionPopup.height-10
                                        width:542
                                        height:350
                                        parent:pythonVersion
                                        visible:false
                                        closePolicy:Popup.CloseOnPressOutsideParent
                                        transformOrigin: Popup.BottomRight                                      
                                        enter: Transition {
                                            NumberAnimation {
                                                property: "scale"
                                                from: 0.0
                                                to: 1.0
                                                duration: 300
                                                easing.type: Easing.OutQuart
                                            }
                                            NumberAnimation {
                                                property: "opacity"
                                                from: 0.0
                                                to: 1.0
                                                duration: 300
                                                easing.type: Easing.OutQuart
                                            }
                                        }
                                        
                                        exit: Transition {
                                            NumberAnimation {
                                                property: "scale"
                                                from: 1.0
                                                to: 0.0
                                                duration: 300
                                                easing.type:Easing.OutQuart
                                            }
                                            NumberAnimation {
                                                property: "opacity"
                                                from: 1.0
                                                to: 0.0
                                                duration: 300
                                                easing.type: Easing.OutQuart
                                            }
                                        }                                       
                                        onClosed:
                                        {
                                            pythonVersionImage.rotation = -90
                                            pythonPathTextField.focus = false 
                                            if(pythonVersionPopup.currentIndex === 0)
                                            {
                                                pythonVersion.text = pythonVersionPopup.pythonInfo 
                                                backend.setPythonInterpreter(pythonPathTextField.text)
                                            }                                                                                                               
                                        }
                                        background:Rectangle
                                        {
                                            color:"#000"
                                            radius:6
                                        }                                        
                                        contentItem:Item
                                        {
                                            Text
                                            {
                                                id:chooseInterpreterText
                                                text:qsTr("Choose interpreter") //选择解释器
                                                color:"#FFF"
                                                font.family:"微软雅黑"
                                                font.pixelSize:14
                                                anchors.top:parent.top
                                                anchors.topMargin:10
                                                anchors.horizontalCenter:parent.horizontalCenter
                                            }
                                            Rectangle
                                            {
                                                width:28
                                                height:28
                                                color:refreshInterpreterMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"  
                                                radius:4
                                                anchors.top:parent.top
                                                anchors.topMargin:5
                                                anchors.right:parent.right
                                                anchors.rightMargin:10
                                                Image
                                                {
                                                    id:chooseInterpreterImage
                                                    source: "../../image/icon-refresh.png"
                                                    width:14
                                                    height:14
                                                    anchors.centerIn:parent                                                  
                                                }
                                                MouseArea
                                                {
                                                    id:refreshInterpreterMouse
                                                    anchors.fill:parent
                                                    hoverEnabled:true
                                                    cursorShape:Qt.PointingHandCursor
                                                    onClicked:
                                                    {
                                                        backend.getPythonInterpreter()
                                                        pythonVersionPopup.isLoading = true
                                                        pythonVersionModel.clear()
                                                    }
                                                }
                                            }
                                            Item
                                            {
                                                id:pythonPathTextFieldRect
                                                width:parent.width
                                                height:40
                                                anchors.top:chooseInterpreterText.bottom
                                                anchors.topMargin:10
                                                anchors.left:parent.left
                                                anchors.leftMargin:16
                                                anchors.right:parent.right
                                                anchors.rightMargin:10
                                                RowLayout
                                                {
                                                    anchors.fill:parent
                                                    spacing:10
                                                    Image
                                                    {
                                                        Layout.preferredWidth:14
                                                        Layout.preferredHeight:14
                                                        Layout.alignment:Qt.AlignVCenter
                                                        source:pythonVersionPopup.currentIndex === 0 ? "../../image/selectedStu.png" : "../../image/unSelected.png"
                                                        MouseArea
                                                        {
                                                            anchors.fill:parent
                                                            hoverEnabled:true
                                                            cursorShape:Qt.PointingHandCursor
                                                            onClicked:{
                                                                pythonVersionPopup.currentIndex = 0
                                                                if(pythonPathTextField.text.search("python.exe") === -1)
                                                                {
                                                                    pythonVersion.text = qsTr("no interpreter")
                                                                }
                                                                else
                                                                {
                                                                    pythonVersion.text = pythonVersionPopup.pythonInfo 
                                                                    backend.setPythonInterpreter(pythonPathTextField.text)
                                                                } 
                                                                pythonVersionPopup.close()                                                             
                                                            }
                                                        }
                                                    }
                                                    Rectangle
                                                    {
                                                        Layout.fillWidth:true
                                                        Layout.alignment:Qt.AlignVCenter
                                                        Layout.preferredHeight:32
                                                        radius: 6
                                                        color: Qt.rgba(255/255,255/255,255/255,0.07)
                                                        Rectangle
                                                        {
                                                            width:24
                                                            height:24
                                                            color: fileSelectMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                            radius: 6
                                                            anchors.left:parent.left
                                                            anchors.leftMargin:10
                                                            anchors.verticalCenter:parent.verticalCenter
                                                            Image
                                                            {
                                                                source: "../../image/icon-file.png"
                                                                width:14
                                                                height:14
                                                                anchors.centerIn:parent
                                                            }
                                                            MouseArea
                                                            {
                                                                id:fileSelectMouse
                                                                anchors.fill:parent
                                                                hoverEnabled:true
                                                                cursorShape:Qt.PointingHandCursor
                                                                onClicked:
                                                                {
                                                                    if (backend) 
                                                                    {
                                                                        var selectedPath = backend.selectPythonInterpreter()
                                                                        if (selectedPath && selectedPath.length > 0) 
                                                                        {
                                                                            pythonPathTextField.text = selectedPath
                                                                            pythonVersionPopup.currentIndex = 0
                                                                            var version = backend.get_python_version(selectedPath)
                                                                            if (version && version !== "未知版本" && version !== "路径无效") 
                                                                            {
                                                                                pythonVersionPopup.pythonInfo = "Python " + version
                                                                                backend.setPythonInterpreter(selectedPath)
                                                                            }
                                                                        }
                                                                    }
                                                                }                                                             
                                                            }
                                                        }                                                      
                                                        TextField
                                                        {
                                                            id:pythonPathTextField
                                                            anchors.fill:parent
                                                            anchors.leftMargin:10 + 24+ 5
                                                            anchors.rightMargin:10
                                                            placeholderText: qsTr("Please input python path")
                                                            placeholderTextColor: Qt.rgba(255/255,255/255,255/255,0.25)
                                                            font.family:"微软雅黑"
                                                            font.pixelSize:14
                                                            color: "#FFF"
                                                            background: Rectangle
                                                            {
                                                                color: "transparent"
                                                            }                                                                                        
                                                        }
                                                        border.color:pythonPathTextField.activeFocus ?"#0057FF" :"transparent"                                      
                                                    } 
                                                }
                                            }
                                            Item
                                            {
                                                id:loadPythonVersionItem
                                                visible:pythonVersionPopup.isLoading
                                                anchors.top:pythonPathTextFieldRect.bottom
                                                anchors.topMargin:10
                                                anchors.left:parent.left
                                                anchors.leftMargin:16
                                                anchors.right:parent.right
                                                anchors.rightMargin:10
                                                anchors.bottom:parent.bottom
                                                anchors.bottomMargin:10
                                                AnimatedImage
                                                {
                                                    id:loadPythonVersionImage
                                                    source: "../../image/loading.gif"
                                                    width:30
                                                    height:30
                                                    anchors.horizontalCenter:parent.horizontalCenter
                                                    anchors.top:parent.top
                                                    anchors.topMargin:parent.height*0.3
                                                }
                                                Text
                                                {
                                                    text:qsTr("Loading...")
                                                    color:"#FFF"
                                                    font.family:"微软雅黑"
                                                    font.pixelSize:14
                                                    anchors.horizontalCenter:parent.horizontalCenter
                                                    anchors.top:loadPythonVersionImage.bottom
                                                    anchors.topMargin:10
                                                }
                                            }
                                            ListView
                                            {
                                                id:pythonVersionListView
                                                anchors.top:pythonPathTextFieldRect.bottom
                                                anchors.topMargin:10
                                                anchors.left:parent.left
                                                anchors.leftMargin:16
                                                anchors.right:parent.right
                                                anchors.rightMargin:10
                                                anchors.bottom:parent.bottom
                                                anchors.bottomMargin:10
                                                model:pythonVersionModel
                                                visible:!isLoading
                                                clip:true
                                                delegate:Item
                                                {
                                                    width:pythonVersionListView.width
                                                    height:36 
                                                    MouseArea
                                                    {
                                                        id:perPythonVersionItemMouse
                                                        anchors.fill:parent
                                                        hoverEnabled:true
                                                        cursorShape:Qt.PointingHandCursor
                                                        onClicked:
                                                        {
                                                            pythonVersionListView.currentIndex = index
                                                            pythonVersionPopup.currentIndex = index + 1
                                                            backend.setPythonInterpreter(filePath)
                                                            pythonVersion.text = qsTr("Python " + versionInfo)
                                                            pythonVersionPopup.close()
                                                        }
                                                        RowLayout
                                                        {
                                                            anchors.fill:parent
                                                            spacing:10
                                                            Image
                                                            {
                                                                Layout.preferredWidth:14
                                                                Layout.preferredHeight:14
                                                                Layout.alignment:Qt.AlignVCenter
                                                                source:pythonVersionPopup.currentIndex === index+1 ? "../../image/selectedStu.png" : "../../image/unSelected.png"
                                                            }
                                                            Rectangle
                                                            {
                                                                Layout.fillWidth:true
                                                                Layout.alignment:Qt.AlignVCenter
                                                                Layout.preferredHeight:36
                                                                radius:6
                                                                color:perPythonVersionItemMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                                Text
                                                                {
                                                                    id:perPythonVersionItemText
                                                                    text:"Python" + " " + versionInfo
                                                                    color:"#FFF"
                                                                    font.family:"微软雅黑"
                                                                    font.pixelSize:14
                                                                    anchors.left:parent.left
                                                                    anchors.leftMargin:10
                                                                    anchors.verticalCenter:parent.verticalCenter
                                                                }
                                                                Text
                                                                {
                                                                    text:filePath
                                                                    color:Qt.rgba(255/255,255/255,255/255,0.5)
                                                                    font.family:"微软雅黑"
                                                                    font.pixelSize:14
                                                                    elide:Text.ElideRight
                                                                    anchors.left:perPythonVersionItemText.right
                                                                    anchors.leftMargin:10
                                                                    anchors.right:parent.right
                                                                    anchors.rightMargin:10
                                                                    anchors.verticalCenter:parent.verticalCenter
                                                                    MouseArea
                                                                    {
                                                                        id:pythonPathMouse
                                                                        anchors.fill:parent
                                                                        hoverEnabled:true
                                                                        propagateComposedEvents:true  
                                                                        cursorShape:Qt.PointingHandCursor                                                                     
                                                                        onPressed:(mouse)=>mouse.accepted = false
                                                                        ToolTip {
                                                                            text: filePath
                                                                            timeout: 3000
                                                                            delay: 600
                                                                            visible: pythonPathMouse.containsMouse
                                                                            width:pythonPathToolTipText.implicitWidth + 16
                                                                            height:pythonPathToolTipText.implicitHeight + 16
                                                                            x:pythonPathMouse.x - width/2
                                                                            y:pythonPathMouse.y-height
                                                                            background: Rectangle {
                                                                                color: "#000000"  
                                                                                border.color: Qt.rgba(255/255, 255/255, 255/255, 0.3)
                                                                                border.width: 1
                                                                                radius: 4
                                                                            }
                                                                            
                                                                            contentItem: Text {
                                                                                id:pythonPathToolTipText
                                                                                text: filePath
                                                                                color: "#FFFFFF"  
                                                                                font.family: "微软雅黑"
                                                                                font.pixelSize: 14
                                                                                wrapMode: Text.NoWrap  
                                                                            }                                                                           
                                                                            padding: 8                                                                                                                                                                                                                            
                                                                        }
                                                                    }
                                                                }
                                                                
                                                            }
                                                        }
                                                    }                                                                                                                                                
                                                }                                              
                                                ScrollBar.vertical:ScrollBar
                                                {
                                                    id:pythonVersionScrollBar
                                                    hoverEnabled: true
                                                    interactive: true
                                                    policy: ScrollBar.AsNeeded
                                                    width: 10
                                                    background: null
                                                    contentItem: Rectangle {
                                                        visible: parent.size < 1.0 && parent.policy !== ScrollBar.AlwaysOff
                                                        color: pythonVersionScrollBar.pressed ? "#505050" : (pythonVersionScrollBar.hovered ? Qt.rgba(1, 1, 1, 0.4) : Qt.rgba(1, 1, 1, 0.3))
                                                        radius: width / 2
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
        }
    }      
    
    // 提示无自定义算法的Dialog
    Dialog {
        id: noCustomAlgorithmDialog
        anchors.centerIn: parent
        width: 400
        height: 220
        modal: true
        closePolicy: Popup.CloseOnEscape
        
        property bool userConfirmed: false
        
        onAccepted: {
            userConfirmed = true
            fileManagerPanel.executeApply()
        }
        
        onRejected: {
            userConfirmed = false           
        }       
        background: Rectangle 
        {
            Image
            {
                id:backImg
                anchors.fill:parent  
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1                                 
                fillMode: Image.Pad
                verticalAlignment: Image.AlignHCenter
                horizontalAlignment: Image.AlignHCenter
                visible: false
                source: "../../image/backGround.png"
            }
            Rectangle {
                id: backMask
                anchors.fill: parent
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1
                radius: 20
                visible: false  // 遮罩图形隐藏
                
            }
            OpacityMask {
                anchors.fill: parent
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1
                source: backImg
                maskSource: backMask 
            }
            color: "transparent"
            radius: 20
            border.color: Qt.rgba(255/255,255/255,255/255,0.3)
            Rectangle
            {
                anchors.fill:parent
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1
                color: Qt.rgba(9/255,12/255,20/255,0.7)
                radius: 20
            }                        
        } 
        
        contentItem: Item {
            Column {
                anchors.fill:parent
                leftPadding: 20
                rightPadding: 20
                topPadding: 20
                bottomPadding: 16
                spacing: 10
                
                Item
                {                   
                    width: parent.width -40
                    height: 40
                    Image
                    {
                        width: 32
                        height: 32
                        anchors.left:parent.left
                        anchors.verticalCenter:parent.verticalCenter
                        source: "../../image/request.png"
                    }
                    Text
                    {
                        font.family:"微软雅黑"
                        font.pixelSize:16
                        text: qsTr("Apply custom equation") // 应用自定义方程
                        color: "#FFF"
                        anchors.left:parent.left
                        anchors.leftMargin:32+16
                        anchors.verticalCenter:parent.verticalCenter
                    }
                }                             
                Text {
                    id: noCustomAlgorithmText
                    text: qsTr("Currently no custom algorithm detected,there will be using the built-in algorithm engine,Do you want to continue applying?") // 无自定义算法，将使用内置算法引擎，是否继续应用
                    font.family: "微软雅黑"
                    font.pixelSize: 14
                    color: "#FFF"
                    wrapMode: Text.Wrap
                    width: parent.width -40
                    anchors.horizontalCenter: parent.horizontalCenter
                    horizontalAlignment: Text.AlignLeft
                }
                Item
                {
                    width: parent.width
                    height: parent.height - 40 - 32 - 10 - 10 -10 - 16 - noCustomAlgorithmText.implicitHeight - 20
                }
                Row {
                    spacing: 20
                    anchors.right:parent.right 
                    anchors.rightMargin: 20                
                    
                    Rectangle {
                        width: 80
                        height: 32
                        color: cancelMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.15) : "transparent"
                        border.color: Qt.rgba(255/255,255/255,255/255,0.36)
                        border.width: 1
                        radius: 6
                        scale: cancelMouse.containsMouse? 1.02 : 1.0
                       
                        Behavior on color {
                            ColorAnimation {
                                duration: 200
                                easing.type: Easing.OutQuad
                            }
                        }
                    
                        Behavior on scale {
                            NumberAnimation {
                                duration: 200
                                easing.type: Easing.OutQuad
                            }
                        }                      
                        Text {
                            text: qsTr("Cancel") // 取消
                            font.family: "微软雅黑"
                            font.pixelSize: 14
                            color: "#FFF"
                            anchors.centerIn: parent
                        }
                        
                        MouseArea {
                            id: cancelMouse
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                noCustomAlgorithmDialog.reject()
                            }
                        }
                    }
                    
                    Rectangle {
                        width: 80
                        height: 32
                        color: confirmMouse.containsMouse ? "#1A68FF" : "#0057FF"
                        radius: 6
                        scale: confirmMouse.containsMouse? 1.02 : 1.0
                        Behavior on color {
                            ColorAnimation {
                                duration: 200
                                easing.type: Easing.OutQuad
                            }
                        }
                        Behavior on scale {
                            NumberAnimation {
                                duration: 200
                                easing.type: Easing.OutQuad
                            }
                        }
                        Text {
                            text: qsTr("Continue") // 继续
                            font.family: "微软雅黑"
                            font.pixelSize: 14
                            color: "#FFF"
                            anchors.centerIn: parent
                        }
                        
                        MouseArea {
                            id: confirmMouse
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                noCustomAlgorithmDialog.accept()
                            }
                        }
                    }
                }
            }
        }
    }    
}


