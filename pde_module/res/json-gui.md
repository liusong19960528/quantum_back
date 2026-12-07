* 离散格式：

* [ ] 迎风格式（Upwind scheme）
* [ ] 中心差分（Central difference scheme）

```
"discreteFormat": [
    {
        "latex": "$\\Delta u_{i} \\approx \\frac{\\Delta t}{\\Delta x} (u_{i}^{n} - u_{i-1}^{n}), a > 0$",
        "name": "Upwind scheme",
        "par_fix": [
            {
                "description": "Number of spatial qubits",
                "help": "nx (which can take multiple values) specifies the number of spatial qubits, controlling the precision of the spatial discretization.",
                "name": "nx",
                "value": "4"
            }
        ],
        "par_func": [],
        "type": "discreteFormat_upwind"
    },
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


```

* 边界条件

* [ ] 齐次狄利克雷边界（Homogeneous Dirichlet boundary）
* [ ] 周期边界（Periodic boundary）
* [ ] 常数狄利克雷边界（Constant Dirichlet boundary）
* [ ] 非齐次狄利克雷边界（Nonhomogeneous boundary）
* [ ] 常数诺伊曼边界（Constant Neumann boundary）
* [ ] 常数罗宾边界（Constant Robin boundary）


```
[
    {
        "latex": "$u(0, t) = 0, u(L, t) = 0$",
        "name": "Homogeneous Dirichlet boundary",
        "par_fix": [],
        "par_func": [],
        "type": "boundaryCondition_homogeneousDirichlet"
    },
    {
        "latex": "$u(0, t) = u(L, t)$",
        "name": "Periodic boundary",
        "par_fix": [],
        "par_func": [],
        "type": "boundaryCondition_periodic"
    },
    {
        "latex": "$u(0, t) = g_1, u(L, t) = g_2$",
        "name": "Constant Dirichlet boundary",
        "par_fix": [
            {
                "description": "Left boundary",
                "help": "g_1 is a constant, which determines the value of the left boundary.",
                "name": "g1",
                "value": "0"
            },
            {
                "description": "Right boundary",
                "description": "右边界值",
                "help": "g_2 is a constant, which determines the value of the right boundary.",
                "name": "g2",
                "value": "0"
            }
        ],
        "par_func": [],
        "type": "boundaryCondition_constantDirichlet"
    },
    {
        "latex": "$u(0, t) = g_1(t), u(L, t) = g_2(t)$",
        "name": "Nonhomogeneous Dirichlet boundary",
        "par_fix": [],
        "par_func": [
            {
                "description": "Left boundary",
                "help": "g_1(t) is a nonhomogeneous function, which determines the value of the left boundary.",
                "latex": "$g_1(t) = b \\sin(t)$",
                "name": "g1(t)",
                "par": [
                    {
                        "name": "b",
                        "value": "1"
                    }
                ],
                "value": "b * sin(t)"
            },
            {
                "description": "Right boundary",
                "help": "g_2(t) is a nonhomogeneous function, which determines the value of the right boundary.",
                "latex": "$g_2(t) = c \\sin(t)$",
                "name": "g2(t)",
                "par": [
                    {
                        "name": "c",
                        "value": "1"
                    }
                ],
                "value": "c * sin(t)"
            }
        ],
        "type": "boundaryCondition_nonhomogeneousDirichlet"
    },
    {
        "latex": "$\\frac{\\partial u}{\\partial x}(0, t) = g_1, \\frac{\\partial u}{\\partial x}(L, t) = g_2$",
        "name": "Constant Neumann boundary",
        "par_fix": [
            {
                "description": "Left boundary",
                "help": "g_1 is a constant, which determines the value of derivative on the left boundary.",
                "name": "g1",
                "value": "0"
            },
            {
                "description": "Right boundary",
                "help": "g_2 is a constant, which determines the value of derivative on the right boundary.",
                "name": "g2",
                "value": "0"
            }
        ],
        "par_func": [],
        "type": "boundaryCondition_constantNeumann"
    },
    {
        "latex": "$A_1 u(0,t) + B_1 \\frac{\\partial u}{\\partial x}(0, t) = C_1, A_2 u(L,t) + B_2 \\frac{\\partial u}{\\partial x}(L, t) = C_2$",
        "name": "Constant Robin boundary",
        "par_fix": [
            {
                "description": "Left boundary",
                "help": "A_1 is a constant, which determines the first parameter of left Robin boundary.",
                "name": "A1",
                "value": "0"
            },
            {
                "description": "Left boundary",
                "help": "B_1 is a constant, which determines the second parameter of left Robin boundary.",
                "name": "B1",
                "value": "0"
            },
            {
                "description": "Left boundary",
                "help": "C_1 is a constant, which determines the third parameter of left Robin boundary.",
                "name": "C1",
                "value": "0"
            },
            {
                "description": "Right boundary",
                "help": "A_2 is a constant, which determines the first parameter of right Robin boundary.",
                "name": "A2",
                "value": "0"
            },
            {
                "description": "Right boundary",
                "help": "B_2 is a constant, which determines the second parameter of right Robin boundary.",
                "name": "B2",
                "value": "0"
            },
            {
                "description": "Right boundary",
                "help": "C_2 is a constant, which determines the third parameter of right Robin boundary.",
                "name": "C2",
                "value": "0"
            }
        ],
        "par_func": [],
        "type": "boundaryCondition_constantRobin"
    }
]
```
