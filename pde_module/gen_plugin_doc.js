// 生成《算法插件接口文档.docx》
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  AlignmentType, LevelFormat, HeadingLevel, BorderStyle, WidthType,
  ShadingType, Header, Footer, PageNumber
} = require("docx");

const FONT = { ascii: "Arial", eastAsia: "Microsoft YaHei" };
const MONO = "Consolas";

// ---------- 辅助函数 ----------
function h1(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(text)] });
}
function h2(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(text)] });
}
function p(text, opts = {}) {
  return new Paragraph({
    spacing: { after: 120 },
    ...opts,
    children: [new TextRun({ text, ...opts.run })],
  });
}
function bullet(text) {
  return new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    spacing: { after: 60 },
    children: [new TextRun(text)],
  });
}
// 代码块：逐行段落，等宽字体 + 浅灰底纹
function code(lines) {
  return lines.map(
    (line) =>
      new Paragraph({
        spacing: { after: 0, line: 300 },
        shading: { fill: "F2F2F2", type: ShadingType.CLEAR },
        children: [new TextRun({ text: line === "" ? " " : line, font: MONO, size: 18 })],
      })
  );
}

// 表格（DXA 双宽度）
const border = { style: BorderStyle.SINGLE, size: 1, color: "BFBFBF" };
const cellBorders = { top: border, bottom: border, left: border, right: border };
function cell(text, width, opts = {}) {
  const runs = Array.isArray(text)
    ? text
    : [new Paragraph({ children: [new TextRun({ text, bold: !!opts.bold, font: opts.mono ? MONO : FONT, size: opts.mono ? 18 : 20 })] })];
  return new TableCell({
    borders: cellBorders,
    width: { size: width, type: WidthType.DXA },
    shading: opts.header ? { fill: "DEEAF6", type: ShadingType.CLEAR } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: runs,
  });
}
function makeTable(colWidths, headerRow, rows) {
  return new Table({
    width: { size: colWidths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
    columnWidths: colWidths,
    rows: [
      new TableRow({
        tableHeader: true,
        children: headerRow.map((t, i) => cell(t, colWidths[i], { header: true, bold: true })),
      }),
      ...rows.map(
        (r) =>
          new TableRow({
            children: r.map((c, i) => {
              if (typeof c === "object" && c !== null && c.text !== undefined) {
                return cell(c.text, colWidths[i], c);
              }
              return cell(c, colWidths[i]);
            }),
          })
      ),
    ],
  });
}
function empty() {
  return new Paragraph({ spacing: { after: 120 }, children: [] });
}

// ---------- 文档内容 ----------
const children = [
  // 封面标题
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 2400, after: 480 },
    children: [new TextRun({ text: "UnitaryLab PDE 算法插件接口文档", bold: true, size: 56 })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 240 },
    children: [new TextRun({ text: "—— 自定义算法插件开发指南 ——", size: 28, color: "595959" })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 120 },
    children: [new TextRun({ text: "版本：V1.0", size: 24, color: "595959" })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 120 },
    children: [new TextRun({ text: "适用产品：UnitaryLab PDE 客户端", size: 24, color: "595959" })],
  }),
  new Paragraph({ pageBreakBefore: true, children: [] }),

  // ===== 1 概述 =====
  h1("1. 概述"),
  p("UnitaryLab PDE 客户端支持通过算法插件机制扩展自定义的 PDE（偏微分方程）求解算法。开发者在客户端的可视化界面中配置方程与参数后，由插件完成具体的数值/量子计算，并通过回调接口将日志、结果图与量子电路图回传给客户端展示。"),
  h2("1.1 插件的加载与调用流程"),
  p("用户发起计算后，宿主程序按以下顺序选择算法实现："),
  bullet("第一步：查找内置算法（testAlgorithm 中与方程类型同名的函数）；"),
  bullet("第二步：未找到内置算法时，按方程类型 ID 在 algorithm_plugins 目录中加载同名插件并调用 execute 方法；"),
  bullet("第三步：插件加载或执行失败时，自动回退到通用（general）算法。"),
  p("因此，若插件未按预期执行，请优先检查插件命名与加载日志（见第 5 章常见问题）。"),
  h2("1.2 命名规范（重要）"),
  p("插件的三个名称必须保持一致："),
  bullet("插件文件名（不含扩展名），例如 myEquation.py / myEquation.pyd；"),
  bullet("插件类名，例如 class myEquation(AlgorithmPlugin)；"),
  bullet("可视化参数配置中“方程类型”的 ID，即 equation.type 去掉 equation_ 前缀后的部分。"),
  p("宿主程序通过方程类型 ID 检索同名插件，三者不一致将导致插件无法被找到。"),

  // ===== 2 接口定义 =====
  h1("2. 插件接口定义"),
  h2("2.1 基类 AlgorithmPlugin"),
  p("插件必须继承基类 AlgorithmPlugin 并实现 execute 抽象方法："),
  ...code([
    "from abc import ABC, abstractmethod",
    "",
    "class AlgorithmPlugin(ABC):",
    "    @abstractmethod",
    "    def execute(self, calcInfoList, **kwargs):",
    '        """',
    "        算法执行入口",
    "        calcInfoList : 计算参数信息（JSON 字符串列表）",
    "        **kwargs    : 回调函数（见 2.3 节）",
    '        """',
    "        pass",
  ]),
  empty(),
  p("在插件文件中按如下方式导入基类（兼容模块导入与独立调试两种场景）："),
  ...code([
    "try:",
    "    from .base_plugin import AlgorithmPlugin   # 作为模块导入时（客户端内运行）",
    "except ImportError:",
    "    from base_plugin import AlgorithmPlugin    # 开发调试时直接运行",
  ]),
  empty(),

  h2("2.2 输入参数 calcInfoList"),
  p("calcInfoList 是一个 JSON 字符串列表（list[str]），每个元素对应一组完整的计算参数。插件需自行解析："),
  ...code([
    "import json",
    "data = json.loads(calcInfoList[0])",
  ]),
  empty(),
  p("解析后的顶层结构如下："),
  makeTable(
    [2600, 1400, 5026],
    ["字段", "类型", "说明"],
    [
      ["equation", "object", "当前方程定义，含 type、par_fix、par_func 等；其 type 值决定调用哪个插件"],
      ["boundaryCondition", "array", "边界条件候选列表，取其中 type == equation.boundaryCondition 的项"],
      ["initialCondition", "array", "初始条件候选列表，取其中 type == equation.initialCondition 的项"],
      ["discreteFormat", "array", "离散格式候选列表，取其中 type == equation.discreteFormat 的项"],
      ["hamiltonian", "array", "哈密顿量预处理候选列表，取其中 type == equation.hamiltonian 的项"],
    ]
  ),
  empty(),
  p("每个配置项的通用结构："),
  makeTable(
    [2200, 1600, 5226],
    ["字段", "类型", "说明"],
    [
      ["type", "string", "类型标识，命名规则为“类别_ID”，例如 equation_heat、boundaryCondition_dirichlet"],
      ["name", "string", "显示名称"],
      ["latex", "string", "LaTeX 公式表达式（用于界面展示）"],
      ["par_fix", "array", "固定参数列表，每项含 name / description / value / help，value 为字符串类型"],
      ["par_func", "array", "函数参数列表，每项含 name / value（表达式）/ par（表达式内参数）/ help"],
    ]
  ),
  empty(),
  p("参数表达式约定：函数表达式（如 \"b*sin(2*pi*x/L)\"）支持 sin、cos、tan、exp、log、ln、sqrt、abs、pi 等常见数学函数，以及 ^ 幂运算符，宿主侧会将其映射为 NumPy 函数。"),
  p("建议编写统一的参数读取辅助函数，按 name 检索 par_fix / par_func，避免依赖数组顺序（示例见第 3 章）。"),

  h2("2.3 回调函数（kwargs）"),
  p("execute 的 **kwargs 中由宿主注入以下 4 个回调函数，用于向客户端回传计算过程信息："),
  makeTable(
    [2900, 3200, 2926],
    ["回调", "签名", "用途"],
    [
      ["logCallback", "logCallback(level, text)", "输出日志到控制台。level=0 普通信息，level=1 错误信息"],
      ["imageCallBack", "imageCallBack(fig_path, file_path, error)", "回传计算结果图。fig_path 为图片文件绝对路径，file_path 为数据文件路径，error 为错误信息（无错误传空字符串）"],
      ["circuitCallBack", "circuitCallBack(circuit_path, error)", "回传量子电路图。circuit_path 为电路图文件绝对路径，error 同上"],
      ["postMsgCallBack", "postMsgCallBack(msgType, msgInfo)", "在客户端弹出消息框提示用户"],
    ]
  ),
  empty(),
  p("使用注意事项："),
  bullet("图片建议使用 png 格式，并传入绝对路径；写入完成后确保文件已关闭再回调；"),
  bullet("多个错误信息可使用“###”拼接，宿主会拆分后逐条显示；"),
  bullet("回调均为可选使用，但建议至少通过 logCallback 输出关键进度，便于用户判断计算状态。"),

  // ===== 3 完整示例 =====
  h1("3. 完整示例"),
  p("下面是一个最小可运行插件 myEquation.py，演示参数读取、日志输出与结果回传的完整流程："),
  ...code([
    "import json",
    "",
    "try:",
    "    from .base_plugin import AlgorithmPlugin",
    "except ImportError:",
    "    from base_plugin import AlgorithmPlugin",
    "",
    "",
    "def get_fix_param(option, name, default=None):",
    '    """按名称从 par_fix 中读取固定参数"""',
    "    for par in option.get('par_fix', []):",
    "        if par['name'] == name:",
    "            return par['value']",
    "    return default",
    "",
    "",
    "def get_selected(options, type_id):",
    '    """从候选列表中取出当前选中的配置项"""',
    "    for opt in options:",
    "        if opt['type'] == type_id:",
    "            return opt",
    "    return None",
    "",
    "",
    "class myEquation(AlgorithmPlugin):",
    "    def execute(self, calcInfoList, **kwargs):",
    "        log     = kwargs.get('logCallback')",
    "        image   = kwargs.get('imageCallBack')",
    "        circuit = kwargs.get('circuitCallBack')",
    "",
    "        data = json.loads(calcInfoList[0])",
    "        equation = data['equation']",
    "",
    "        # 读取方程参数",
    "        L = float(get_fix_param(equation, 'L', 1.0))",
    "        T = float(get_fix_param(equation, 'T', 1.0))",
    "",
    "        # 读取选中的边界条件 / 离散格式",
    "        bc = get_selected(data['boundaryCondition'],",
    "                          equation['boundaryCondition'])",
    "        df = get_selected(data['discreteFormat'],",
    "                          equation['discreteFormat'])",
    "        nx = int(get_fix_param(df, 'nx', 4))",
    "",
    "        log(0, f'开始计算: L={L}, T={T}, nx={nx}')",
    "",
    "        # ===== 在这里实现求解逻辑 =====",
    "        # ... 计算并生成结果图 fig.png、电路图 circuit.png ...",
    "",
    "        # 回传结果（路径需替换为实际生成的文件）",
    "        # image(r'D:/work/fig.png', r'D:/work/result.dat', '')",
    "        # circuit(r'D:/work/circuit.png', '')",
    "",
    "        log(0, '计算完成')",
  ]),
  empty(),
  p("对应的可视化参数配置中，方程类型的 ID 必须为 myEquation（即 type 字段为 equation_myEquation），客户端才能检索到该插件。"),

  // ===== 4 打包与投放 =====
  h1("4. 打包与投放"),
  h2("4.1 开发调试"),
  bullet("将插件 .py 文件放入客户端的 algorithm_plugins 目录即可被自动发现；"),
  bullet("客户端监听该目录的文件变更，保存插件文件后自动热重载，无需重启客户端；"),
  bullet("以 _ 开头的文件，以及 __init__、base_plugin、lazy_loader、plugin_manager、plugin_watcher 等框架文件不会被当作插件加载。"),
  h2("4.2 发布部署"),
  bullet("正式发布时建议使用 Cython 将插件编译为 .pyd 文件后投放；"),
  bullet("打包版客户端的插件投放目录为：可执行文件旁的 _internal/algorithm_plugins/，该目录优先级高于内置目录；"),
  bullet("投放后重启客户端或等待热重载生效，在方程配置中选择对应的方程类型 ID 即可使用。"),

  // ===== 5 注意事项与常见问题 =====
  h1("5. 注意事项与常见问题"),
  h2("5.1 运行环境限制"),
  bullet("插件在客户端的独立工作线程/进程中执行，请勿在插件中直接操作界面组件；"),
  bullet("宿主已将 OMP_NUM_THREADS 等数值计算库线程数限制为 1，插件内如需并行请自行评估；"),
  bullet("空间量子比特数 nx 与辅助量子比特数 na 之和大于 40 时，宿主将拒绝计算并报错。"),
  h2("5.2 常见问题"),
  makeTable(
    [4200, 4826],
    ["现象", "排查方向"],
    [
      ["插件没有被执行，结果来自通用算法", "检查插件文件名/类名/方程类型 ID 三者是否一致；查看控制台是否有“插件加载失败”日志"],
      ["修改插件后不生效", "确认文件保存在被监听的 algorithm_plugins 目录；打包版客户端确认投放到 _internal/algorithm_plugins/"],
      ["界面提示参数类型错误", "par_fix 的 value 均为字符串，插件内需自行转换为 float/int；多值参数（如 nx）可能为空格分隔的多个值"],
      ["结果图/电路图不显示", "确认回调传入的是绝对路径且文件已写入关闭；建议使用 png 格式"],
    ]
  ),
  empty(),
  p("如仍无法解决，请收集客户端控制台日志（含插件加载与回退信息）后联系技术支持。"),
];

