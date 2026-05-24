#!/usr/bin/env python3
"""
打包脚本：将 npz2mat.py 打包成单个 exe
用法：python build.py
需要先安装：pip install pyinstaller numpy scipy tkinterdnd2
"""

import subprocess
import sys
import os

def check_deps():
    deps = ["numpy", "scipy", "pyinstaller"]
    for dep in deps:
        try:
            __import__(dep)
        except ImportError:
            print(f"正在安装 {dep}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])

def build():
    check_deps()

    # 尝试获取 tkinterdnd2 路径（拖拽支持，可选）
    try:
        import tkinterdnd2
        dnd_path = os.path.dirname(tkinterdnd2.__file__)
        dnd_args = [
            f"--add-data={dnd_path};tkinterdnd2",
        ]
        print("✅ 检测到 tkinterdnd2，将启用拖拽功能")
    except ImportError:
        dnd_args = []
        print("⚠️  未检测到 tkinterdnd2，拖拽功能不可用（点击选择文件仍正常）")
        print("   可选安装：pip install tkinterdnd2")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",           # 打包成单个 exe
        "--windowed",          # 不显示控制台窗口
        "--name=NPZ2MAT",      # 输出文件名
        "--clean",
        *dnd_args,
        "npz2mat.py",
    ]

    print("\n开始打包...\n")
    subprocess.check_call(cmd)
    print("\n✅ 打包完成！exe 位于 dist/NPZ2MAT.exe")

if __name__ == "__main__":
    build()