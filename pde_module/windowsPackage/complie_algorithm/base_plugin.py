from abc import ABC, abstractmethod

class AlgorithmPlugin(ABC):
    @abstractmethod
    def execute(self, calcInfoList, **kwargs):
        """
        算法执行入口
        calcInfoList : 计算参数信息
        **kwargs :  回调函数 logCallback 控制台计算信息 (int,str) 消息类型和日志信息,消息类型默认传0,后续优化再添加日志颜色   
                    imageCallBack 计算结果图集 (list,list) 表示绘图列表 ,计算信息文件列表
                    circuitCallBack 量子电路图 (str)
                    postMsgCallBack 消息提示(int,str)  (int消息类型 0: 成功 1: 警告 2:错误)  str:具体消息内容 
        """
        pass
