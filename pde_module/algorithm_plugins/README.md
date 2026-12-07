# 1. 参数可视化编辑

## 快捷操作：
点击右上角“编辑当前JSON文本”，复制以下JSON代码并粘贴，再次点击“编辑当前JSON文本”后，即可在原参数基础上进行修改。
```
{
  "equation": {
    "type": "equation_test3",
    "name": "测试1",
    "latex": "u_t = a u + b u_x + c u_{xx}",
    "customEquationPath": "/Users/hujunpeng/AlgorithmPlugin/customEquation_20251120_160637",
    "groupIndex": "wsdlgk",
    "par_fix": [
      {
        "name": "a",
        "description": "零阶导数系数",
        "value": "0",
        "help": ""
      },
      {
        "name": "b",
        "description": "一阶导数系数",
        "value": "0",
        "help": ""
      },
      {
        "name": "c",
        "description": "二阶导数系数",
        "value": "1",
        "help": ""
      },
      {
        "name": "L",
        "description": "计算区域",
        "value": "17",
        "help": ""
      },
      {
        "name": "T",
        "description": "计算时间",
        "value": "1",
        "help": ""
      }
    ],
    "par_func": [],
    "hamiltonian": "hamiltonian_original",
    "discreteFormat": "discreteFormat_central",
    "boundaryCondition": "boundaryCondition_dirichlet",
    "initialCondition": "initialCondition_custom"
  },
  "boundaryCondition": [
    {
      "latex": "$u(0, t) = u_l, u(L, t) = u_r$",
      "name": "Dirichlet boundary",
      "par_fix": [
        {
          "description": "Left value",
          "help": "ul specifies the left value of the Dirichlet boundary condition.",
          "name": "ul",
          "value": "0"
        },
        {
          "description": "Right value",
          "help": "ur specifies the right value of the Dirichlet boundary condition.",
          "name": "ur",
          "value": "0"
        }
      ],
      "par_func": [],
      "type": "boundaryCondition_dirichlet"
    },
    {
      "latex": "$u(0, t) = u(L, t)$",
      "name": "Periodic boundary",
      "par_fix": [],
      "par_func": [],
      "type": "boundaryCondition_periodic"
    },
    {
      "latex": "$\\partial_x u(0, t) = u_l, \\partial_x u(L, t) = u_r$",
      "name": "Neumann boundary",
      "par_fix": [
        {
          "description": "Left value",
          "help": "ul specifies the left value of the Neumann boundary condition.",
          "name": "ul",
          "value": "0"
        },
        {
          "description": "Right value",
          "help": "ur specifies the right value of the Neumann boundary condition.",
          "name": "ur",
          "value": "0"
        }
      ],
      "par_func": [],
      "type": "boundaryCondition_neumann"
    }
  ],
  "discreteFormat": [
    {
      "latex": "$\\Delta u_{i} \\approx a \\frac{\\Delta t}{2\\Delta x} (u_{i+1}^{n} - u_{i-1}^{n})$",
      "name": "Central difference scheme",
      "par_fix": [
        {
          "description": "Number of spatial qubits",
          "help": "nx (which can take multiple values) specifies the number of spatial qubits, controlling the precision of the spatial discretization.",
          "name": "nx",
          "value": "4"
        }
      ],
      "par_func": [],
      "type": "discreteFormat_central"
    }
  ],
  "initialCondition": [
    {
      "type": "initialCondition_custom",
      "name": "自定义初始函数",
      "latex": "u(x,0) = u_0(x)",
      "par_fix": [],
      "par_func": [
        {
          "name": "u0(x)",
          "description": "初始函数",
          "value": "sin(2*pi*x/L)",
          "help": "",
          "par": []
        }
      ]
    }
  ],
  "hamiltonian": [
    {
      "latex": "--",
      "type": "hamiltonian_original",
      "name": "无须预处理",
      "description": "",
      "derivative": [
        {
          "parameter_indicator": "1",
          "parameter_coefficient": "a"
        },
        {
          "parameter_indicator": "x",
          "parameter_coefficient": "b"
        },
        {
          "parameter_indicator": "xx",
          "parameter_coefficient": "c"
        }
      ]
    }
  ],
  "type": "test3"
}
```

## 自定义参数

1. 方程类型

   - 支持配置自定义方程的 ID 、名称 、latex表达式，其中方程ID的配置最终确定算法的调用，所以避免重复
   - 支持配置哈密顿量预处理相关信息
   - 支持配置常规参数
   - 支持配置自定义函数

2. 边界条件

   - 由程序提供多选模式

3. 初始条件

   - 支持配置自定义初始条件的ID、名称、latex表达式等
   - 支持配置自定义函数
   
4. 离散格式

   - 由程序提供多选模式

# 2. 自定义算法编辑

## 方案一 不配置自定义算法，使用程序提供的通用算法

- 用户只需要编写上面可视化的参数配置后一键应用到主程序
- 用户可在此编辑中自由调试但应用主程序只会添加方程参数等

## 方案二 配置自定义算法，使用平台提供的薛定谔化接口

1. 算法命名
   当前继承base_plugin.py文件后，命名应该是当前算法的名称ID，便于程序通过此ID进行搜索加载
   算法py文件名和类名请统一使用算法名称ID，**也就是可视化参数中方程类型的名称ID**

2. 算法编写
   算法基类base_plugin.py，进行派生类算法，def execute(self, calcInfoList, **kwargs)是必须要实现的函数

   ```python
   try:
       from .base_plugin import AlgorithmPlugin   #当作为模块导入时，使用相对导入
   except ImportError:
       from base_plugin import AlgorithmPlugin    #开发者模式调试时使用绝对导入
   ```
   薛定谔化接口引入

3. 算法调试

   a. 请读取parameters.json这个文档获取新增方程的所有参数条件
   b. 通过plugin.execute(calcInfoList, **kwargs)调用

4. 算法应用
   点击左下角的应用按钮即可把算法应用到主程序中，即可修改自定义方程和自定义参数，根据自定义算法可视化观察结果
   需要编译为PYD文件使用，需要安装cython库，pip install cython 待讨论
