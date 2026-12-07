import numpy as np
from scipy.special import erf
import json, re
import tempfile
from copy import deepcopy
from testAlgorithm.settings.info import *


# 参数列表转化
def checkList(s):
    for end in ['[', ']', '【', '】']:
        s = s.replace(end, '')
    for sep in ',，;；':
        s = s.replace(sep, ' ')
    s = s.strip()
    s = re.sub(r'\s+', ' ', s)  # 替换多个空格为一个空格
    return s

def parse_parameters(calcJonsList):
    parameters = {'ERROR': False}
    new_calcJonsList = []
    for calcJson in calcJonsList:
        data = json.loads(calcJson)
        if 'equation' in data:
            update_parameter(parameters, data['equation'])
            for key in ['boundaryCondition', 'initialCondition', 'discreteFormat', 'hamiltonian']:
                    temp = None
                    while data[key]:
                        optionObj = data[key].pop(0)
                        if optionObj['type'] == data['equation'][key]:
                            update_parameter(parameters, optionObj)
                            temp = optionObj
                            break
                    data[key] = [temp]
        else:
            update_parameter(parameters, data)
        new_calcJonsList.append(json.dumps(data, ensure_ascii=False))

    is_error = parameters['ERROR']
    # solutionMethod = json.loads(calcJonsList[1])
    # update_parameter(parameters, solutionMethod)
    
    # # 选择方程参数
    # JsonList = json.loads(calcJonsList[0])
    # update_parameter(parameters, JsonList['equation'])
    # if (parameters['solutionMethod']['type'] == 'block') and (parameters['equation']['type'] != 'heat'):
    #     raise ValueError(ERROR_BLOCK_NOTSUPPORT)
    
    # for key in ['boundaryCondition', 'initialCondition', 'discreteFormat']:
    #     for optionObj in JsonList[key]:
    #         if optionObj['type'] == JsonList['equation'][key]:
    #             update_parameter(parameters, optionObj)
    
    # 处理边界条件和初始条件
    process_initial_condition(parameters)
    
    # 检查多参数
    parameters = check_multi_parameters(parameters)
    
    # print(new_calcJonsList)
    return is_error, new_calcJonsList, parameters

def check_value(parameters, par):
    if par['name'] in ['nx', 'na']:
        try:
            par['value'] = checkList(par['value'])
            temp = par['value'].split(' ')
            temp = [int(x) for x in temp]
            if max(temp) > 40:
                raise RuntimeError(ERROR_NX_NA_TOO_LARGE)
        except ValueError:
            par['value'] += '&'
            par['value'] += ERROR_PARAMETER_TYPE
            parameters['ERROR'] = True
        except RuntimeError:
            par['value'] += '&'
            par['value'] += ERROR_NX_NA_TOO_LARGE
            parameters['ERROR'] = True
    else:
        try:
            temp = float(par['value'])
        except Exception:
            par['value'] += '&'
            par['value'] += ERROR_PARAMETER_TYPE_FLOAT
            parameters['ERROR'] = True

FUNCTION_MAP = {
    # 三角函数
    'sin': 'np.sin',
    'sine': 'np.sin',
    'cos': 'np.cos',
    'cosine': 'np.cos',
    'tan': 'np.tan',
    'tangent': 'np.tan',
    'cot': 'np.cot',
    'sec': 'np.sec',
    'csc': 'np.csc',
    
    # 反三角函数
    'arcsin': 'np.arcsin',
    'arccos': 'np.arccos',
    'arctan': 'np.arctan',
    'arctan2': 'np.arctan2',
    'sinh': 'np.sinh',
    'cosh': 'np.cosh',
    'tanh': 'np.tanh',
    
    # 指数对数
    'exp': 'np.exp',
    '^': '**',
    'log': 'np.log',
    'ln': 'np.log',
    'log10': 'np.log10',
    'log2': 'np.log2',
    
    # 其他
    'sqrt': 'np.sqrt',
    'square root': 'np.sqrt',
    'abs': 'np.abs',
    'absolute': 'np.abs',
    'sign': 'np.sign',
    'ceil': 'np.ceil',
    'floor': 'np.floor',
    'round': 'np.round',
    'pi': 'np.pi'
}

