from PySide6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.token import Token


class PythonSyntaxHighlighter(QSyntaxHighlighter):
    """
    优化的Python语法高亮器，使用与深色主题(#161A22)协调的配色方案
    基于Monokai主题并进行了对比度和可读性优化
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.lexer = PythonLexer()
        self.formats = {}
        self._setup_optimized_formats()

    def _setup_optimized_formats(self):
        """设置优化的语法高亮颜色方案"""
        
        # 关键字 - 鲜艳的粉红色/品红色
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#F92672"))
        keyword_format.setFontWeight(QFont.Bold)
        self.formats[Token.Keyword] = keyword_format
        self.formats[Token.Keyword.Constant] = keyword_format
        self.formats[Token.Keyword.Declaration] = keyword_format
        self.formats[Token.Keyword.Namespace] = keyword_format
        self.formats[Token.Keyword.Pseudo] = keyword_format
        self.formats[Token.Keyword.Reserved] = keyword_format
        self.formats[Token.Keyword.Type] = keyword_format
        
        # 函数和类名 - 明亮的绿色
        function_format = QTextCharFormat()
        function_format.setForeground(QColor("#A6E22E"))
        function_format.setFontWeight(QFont.Bold)
        self.formats[Token.Name.Function] = function_format
        self.formats[Token.Name.Class] = function_format
        self.formats[Token.Name.Decorator] = function_format
        
        # 字符串 - 温暖的黄色
        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#E6DB74"))
        self.formats[Token.Literal.String] = string_format
        self.formats[Token.Literal.String.Single] = string_format
        self.formats[Token.Literal.String.Double] = string_format
        self.formats[Token.Literal.String.Doc] = string_format
        self.formats[Token.Literal.String.Escape] = string_format
        self.formats[Token.Literal.String.Interpol] = string_format
        
        # 注释 - 柔和的灰色
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#75715E"))
        comment_format.setFontItalic(True)
        self.formats[Token.Comment] = comment_format
        self.formats[Token.Comment.Single] = comment_format
        self.formats[Token.Comment.Multiline] = comment_format
        
        # 数字 - 紫色/蓝紫色
        number_format = QTextCharFormat()
        number_format.setForeground(QColor("#AE81FF"))
        self.formats[Token.Literal.Number] = number_format
        self.formats[Token.Literal.Number.Integer] = number_format
        self.formats[Token.Literal.Number.Float] = number_format
        self.formats[Token.Literal.Number.Hex] = number_format
        self.formats[Token.Literal.Number.Oct] = number_format
        
        # 运算符 - 明亮的粉红色
        operator_format = QTextCharFormat()
        operator_format.setForeground(QColor("#F92672"))
        self.formats[Token.Operator] = operator_format
        self.formats[Token.Operator.Word] = operator_format
        
        # 内置函数 - 青色
        builtin_format = QTextCharFormat()
        builtin_format.setForeground(QColor("#66D9EF"))
        builtin_format.setFontItalic(True)
        self.formats[Token.Name.Builtin] = builtin_format
        self.formats[Token.Name.Builtin.Pseudo] = builtin_format
        
        # 异常 - 橙红色
        exception_format = QTextCharFormat()
        exception_format.setForeground(QColor("#FD971F"))
        exception_format.setFontWeight(QFont.Bold)
        self.formats[Token.Name.Exception] = exception_format
        
        # 装饰器 - 亮绿色
        decorator_format = QTextCharFormat()
        decorator_format.setForeground(QColor("#A6E22E"))
        decorator_format.setFontItalic(True)
        self.formats[Token.Name.Decorator] = decorator_format
        
        # 变量和属性 - 浅白色
        name_format = QTextCharFormat()
        name_format.setForeground(QColor("#F8F8F2"))
        self.formats[Token.Name] = name_format
        self.formats[Token.Name.Attribute] = name_format
        self.formats[Token.Name.Variable] = name_format
        
        # Self和cls - 橙色斜体
        self_format = QTextCharFormat()
        self_format.setForeground(QColor("#FD971F"))
        self_format.setFontItalic(True)
        self.formats[Token.Name.Builtin.Pseudo] = self_format
        
        # 标点符号 - 浅灰白色
        punctuation_format = QTextCharFormat()
        punctuation_format.setForeground(QColor("#F8F8F2"))
        self.formats[Token.Punctuation] = punctuation_format
        
        # 特殊符号 - 粉色
        special_format = QTextCharFormat()
        special_format.setForeground(QColor("#F92672"))
        self.formats[Token.Literal.String.Symbol] = special_format

    def _format_for(self, token_type):
        """获取token类型对应的格式，支持父类型回退"""
        t = token_type
        # 向上回退父类型，直到匹配到样式
        while t is not None:
            fmt = self.formats.get(t)
            if fmt is not None:
                return fmt
            # pygments Token 类型有 parent 属性
            t = getattr(t, 'parent', None)
        return None

    def highlightBlock(self, text):
        """对文本块进行语法高亮"""
        try:
            if not text:
                return
            # 防止超长行导致 UI 卡顿或高亮超时
            if len(text) > 5000:
                return
            
            index = 0
            for token_type, token_text in lex(text, self.lexer):
                if not token_text:
                    continue
                length = len(token_text)
                fmt = self._format_for(token_type)
                if fmt is not None:
                    self.setFormat(index, length, fmt)
                index += length
        except KeyboardInterrupt:
            # 避免键盘中断冒泡到 Qt 导致报错
            return
        except Exception as e:
            # 兜底，确保高亮失败不影响编辑器
            # 在开发时可以打印错误便于调试
            # print(f"Syntax highlighting error: {e}")
            pass


