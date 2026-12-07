"""
Python语法高亮器
基于QSyntaxHighlighter实现Python代码的语法高亮
"""

from PySide6.QtCore import QRegularExpression
from PySide6.QtGui import (
    QSyntaxHighlighter,
    QTextCharFormat,
    QColor,
    QFont,
    QTextDocument,
)


class PythonSyntaxHighlighter(QSyntaxHighlighter):
    """Python语法高亮器，参考VSCode的Python高亮风格"""

    def __init__(self, document=None):
        super().__init__(document)

        # 定义高亮规则列表
        self.highlighting_rules = []

        # 1. 关键字格式 (类似VSCode的紫色/蓝色)
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#C586C0"))  # VSCode紫色
        keyword_format.setFontWeight(QFont.Bold)

        keywords = [
            "and",
            "as",
            "assert",
            "async",
            "await",
            "break",
            "class",
            "continue",
            "def",
            "del",
            "elif",
            "else",
            "except",
            "False",
            "finally",
            "for",
            "from",
            "global",
            "if",
            "import",
            "in",
            "is",
            "lambda",
            "None",
            "nonlocal",
            "not",
            "or",
            "pass",
            "raise",
            "return",
            "True",
            "try",
            "while",
            "with",
            "yield",
        ]

        for keyword in keywords:
            pattern = QRegularExpression(r"\b" + keyword + r"\b")
            self.highlighting_rules.append((pattern, keyword_format))

        # 2. 内置函数格式 (类似VSCode的黄色)
        builtin_format = QTextCharFormat()
        builtin_format.setForeground(QColor("#DCDCAA"))  # VSCode黄色

        builtins = [
            "abs",
            "all",
            "any",
            "ascii",
            "bin",
            "bool",
            "bytearray",
            "bytes",
            "callable",
            "chr",
            "classmethod",
            "compile",
            "complex",
            "delattr",
            "dict",
            "dir",
            "divmod",
            "enumerate",
            "eval",
            "exec",
            "filter",
            "float",
            "format",
            "frozenset",
            "getattr",
            "globals",
            "hasattr",
            "hash",
            "help",
            "hex",
            "id",
            "input",
            "int",
            "isinstance",
            "issubclass",
            "iter",
            "len",
            "list",
            "locals",
            "map",
            "max",
            "memoryview",
            "min",
            "next",
            "object",
            "oct",
            "open",
            "ord",
            "pow",
            "print",
            "property",
            "range",
            "repr",
            "reversed",
            "round",
            "set",
            "setattr",
            "slice",
            "sorted",
            "staticmethod",
            "str",
            "sum",
            "super",
            "tuple",
            "type",
            "vars",
            "zip",
            "__import__",
        ]

        for builtin in builtins:
            pattern = QRegularExpression(r"\b" + builtin + r"\b")
            self.highlighting_rules.append((pattern, builtin_format))

        # 3. 类名格式 (大写开头的标识符，蓝绿色)
        class_format = QTextCharFormat()
        class_format.setForeground(QColor("#4EC9B0"))  # VSCode青色
        pattern = QRegularExpression(r"\b[A-Z][a-zA-Z0-9_]*\b")
        self.highlighting_rules.append((pattern, class_format))

        # 4. 函数定义格式
        function_format = QTextCharFormat()
        function_format.setForeground(QColor("#DCDCAA"))  # VSCode黄色
        pattern = QRegularExpression(r"\bdef\s+([a-zA-Z_][a-zA-Z0-9_]*)")
        self.highlighting_rules.append((pattern, function_format))

        # 5. 装饰器格式
        decorator_format = QTextCharFormat()
        decorator_format.setForeground(QColor("#C586C0"))  # 紫色
        pattern = QRegularExpression(r"@[a-zA-Z_][a-zA-Z0-9_.]*")
        self.highlighting_rules.append((pattern, decorator_format))

        # 6. 数字格式 (浅绿色)
        number_format = QTextCharFormat()
        number_format.setForeground(QColor("#B5CEA8"))  # VSCode浅绿色
        pattern = QRegularExpression(r"\b[0-9]+\.?[0-9]*([eE][+-]?[0-9]+)?\b")
        self.highlighting_rules.append((pattern, number_format))

        # 7. 字符串格式 (橙色/棕色)
        self.string_format = QTextCharFormat()
        self.string_format.setForeground(QColor("#CE9178"))  # VSCode橙棕色

        # 单引号字符串
        pattern = QRegularExpression(r"'[^'\\]*(\\.[^'\\]*)*'")
        self.highlighting_rules.append((pattern, self.string_format))

        # 双引号字符串
        pattern = QRegularExpression(r'"[^"\\]*(\\.[^"\\]*)*"')
        self.highlighting_rules.append((pattern, self.string_format))

        # 8. 注释格式 (绿色)
        self.comment_format = QTextCharFormat()
        self.comment_format.setForeground(QColor("#6A9955"))  # VSCode绿色
        self.comment_format.setFontItalic(True)
        pattern = QRegularExpression(r"#[^\n]*")
        self.highlighting_rules.append((pattern, self.comment_format))

        # 9. self关键字
        self_format = QTextCharFormat()
        self_format.setForeground(QColor("#9CDCFE"))  # VSCode浅蓝色
        self_format.setFontItalic(True)
        pattern = QRegularExpression(r"\bself\b")
        self.highlighting_rules.append((pattern, self_format))

        # 10. 多行字符串（三引号）
        self.triple_single_quote = QRegularExpression(r"'''")
        self.triple_double_quote = QRegularExpression(r'"""')

    def highlightBlock(self, text):
        """
        高亮一个文本块
        这个方法会被QSyntaxHighlighter自动调用
        """
        # 应用单行规则
        for pattern, format in self.highlighting_rules:
            match_iterator = pattern.globalMatch(text)
            while match_iterator.hasNext():
                match = match_iterator.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), format)

        # 处理多行字符串
        self.setCurrentBlockState(0)

        # 处理三引号字符串（单引号）
        self._match_multiline(text, self.triple_single_quote, 1, self.string_format)
        # 处理三引号字符串（双引号）
        self._match_multiline(text, self.triple_double_quote, 2, self.string_format)

    def _match_multiline(self, text, delimiter, in_state, style):
        """
        处理多行字符串

        Args:
            text: 当前文本行
            delimiter: 分隔符（三引号）
            in_state: 状态标识
            style: 格式样式
        """
        # 如果之前的状态不是在多行字符串中
        if self.previousBlockState() == in_state:
            start = 0
            add = 0
        else:
            match = delimiter.match(text)
            start = match.capturedStart() if match.hasMatch() else -1
            add = match.capturedLength() if match.hasMatch() else 0

        # 循环处理多行字符串
        while start >= 0:
            match = delimiter.match(text, start + add)
            end = match.capturedStart() if match.hasMatch() else -1

            if end >= add:
                length = end - start + add + match.capturedLength()
                self.setCurrentBlockState(0)
            else:
                self.setCurrentBlockState(in_state)
                length = len(text) - start + add

            self.setFormat(start, length, style)

            match = delimiter.match(text, start + length)
            start = match.capturedStart() if match.hasMatch() else -1