// ---------- 文档组装 ----------
const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: 21 } } },
    paragraphStyles: [
      {
        id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 32, bold: true, font: FONT, color: "1F4E79" },
        paragraph: { spacing: { before: 360, after: 240 }, outlineLevel: 0 },
      },
      {
        id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, font: FONT, color: "2E75B6" },
        paragraph: { spacing: { before: 240, after: 160 }, outlineLevel: 1 },
      },
    ],
  },
  numbering: {
    config: [
      {
        reference: "bullets",
        levels: [
          {
            level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
            style: { paragraph: { indent: { left: 480, hanging: 240 } } },
          },
        ],
      },
    ],
  },
  sections: [
    {
      properties: {
        page: {
          size: { width: 11906, height: 16838 }, // A4
          margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 },
        },
      },
      headers: {
        default: new Header({
          children: [
            new Paragraph({
              alignment: AlignmentType.RIGHT,
              children: [new TextRun({ text: "UnitaryLab PDE 算法插件接口文档", size: 18, color: "808080" })],
            }),
          ],
        }),
      },
      footers: {
        default: new Footer({
          children: [
            new Paragraph({
              alignment: AlignmentType.CENTER,
              children: [
                new TextRun({ text: "第 ", size: 18, color: "808080" }),
                new TextRun({ children: [PageNumber.CURRENT], size: 18, color: "808080" }),
                new TextRun({ text: " 页", size: 18, color: "808080" }),
              ],
            }),
          ],
        }),
      },
      children,
    },
  ],
});

const outPath = "res/documents/算法插件接口文档.docx";
Packer.toBuffer(doc).then((buffer) => {
  fs.writeFileSync(outPath, buffer);
  console.log("生成成功: " + outPath);
});
