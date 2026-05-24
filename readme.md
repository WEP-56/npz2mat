# NPZ2MAT — NumPy → MATLAB 格式转换工具

图形界面工具，将 `.npz` 文件转换为 MATLAB `.mat` 格式。

## 文件说明

```
npz2mat.py   主程序（直接运行或打包）
build.py     打包脚本（生成 exe）
```

## 直接运行（需要 Python 环境）

```bash
pip install numpy scipy
python npz2mat.py
```

可选安装拖拽支持：
```bash
pip install tkinterdnd2
```

## 打包成 exe（Windows）

```bash
pip install numpy scipy pyinstaller
pip install tkinterdnd2   # 可选，拖拽功能
python build.py
```

打包完成后，`dist/NPZ2MAT.exe` 即为独立可执行文件，无需 Python 环境。

## 使用方法

1. 点击中间区域（或拖入文件）选择 `.npz` 文件
2. 默认输出到同目录同名 `.mat` 文件，可点击"更改"修改路径
3. 点击"开始转换"

## 注意事项

- MATLAB 变量名只支持字母/数字/下划线，且不能以数字开头
  程序会自动将不合法的 key 名加上 `var_` 前缀
- 依赖 `scipy.io.savemat`，输出为 MATLAB v5 格式（兼容 MATLAB 5.0+）
- 不支持 MATLAB v7.3（HDF5）格式输出