def highlight_python_code_to_html(code_text):
    """
    将Python代码转换为HTML格式的高亮代码

    本函数基于上面的PythonSyntaxHighlighter类的语法规则和颜色方案，
    但使用正则表达式直接生成HTML，以便在QML的Text组件中高效显示。

    使用正则表达式而非QSyntaxHighlighter.toHtml()的原因：
    1. QSyntaxHighlighter主要设计用于QTextEdit的实时交互式高亮
    2. QTextDocument.toHtml()会生成大量冗余的HTML样式代码
    3. 直接生成HTML更简洁、高效，适合在QML Text组件中显示

    颜色方案参考VSCode深色主题，与PythonSyntaxHighlighter保持一致。

    Args:
        code_text: Python源代码字符串

    Returns:
        str: HTML格式的高亮代码
    """
    import re
    import html

    if not code_text:
        return ""

    # 定义颜色样式（VSCode深色主题）
    colors = {
        "keyword": "#C586C0",  # 紫色 - 关键字
        "builtin": "#DCDCAA",  # 黄色 - 内置函数
        "class": "#4EC9B0",  # 青色 - 类名
        "function": "#DCDCAA",  # 黄色 - 函数
        "decorator": "#C586C0",  # 紫色 - 装饰器
        "number": "#B5CEA8",  # 浅绿色 - 数字
        "string": "#CE9178",  # 橙棕色 - 字符串
        "comment": "#6A9955",  # 绿色 - 注释
        "self": "#9CDCFE",  # 浅蓝色 - self
    }

    # 关键字列表
    keywords = [
        "and",
        "as",
        "assert",
        "async",
        "await",
        "break",
        "class",
        "continue",
        "def",
        "del",
        "elif",
        "else",
        "except",
        "False",
        "finally",
        "for",
        "from",
        "global",
        "if",
        "import",
        "in",
        "is",
        "lambda",
        "None",
        "nonlocal",
        "not",
        "or",
        "pass",
        "raise",
        "return",
        "True",
        "try",
        "while",
        "with",
        "yield",
    ]

    # 内置函数列表
    builtins = [
        "abs",
        "all",
        "any",
        "ascii",
        "bin",
        "bool",
        "bytearray",
        "bytes",
        "callable",
        "chr",
        "classmethod",
        "compile",
        "complex",
        "delattr",
        "dict",
        "dir",
        "divmod",
        "enumerate",
        "eval",
        "exec",
        "filter",
        "float",
        "format",
        "frozenset",
        "getattr",
        "globals",
        "hasattr",
        "hash",
        "help",
        "hex",
        "id",
        "input",
        "int",
        "isinstance",
        "issubclass",
        "iter",
        "len",
        "list",
        "locals",
        "map",
        "max",
        "memoryview",
        "min",
        "next",
        "object",
        "oct",
        "open",
        "ord",
        "pow",
        "print",
        "property",
        "range",
        "repr",
        "reversed",
        "round",
        "set",
        "setattr",
        "slice",
        "sorted",
        "staticmethod",
        "str",
        "sum",
        "super",
        "tuple",
        "type",
        "vars",
        "zip",
        "__import__",
    ]

    # 使用更安全的占位符标记
    PLACEHOLDER_PREFIX = "___PLACEHOLDER_"
    PLACEHOLDER_SUFFIX = "___"
    placeholders = {}

    def create_placeholder(content):
        """创建占位符，保存内容以防止被重复处理"""
        idx = len(placeholders)
        placeholder = f"{PLACEHOLDER_PREFIX}{idx}{PLACEHOLDER_SUFFIX}"
        placeholders[placeholder] = content
        return placeholder

    # 1. 处理注释 (必须最先处理，避免注释内容被高亮)
    def replace_comment(m):
        text = html.escape(m.group(1)).replace(" ", "&nbsp;")
        span = f'<span style="color: {colors["comment"]}; font-style: italic;">{text}</span>'
        return create_placeholder(span)

    code_text = re.sub(r"(#[^\n]*)", replace_comment, code_text)

    # 2. 处理字符串
    def replace_string(m):
        text = html.escape(m.group(1)).replace(" ", "&nbsp;")
        span = f'<span style="color: {colors["string"]};">{text}</span>'
        return create_placeholder(span)

    # 三引号字符串
    code_text = re.sub(r'("""[\s\S]*?""")', replace_string, code_text)
    code_text = re.sub(r"('''[\s\S]*?''')", replace_string, code_text)
    # 单行字符串
    code_text = re.sub(r'("[^"\\]*(?:\\.[^"\\]*)*")', replace_string, code_text)
    code_text = re.sub(r"('[^'\\]*(?:\\.[^'\\]*)*')", replace_string, code_text)

    # 3. 处理装饰器
    def replace_decorator(m):
        text = html.escape(m.group(1)).replace(" ", "&nbsp;")
        span = f'<span style="color: {colors["decorator"]};">{text}</span>'
        return create_placeholder(span)

    code_text = re.sub(r"(@[a-zA-Z_][a-zA-Z0-9_.]*)", replace_decorator, code_text)

    # 4. 处理self关键字
    def replace_self(m):
        text = html.escape(m.group(1)).replace(" ", "&nbsp;")
        span = (
            f'<span style="color: {colors["self"]}; font-style: italic;">{text}</span>'
        )
        return create_placeholder(span)

    code_text = re.sub(r"\b(self)\b", replace_self, code_text)

    # 5. 处理关键字
    def replace_keyword(m):
        text = html.escape(m.group(1)).replace(" ", "&nbsp;")
        span = f'<span style="color: {colors["keyword"]}; font-weight: bold;">{text}</span>'
        return create_placeholder(span)

    for keyword in keywords:
        code_text = re.sub(r"\b(" + keyword + r")\b", replace_keyword, code_text)

    # 6. 处理内置函数
    def replace_builtin(m):
        text = html.escape(m.group(1)).replace(" ", "&nbsp;")
        span = f'<span style="color: {colors["builtin"]};">{text}</span>'
        return create_placeholder(span)

    for builtin in builtins:
        code_text = re.sub(r"\b(" + builtin + r")\b", replace_builtin, code_text)

    # 7. 处理类名（大写开头的标识符）
    def replace_class(m):
        text = html.escape(m.group(1)).replace(" ", "&nbsp;")
        span = f'<span style="color: {colors["class"]};">{text}</span>'
        return create_placeholder(span)

    code_text = re.sub(r"\b([A-Z][a-zA-Z0-9_]*)\b", replace_class, code_text)

    # 8. 处理数字
    def replace_number(m):
        text = html.escape(m.group(1)).replace(" ", "&nbsp;")
        span = f'<span style="color: {colors["number"]};">{text}</span>'
        return create_placeholder(span)

    code_text = re.sub(
        r"\b([0-9]+\.?[0-9]*(?:[eE][+-]?[0-9]+)?)\b", replace_number, code_text
    )

    # 对剩余的普通文本进行HTML转义
    code_text = html.escape(code_text)

    # 先处理空格和缩进（在还原占位符之前），将空格转换为&nbsp;
    lines = code_text.split("\n")
    processed_lines = []
    for line in lines:
        # 将空格替换为&nbsp;以保持缩进
        if line:
            line = line.replace(" ", "&nbsp;")
        processed_lines.append(line)

    code_text = "<br>".join(processed_lines)

    # 还原所有占位符（占位符本身不包含HTML特殊字符，所以转义后不变）
    # 注意：占位符中的HTML标签可能包含空格，但由于我们在还原前就处理了空格，
    # 所以需要对占位符内容也做相应处理
    for placeholder, content in placeholders.items():
        # 占位符在之前的空格处理中可能被修改（如果包含空格的话）
        # 但我们的占位符设计不包含空格，所以可以直接替换
        code_text = code_text.replace(placeholder, content)

    # 返回HTML代码（不使用pre标签，让QML的Text组件控制字体和行高）
    return code_text
