import os


# 获取当前项目根目录（generate_code.py 在 logicData/ 目录下，项目根在上一级）
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def flatten_qdeeponet_params(params):
    """
    针对qDeepOnet结构，将嵌套参数拉平成一层，包含：
    - input_layer, quantum_layer, nn_layer, pre_training
    - dataset_config -> 派生出模板所需键：num_train/num_test/num_points/train_sample_num/test_sample_num
    - training_config -> 直接合并 batch_size/learning_rate/epochs
    - inference_layer -> 提取推理参数（如 test_function）
    """
    flat = {}
    flat.update(params.get("input_layer", {}))
    flat.update(params.get("quantum_layer", {}))
    flat.update(params.get("nn_layer", {}))
    flat.update(params.get("pre_training", {}))

    dataset_cfg = params.get("dataset_config", {})
    if dataset_cfg:
        # 名称适配到模板中的变量名
        if "train_samples" in dataset_cfg:
            flat["num_train"] = dataset_cfg.get("train_samples")
        if "test_samples" in dataset_cfg:
            flat["num_test"] = dataset_cfg.get("test_samples")
        if "discretization_points" in dataset_cfg:
            flat["num_points"] = dataset_cfg.get("discretization_points")
        if "train_sampling_points" in dataset_cfg:
            flat["train_sample_num"] = dataset_cfg.get("train_sampling_points")
        if "test_sampling_points" in dataset_cfg:
            flat["test_sample_num"] = dataset_cfg.get("test_sampling_points")
        # 新增：无论是否上传，始终注入（为空则 r""）
        flat["dataset_upload_path"] = f'r"{dataset_cfg.get("dataset_upload_path", "")}"'

    training_cfg = params.get("training_config", {})
    if training_cfg:
        flat.update(
            {
                k: v
                for k, v in training_cfg.items()
                if k in ("batch_size", "learning_rate", "epochs")
            }
        )

    # 提取推理层参数（test_function 等）
    inference_cfg = params.get("inference_layer", {})
    if inference_cfg:
        # 提取测试函数表达式
        if "test_function" in inference_cfg:
            flat["test_function"] = inference_cfg.get("test_function")

    # 提取公式参数（扩散系数等）
    formula_params_cfg = params.get("formula_params", {})
    if formula_params_cfg:
        # 提取公式参数值（扩散系数 a）
        if "formula_param_value" in formula_params_cfg:
            flat["a"] = formula_params_cfg.get("formula_param_value")

    # 为 display 脚本添加 num_cal（从 discretization_points 获取）
    if "num_points" in flat:
        flat["num_cal"] = flat["num_points"]

    # 添加项目根目录（用于模板中的 PROJECT_ROOT 占位符）
    flat["project_root"] = f'r"{PROJECT_ROOT}"'

    # 确保布尔类型参数（如 use_TF）是真正的布尔值而不是字符串
    if "use_TF" in flat:
        use_tf_value = flat["use_TF"]
        if isinstance(use_tf_value, str):
            # 字符串转布尔：支持 "true"/"True"/"1" 等
            flat["use_TF"] = use_tf_value.lower() in ("true", "1", "yes")
        elif isinstance(use_tf_value, bool):
            pass  # 已经是布尔值，保持不变
        else:
            # 其他类型（如数字），转为布尔
            flat["use_TF"] = bool(use_tf_value)

    return flat


