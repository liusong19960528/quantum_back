boundaryConditionList = [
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
]

discreteFormatList = [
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
]