import sympy
import numpy as np
import json, re
from testAlgorithm.newModule.library import initial_schro_fp
from copy import deepcopy
from testAlgorithm.settings.info import *

class JSONParser:
    def __init__(self, calcJsonList=None):
        self.error = False
        self.JsonData = {}
        self.parameters = []

        if calcJsonList:
            self.load(calcJsonList)
            self.parse()

    def load(self, calcJsonList: list):
        """
        加载计算 JSON 配置，自动解析 equation、边界条件、初值条件、离散格式与解法方法。
        
        参数：
            calcJsonList: list[str] —— JSON 字符串列表，每个元素对应一个计算配置。
        
        解析结果：
            self.JsonData: dict —— 结构化配置字典，示例：
                {
                    "equation": {...},
                    "boundaryCondition": {...},
                    "initialCondition": {...},
                    "discreteFormat": {...},
                    "hamiltonian": {...},
                    "solutionMethod": {...}
                }
        """
        self.error = False
        self.JsonData = {}

        for calcJson in calcJsonList:
            try:
                data = json.loads(calcJson)
            except json.JSONDecodeError as e:
                self.error = True
                raise ValueError(f"JSON 解码失败: {e}")

            # ---- Case 1: 包含 equation（主配置）----
            if 'equation' in data:
                eq = data['equation']
                self.JsonData['equation'] = eq
                self.JsonData['type'] = data['type']

                # 遍历所有类型字段
                for key, value in data.items():
                    if key in ['equation', 'type']:
                        continue
                    if not isinstance(value, list):
                        continue  # 跳过非选项数组字段

                    # 根据 equation 中选择的类型找到对应对象
                    selected_type = eq.get(key)
                    if not selected_type:
                        continue
                    match = next((obj for obj in value if obj['type'] == selected_type), None)
                    if match:
                        self.JsonData[key] = match
                    else:
                        print(f"未找到匹配的 {key} 类型: {selected_type}")

            # ---- Case 2: 不含 equation（如 solutionMethod）----
            else:
                if 'type' in data and data['type'].startswith('solutionMethod_'):
                    self.JsonData['solutionMethod'] = data
                else:
                    print(f"未识别的 JSON 类型: {data.get('type', '未知')}")

    def parse(self):
        """
        解析 self.JsonData，生成结构化参数 self.parameters。
        自动校验数值类型、构造函数表达式，并补全默认初始条件函数。
        """
        if not hasattr(self, "JsonData") or not self.JsonData:
            raise ValueError("JsonData 为空，请先调用 load() 方法加载 JSON。")

        self.parameters = []
        parameters = {}
        
        for name, optionObj in self.JsonData.items():
            # equation、solutionMethod、boundaryCondition、hamiltonian 等
            if name == 'type': 
                continue
            try:
                key, type_ = optionObj["type"].split("_", 1)
            except Exception:
                print(f"无效类型定义: {optionObj.get('type', '未知')}")
                continue

            # 初始化结构
            parameters[key] = {"type": type_, "par_fix": {}, "par_func": {}}

            # ========== 固定参数 ==========
            for par in optionObj.get("par_fix", []):
                self.check_value(par)
                parameters[key]["par_fix"][par["name"]] = par["value"]

            # ========== 函数参数 ==========
            for par in optionObj.get("par_func", []):
                try:
                    substitutions = {sympy.Symbol(p['name']): float(p['value']) for p in par['par']}
                    funcStr = sympy.simplify(par['value']).subs(substitutions)
                    parameters[key]["par_func"][par["name"]] = funcStr
                except Exception as e:
                    par['value'] += '&'
                    par['value'] += ERROR_PARSE_FUNCTION
                    self.error = True

            # ========== 哈密顿量参数 ==========
            if key == 'hamiltonian':
                parameters[key]['derivative'] = {}
                for par in optionObj.get("derivative", []):
                    parameters[key]['derivative'][par['parameter_indicator']] = par['parameter_coefficient']

        # ========== 多参数展开 ==========
        if "discreteFormat" in parameters and "solutionMethod" in parameters:
            self.parameters = self._expand_multi_parameters(parameters)

    def get_calcJonsList(self):
        ans = [{}, {}]
        for key, value in self.JsonData.items():
            if key in ['equation', 'type']:
                ans[0][key] = value
            elif key == 'solutionMethod':
                ans[1] = value
            else:
                ans[0][key] = [value]
        for i in range(2):
            ans[i] = json.dumps(ans[i], ensure_ascii=False)
        return ans

    def get_success_rate(self):
        ans = ''
        for par in self.parameters:
            na = int(par['solutionMethod']['par_fix']['na'])
            R = float(par['solutionMethod']['par_fix'].get('R', 4))
            order = int(par['solutionMethod']['par_fix'].get('order', 2))
            point = int(par['solutionMethod']['par_fix'].get('point', 1))

            dp = 2 * R * np.pi / 2**na
            p = np.arange(- R * np.pi, R * np.pi, step=dp)
            fp = initial_schro_fp(p, order=order)
            point_index = int(np.ceil(point * 2**na / R / np.pi / 2)) + 2**(na-1)
            prob = np.linalg.norm(fp[point_index:]) / np.linalg.norm(fp) * 100

            if ans != '':
                ans += ', '
            ans += f"{prob:.2f}%"
        return ans


    # ====== 工具函数 ======
    @staticmethod
    def checkList(s):
        s = re.sub(r'[\[\]【】,，;；]', ' ', s)
        return re.sub(r'\s+', ' ', s.strip())

    def check_value(self, par):
        if par['name'] in ['nx', 'na']:
            try:
                par['value'] = self.checkList(par['value'])
                temp = par['value'].split(' ')
                temp = [int(x) for x in temp]
                if max(temp) > 30:
                    raise RuntimeError(ERROR_NX_NA_TOO_LARGE)
            except ValueError:
                par['value'] += '&'
                par['value'] += ERROR_PARAMETER_TYPE
                self.error = True
            except RuntimeError:
                par['value'] += '&'
                par['value'] += ERROR_NX_NA_TOO_LARGE
                self.error = True
        else:
            try:
                temp = float(par['value'])
            except Exception:
                par['value'] += '&'
                par['value'] += ERROR_PARAMETER_TYPE_FLOAT
                self.error = True

    def _expand_multi_parameters(self, parameters):
        """检查并展开 nx、na 的多参数组合"""
        if "nx" not in parameters["discreteFormat"]["par_fix"]:
            parameters["discreteFormat"]["par_fix"]["nx"] = "4"
        nxlist = self.checkList(parameters["discreteFormat"]["par_fix"]["nx"]).split(" ")
        nalist = self.checkList(parameters["solutionMethod"]["par_fix"]["na"]).split(" ")

        ans = []
        for nx in nxlist:
            for na in nalist:
                par = deepcopy(parameters)
                par["discreteFormat"]["par_fix"]["nx"] = nx
                par["solutionMethod"]["par_fix"]["na"] = na
                ans.append(par)
        return ans
