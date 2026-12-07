from abc import ABC, abstractmethod

class AlgorithmPlugin(ABC):
    @abstractmethod
    def execute(self, calcInfoList, **kwargs):
        """
        算法执行入口
        calcInfoList : 计算参数信息
        **kwargs : 回调函数 logCallback 控制台计算信息  imageCallBack 计算结果绘制图 circuitCallBack 量子电路图 postMsgCallBack 提示框messageBox
        """
        pass