# 编译正则表达式（匹配函数名，支持大小写不敏感）
FUNCTION_REGEX = re.compile(
    r'(?<![a-zA-Z0-9_])(\\?)({})\b'.format('|'.join(
        re.escape(f) for f in sorted(FUNCTION_MAP.keys(), key=len, reverse=True)
    )),
    flags=re.IGNORECASE
)

def replace_math_functions(value):
    """
    将表达式中的数学函数名替换为 NumPy 函数。

    示例：
    - 输入: "b*Sin(x)"
    - 输出: "b*np.sin(x)"
    """

    def replacer(match):
        func_name = match.group(2).lower()  # 统一转为小写
        return FUNCTION_MAP.get(func_name, 'np.' + func_name)  # 替换为 NumPy 函数

    func = FUNCTION_REGEX.sub(replacer, value)
    
    if 'x' not in func:
        func = f'({func}) * np.ones_like(x)'
    func = func.replace('np.np.', 'np.')

    return func

FUNCTION_MAP_SP = {
    # 三角函数
    'sin': 'sympy.sin',
    'sine': 'sympy.sin',
    'cos': 'sympy.cos',
    'cosine': 'sympy.cos',
    'tan': 'sympy.tan',
    'tangent': 'sympy.tan',
    'cot': 'sympy.cot',
    'sec': 'sympy.sec',
    'csc': 'sympy.csc',
    
    # 反三角函数
    'arcsin': 'sympy.arcsin',
    'arccos': 'sympy.arccos',
    'arctan': 'sympy.arctan',
    'arctan2': 'sympy.arctan2',
    'sinh': 'sympy.sinh',
    'cosh': 'sympy.cosh',
    'tanh': 'sympy.tanh',
    
    # 指数对数
    'exp': 'sympy.exp',
    '^': '**',
    'log': 'sympy.log',
    'ln': 'sympy.log',
    'log10': 'sympy.log10',
    'log2': 'sympy.log2',
    
    # 其他
    'sqrt': 'sympy.sqrt',
    'square root': 'sympy.sqrt',
    'abs': 'sympy.abs',
    'absolute': 'sympy.abs',
    'sign': 'sympy.sign',
    'ceil': 'sympy.ceil',
    'floor': 'sympy.floor',
    'round': 'sympy.round',
    'pi': 'sympy.pi'
}

FUNCTION_REGEX_SP = re.compile(
    r'(?<![a-zA-Z0-9_])(\\?)({})\b'.format('|'.join(
        re.escape(f) for f in sorted(FUNCTION_MAP_SP.keys(), key=len, reverse=True)
    )),
    flags=re.IGNORECASE
)


def replace_math_functions_sp(value):
    """
    将表达式中的数学函数名替换为 Sympy 函数。

    示例：
    - 输入: "b*Sin(x)"
    - 输出: "b*sympy.sin(x)"
    """

    def replacer_sp(match):
        func_name = match.group(2).lower()  # 统一转为小写
        return FUNCTION_MAP_SP.get(func_name, 'sympy.' + func_name)  # 替换为 NumPy 函数

    func = FUNCTION_REGEX_SP.sub(replacer_sp, value)
    
    if 'u' not in func:
        func = f'({func}) * sympy.ones_like(u)'
    func = func.replace('sympy.sympy.', 'sympy.')

    return func