def flatten_custom_params(params):
    """
    自定义模式参数扁平化：将 customCanvasParam（列表）或已是字典的 params
    统一转换为模板所需的字典形式。

    期望输出键：
      - n_qubits (int)
      - batch_size (int)
      - embedding_type (str)
      - layer_type (str)
      - n_layers (int)
      - repeat_times (int)
      - measurement_ops (str, Python 表达式，如 qml.probs(...) 或 qml.PauliX(wires=0))
      - features (str)
    """
    # 如果已经是字典，补齐默认键后直接返回
    if isinstance(params, dict):
        flat = dict(params)
        flat.setdefault("n_qubits", 4)
        flat.setdefault("batch_size", 2)
        flat.setdefault("embedding_type", "AmplitudeEmbedding")
        flat.setdefault("layer_type", "StronglyEntanglingLayers")
        flat.setdefault("n_layers", 1)
        flat.setdefault("repeat_times", 1)
        flat.setdefault("measurement_ops", "None")
        flat.setdefault("features", "")
        return flat

    # 否则按 customCanvasParam 列表解析
    if not isinstance(params, list):
        # 非预期类型，返回默认
        return {
            "n_qubits": 4,
            "batch_size": 2,
            "embedding_type": "AmplitudeEmbedding",
            "layer_type": "StronglyEntanglingLayers",
            "n_layers": 1,
            "repeat_times": 1,
            "measurement_ops": "None",
            "features": "",
        }

    def _find_by_module(module_type):
        for item in params:
            if item.get("moduleType") == module_type:
                return item
        return None

    def _find_by_item(item_type):
        for item in params:
            if item.get("itemType") == item_type:
                return item
        return None

    def _get_param_value(item, name, default=None):
        if not item:
            return default
        for p in item.get("params", []):
            if p.get("name") == name:
                return p.get("value", default)
        return default

    # 输入参数
    input_item = _find_by_item("QuantumInput")
    n_qubits = _get_param_value(input_item, "n_qubits", 4)
    batch_size = _get_param_value(input_item, "batch_size", 2)
    try:
        n_qubits = int(n_qubits)
    except Exception:
        n_qubits = 4
    try:
        batch_size = int(batch_size)
    except Exception:
        batch_size = 2

    # 嵌入与层
    embedding_item = _find_by_module("Embedding templates")
    layer_item = _find_by_module("Layer templates")

    embedding_type = (
        embedding_item.get("itemType") if embedding_item else "AmplitudeEmbedding"
    )
    layer_type = (
        layer_item.get("itemType") if layer_item else "StronglyEntanglingLayers"
    )

    n_layers = _get_param_value(layer_item, "n_layers", 1)
    repeat_times = _get_param_value(layer_item, "repeat_times", 1)
    try:
        n_layers = int(n_layers)
    except Exception:
        n_layers = 1
    try:
        repeat_times = int(repeat_times)
    except Exception:
        repeat_times = 1

    # 测量
    meas_item = _find_by_module("Measurement")
    measurement_ops_expr = "None"
    if meas_item:
        meas_type = meas_item.get("itemType")
        if meas_type == "ProbMeasurement":
            measurement_ops_expr = f"qml.probs(wires=[i for i in range({n_qubits})])"
        elif meas_type == "ExpvalMeasurement":
            pauli = _get_param_value(meas_item, "measure_type", "PauliZ")
            qubit = _get_param_value(meas_item, "measure_qubit", 1)
            try:
                qubit = int(qubit)
            except Exception:
                qubit = 1
            wire_idx = max(0, qubit - 1)  # 1-based -> 0-based
            measurement_ops_expr = f"qml.{pauli}(wires={wire_idx})"

    # 获取features参数
    features = ""
    if embedding_item:
        features = _get_param_value(embedding_item, "features", "")

    return {
        "n_qubits": n_qubits,
        "batch_size": batch_size,
        "embedding_type": embedding_type,
        "layer_type": layer_type,
        "n_layers": n_layers,
        "repeat_times": repeat_times,
        "measurement_ops": measurement_ops_expr,
        "features": features,
    }


