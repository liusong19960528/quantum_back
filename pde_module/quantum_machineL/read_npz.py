#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
import argparse
import numpy as np


def load_npz_file(path: str, allow_pickle: bool = False):
    """
    读取 .npz 或 .npy 文件。
    返回 (kind, data)
    - kind: "npz" 或 "npy"
    - data: 若为 npz -> dict[key] = ndarray/对象；若为 npy -> ndarray/对象
    """
    obj = np.load(path, allow_pickle=allow_pickle)
    try:
        if isinstance(obj, np.lib.npyio.NpzFile):
            data = {k: obj[k] for k in obj.files}
            return "npz", data
        else:
            return "npy", obj
    finally:
        # NpzFile 需要 close，ndarray 则不需要
        if hasattr(obj, "close"):
            try:
                obj.close()
            except Exception:
                pass


def array_preview(arr: np.ndarray, head: int = 5):
    """
    生成数组预览：对每个维度最多取前 head 项。
    """
    if not isinstance(arr, np.ndarray):
        return repr(arr)

    if arr.ndim == 0:
        return repr(arr.item())

    # 构造切片，每个维度前 head 项
    slices = tuple(slice(0, min(head, s)) for s in arr.shape)
    sample = arr[slices]
    # 使用 array2string 控制预览格式
    return np.array2string(
        sample,
        threshold=min(1000, sample.size),
        edgeitems=3,
        max_line_width=120
    )


def print_summary_for_value(name: str, value, head: int = 5):
    if isinstance(value, np.ndarray):
        print(f"- {name}: shape={value.shape}, dtype={value.dtype}, size={value.size}")
        print(f"  preview (each dim first {head}):")
        print(f"  {array_preview(value, head=head)}")
    else:
        # 兼容保存了 Python 对象的情况（需要 --allow-pickle）
        vtype = type(value).__name__
        print(f"- {name}: python_object type={vtype}")
        # 尝试给出简短预览
        try:
            text = repr(value)
            if len(text) > 500:
                text = text[:500] + "...(truncated)"
            print(f"  preview: {text}")
        except Exception as e:
            print(f"  preview: <unavailable: {e}>")


def main():
    parser = argparse.ArgumentParser(
        description="读取 .npz/.npy 文件并打印内容概要（键、形状、dtype、预览）"
    )
    parser.add_argument("path", nargs="?", help="NPZ/NPY 文件路径")
    parser.add_argument("--head", type=int, default=5, help="预览每个维度前 N 项，默认 5")
    parser.add_argument("--key", type=str, help="仅查看指定键（仅对 .npz 有效）")
    parser.add_argument("--allow-pickle", action="store_true", help="允许读取 pickled 对象")
    args = parser.parse_args()

    file_path = args.path
    if not file_path:
        file_path = input("请输入 .npz/.npy 文件路径: ").strip()

    file_path = os.path.expanduser(file_path)
    if not os.path.exists(file_path):
        print(f"文件不存在: {file_path}")
        sys.exit(1)

    try:
        kind, data = load_npz_file(file_path, allow_pickle=args.allow_pickle)
    except Exception as e:
        print(f"读取文件失败: {e}")
        print("如果文件中包含 Python 对象，请尝试加上 --allow-pickle")
        sys.exit(1)

    print(f"文件: {file_path}")
    print(f"类型: .{kind}")

    if kind == "npz":
        keys = list(data.keys())
        print(f"包含键数量: {len(keys)}")
        print("键列表:", keys)

        if args.key:
            if args.key not in data:
                print(f"未找到键: {args.key}")
                print(f"可用键: {keys}")
                sys.exit(1)
            print("\n仅显示指定键内容:")
            print_summary_for_value(args.key, data[args.key], head=args.head)
        else:
            print("\n所有键概要预览:")
            for k in keys:
                print_summary_for_value(k, data[k], head=args.head)
    else:
        # npy
        print("\n数组概要预览:")
        print_summary_for_value("array", data, head=args.head)


if __name__ == "__main__":
    main()