# 参数更新与格式化
def update_parameter(parameters, optionObj):
    key, type = optionObj['type'].split('_')
    parameters[key] = {}
    parameters[key]['type'] = type

    if key == 'hamiltonian':
        parameters[key]['derivative'] = {}
        if 'derivative' in optionObj:
            for par in optionObj['derivative']:
                parameters[key]['derivative'][par['parameter_indicator']] = par['parameter_coefficient']
            return

    if 'par_fix' in optionObj:
        for par in optionObj['par_fix']:
            check_value(parameters, par)
            parameters[key][par['name']] = par['value']
    
    if 'par_func' in optionObj:
        if optionObj['type'] == 'equation_traffic' or optionObj['type'] =='equation_hamiltonjacobi':
            for par in optionObj['par_func']:
                # funcStr = replace_math_functions_sp(par["value"])
                funcStr = par['value']
            parameters[key][par['name']] = funcStr
        else:
            for par in optionObj['par_func']:
                funcStr = 'lambda x'
                for var in par['par']:
                    check_value(parameters, var)
                    funcStr += f', {var["name"]}={float(var["value"])}'
                funcStr += f': {replace_math_functions(par["value"])}'
                parameters[key][par['name']] = funcStr

# 处理边界条件和初始条件
def process_initial_condition(parameters):
    ic = parameters['initialCondition']['type']
    f0 = "lambda x, L: np.sin(2 * np.pi * x / L)"
    if ic == 'sin':
        b, c = 1, 0
        if 'b' in parameters['initialCondition']:
            b = parameters['initialCondition']['b']
        if 'c' in parameters['initialCondition']:
            c = parameters['initialCondition']['c']
        b, c = float(b), float(c)
        f0 = f"lambda x, L: {b} * np.sin(2 * np.pi * (x + {c}) / L)"
    elif ic == 'discontinuous':
        b, c = 0, 1
        if 'b' in parameters['initialCondition']:
            b = parameters['initialCondition']['b']
        if 'c' in parameters['initialCondition']:
            c = parameters['initialCondition']['c']
        b, c = float(b), float(c)
        f0 = f"lambda x, L: {b} * (x < L / 2) + {c} * (x >= L / 2)"
    elif ic == 'bsEuropean':
        f0 = 'lambda x, K: np.maximum(-K, -np.exp(x))'
    elif ic == 'elastic':
        f0 = 'lambda x, L: np.exp(-(x-L/2)**2)'
        f1 = 'lambda x: 0'
        parameters['initialCondition']['f1'] = f1
    elif ic == 'heat2d':
        f0 = 'lambda x, y, L: np.sin(np.pi*x[:,None]/L) * np.sin(np.pi*y[None,:]/L)'
    elif ic == 'Gaussian':
        f0 = 'lambda x, L: np.exp(-(x-L/2)**2)'
    parameters['initialCondition']['f0'] = f0


# 检查多参数
def check_multi_parameters(parameters):
    ans = []
    nxlist = parameters['discreteFormat']['nx'].split(' ')
    nalist = parameters['solutionMethod']['na'].split(' ')
    for nx in nxlist:
        for na in nalist:
            par = deepcopy(parameters)
            par['discreteFormat']['nx'] = nx
            par['solutionMethod']['na'] = na
            ans.append(par)
    return ans

# 薛定谔化的初值函数
# def initial_schro_fp(p, order=1):
#     """
#     The initial function for the Schrodingerization scheme.
#     薛定谔化方法的初始函数
#     """

#     fp = np.exp(-np.abs(p))
#     if order == 2:
#         indices = np.where((p>-1) & (p<0))[0]
#         fp[indices] = (3/np.e-3) * p[indices]**3 + (4/np.e-5) * p[indices]**2 - p[indices] + 1
#     return fp

def initial_schro_fp(p, order=1):
    phi = (erf(order * p) + 1) / 2
    return phi * np.exp(-p)

# 薛定谔化成功率的计算函数
def success_rate(na, R, order):
    dp = 2 * R * np.pi / 2**na
    p = np.arange(- R * np.pi, R * np.pi, step=dp)
    fp = initial_schro_fp(p, order=order)
    prob = np.linalg.norm(fp[2**(na-1):]) / np.linalg.norm(fp) * 100
    return f'{prob:.2f}%'