def _render_template(template_path: str, flat_params: dict) -> str:
    template_code = ""
    try:
        with open(template_path, "r", encoding="utf-8") as f:
            template_code = f.read()
    except Exception as e:
        raise ValueError(f"读取模板失败: {e}")
    # 转义模板里的花括号，仅保留我们要替换的占位符
    template_code = template_code.replace("{", "{{").replace("}", "}}")
    for k in flat_params.keys():
        template_code = template_code.replace("{{" + k + "}}", "{" + k + "}")

    replace_dict = {}
    for k, v in flat_params.items():
        if k in (
            "measurement_ops",
            "features",
            "model_name_literal",
            "fun_name",  # 原样注入，模板中已有引号
            "project_root",
            "dataset_upload_path",  # 原样注入，不再额外加引号
        ):
            replace_dict[k] = str(v)
        elif isinstance(v, bool):
            # 布尔值转为 Python 字面量：True 或 False（不加引号）
            replace_dict[k] = str(v)
        elif isinstance(v, str):
            replace_dict[k] = f'"{v}"'
        else:
            replace_dict[k] = str(v)

    try:
        return template_code.format(**replace_dict)
    except Exception as e:
        raise ValueError(f"模板渲染失败: {e}")


# 模板注册：便于按类型输出多个文件，后续仅需在此处登记新模板
TEMPLATE_REGISTRY = {
    "custom": [
        {
            "template": "dynamic_quantum_nn_template.py",
            "output": "dynamic_quantum_nn.py",
            "flattener": flatten_custom_params,
        },
    ],
    "qDeepOnet": [
        {
            "template": "qDeepONet_pl_template.py",
            "output": "qDeepONet_pl.py",
            "flattener": flatten_qdeeponet_params,
        },
        {
            "template": "train_template.py",
            "output": "train.py",
            "flattener": flatten_qdeeponet_params,
        },
        {
            "template": "display_{model_name_literal}.py",
            "output": "display_{model_name_literal}.py",
            "flattener": flatten_qdeeponet_params,
        },
    ],
}


def generate_files(config_json: dict):
    """
    根据配置一次性生成一个类型对应的所有目标文件。
    返回列表：[ {"filename": str, "code": str}, ... ]
    """
    type_ = config_json.get("type")
    params = config_json.get("params", {})
    template_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "res")

    if type_ not in TEMPLATE_REGISTRY:
        raise ValueError(f"不支持的type: {type_}")

    outputs = []
    for spec in TEMPLATE_REGISTRY[type_]:
        flattener = spec["flattener"]
        flat_params = flattener(params)
        # 注入通用额外占位符
        if type_ == "qDeepOnet":
            # 来自前端映射后的后端键，例如 antiderivative/rdiffusion 等
            model_name_value = config_json.get("formula_type")
            if not model_name_value:
                raise ValueError("缺少 formula_type，不能生成 display_{model_name}.py")
            # 使用不同占位符名，避免影响模板中 f"{model_name}" 风格
            flat_params.setdefault("model_name_literal", model_name_value.lower())

        # 根据 model_name_literal 动态格式化模板与输出文件名
        # 只有当模板或输出名中包含占位符时才需要 model_name_literal
        template_name = spec["template"]
        output_name = spec["output"]

        if (
            "{model_name_literal}" in template_name
            or "{model_name_literal}" in output_name
        ):
            model_name_literal = flat_params.get("model_name_literal")
            if not model_name_literal:
                raise ValueError("缺少 model_name_literal")
            # 转换为小写以匹配实际的模板文件名（Linux系统区分大小写）
            template_name = template_name.format(
                model_name_literal=model_name_literal.lower()
            )
            output_name = output_name.format(
                model_name_literal=model_name_literal.lower()
            )

        # 为 display_* 模板添加额外占位符
        if output_name.startswith("display_"):
            # 从推理层参数中获取测试函数表达式，如果未提供则使用默认值
            test_func_expr = flat_params.get("test_function", "sin(pi*x)")
            # 将 test_function 重命名为 fun_name 以匹配模板中的占位符
            flat_params["fun_name"] = test_func_expr

        template_path = os.path.join(template_dir, template_name)
        code = _render_template(template_path, flat_params)
        outputs.append({"filename": output_name, "code": code})
    return outputs
