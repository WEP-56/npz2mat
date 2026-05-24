import tkinter as tk
from tkinter import filedialog, messagebox
import tkinter.ttk as ttk
import numpy as np
from scipy.io import savemat
import os
import threading


class NPZ2MATApp:
    def __init__(self, root):
        self.root = root
        self.root.title("NPZ → MAT Converter")
        self.root.geometry("520x380")
        self.root.resizable(False, False)
        self.root.configure(bg="#1a1a2e")

        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.status_text = tk.StringVar(value="等待选择文件...")
        self.progress_var = tk.DoubleVar(value=0)

        self._build_ui()
        self._bind_drop()

    def _build_ui(self):
        BG = "#1a1a2e"
        CARD = "#16213e"
        ACCENT = "#0f3460"
        HIGHLIGHT = "#e94560"
        TEXT = "#eaeaea"
        MUTED = "#8892a4"

        # Title
        title_frame = tk.Frame(self.root, bg=BG)
        title_frame.pack(pady=(24, 4))
        tk.Label(title_frame, text="NPZ", font=("Courier New", 28, "bold"),
                 fg=HIGHLIGHT, bg=BG).pack(side="left")
        tk.Label(title_frame, text=" → ", font=("Courier New", 22),
                 fg=MUTED, bg=BG).pack(side="left")
        tk.Label(title_frame, text="MAT", font=("Courier New", 28, "bold"),
                 fg="#00b4d8", bg=BG).pack(side="left")

        tk.Label(self.root, text="NumPy → MATLAB 格式转换工具",
                 font=("微软雅黑", 9), fg=MUTED, bg=BG).pack()

        # Drop zone / input selector
        drop_frame = tk.Frame(self.root, bg=CARD, bd=0, relief="flat",
                              highlightbackground=ACCENT, highlightthickness=2)
        drop_frame.pack(padx=32, pady=(18, 6), fill="x", ipady=10)

        self.drop_label = tk.Label(
            drop_frame,
            text="📂  点击选择 .npz 文件\n或将文件拖拽到此处",
            font=("微软雅黑", 10),
            fg=MUTED, bg=CARD, cursor="hand2"
        )
        self.drop_label.pack(pady=10)
        drop_frame.bind("<Button-1>", lambda e: self._pick_input())
        self.drop_label.bind("<Button-1>", lambda e: self._pick_input())
        self.drop_frame = drop_frame

        # Input path display
        path_frame = tk.Frame(self.root, bg=BG)
        path_frame.pack(padx=32, fill="x")
        tk.Label(path_frame, text="输入:", font=("微软雅黑", 8),
                 fg=MUTED, bg=BG, width=5, anchor="w").pack(side="left")
        self.input_label = tk.Label(path_frame, textvariable=self.input_path,
                                    font=("Courier New", 8), fg=TEXT, bg=BG,
                                    anchor="w", wraplength=380)
        self.input_label.pack(side="left", fill="x", expand=True)

        # Output selector
        out_frame = tk.Frame(self.root, bg=BG)
        out_frame.pack(padx=32, pady=(12, 0), fill="x")
        tk.Label(out_frame, text="输出:", font=("微软雅黑", 8),
                 fg=MUTED, bg=BG, width=5, anchor="w").pack(side="left")
        self.output_label = tk.Label(out_frame, textvariable=self.output_path,
                                     font=("Courier New", 8), fg=TEXT, bg=BG,
                                     anchor="w", wraplength=300)
        self.output_label.pack(side="left", fill="x", expand=True)
        tk.Button(out_frame, text="更改", font=("微软雅黑", 8),
                  fg=TEXT, bg=ACCENT, activebackground=HIGHLIGHT,
                  activeforeground=TEXT, bd=0, padx=8, pady=2,
                  cursor="hand2", command=self._pick_output).pack(side="right")

        # Progress bar
        style = ttk.Style()
        style.theme_use("default")
        style.configure("custom.Horizontal.TProgressbar",
                         troughcolor=CARD, background=HIGHLIGHT,
                         thickness=4, borderwidth=0)
        self.progress = ttk.Progressbar(self.root, variable=self.progress_var,
                                        maximum=100, length=456,
                                        style="custom.Horizontal.TProgressbar")
        self.progress.pack(padx=32, pady=(16, 0))

        # Status
        tk.Label(self.root, textvariable=self.status_text,
                 font=("微软雅黑", 9), fg=MUTED, bg=BG).pack(pady=(6, 0))

        # Convert button
        self.convert_btn = tk.Button(
            self.root,
            text="开始转换",
            font=("微软雅黑", 11, "bold"),
            fg="white", bg=HIGHLIGHT,
            activebackground="#c73652",
            activeforeground="white",
            bd=0, padx=32, pady=10,
            cursor="hand2",
            state="disabled",
            command=self._start_convert
        )
        self.convert_btn.pack(pady=(16, 0))

        # Footer
        tk.Label(self.root, text="基于 NumPy + SciPy 构建",
                 font=("微软雅黑", 7), fg="#3a4a6b", bg=BG).pack(side="bottom", pady=8)

    def _bind_drop(self):
        """尝试启用拖拽（需要 tkinterdnd2）"""
        try:
            from tkinterdnd2 import DND_FILES
            self.root.drop_target_register(DND_FILES)
            self.root.dnd_bind("<<Drop>>", self._on_drop)
            self.drop_label.config(text="📂  点击选择 .npz 文件\n或将文件拖拽到此处")
        except Exception:
            self.drop_label.config(text="📂  点击选择 .npz 文件")

    def _on_drop(self, event):
        path = event.data.strip().strip("{}")
        if path.lower().endswith(".npz"):
            self._set_input(path)
        else:
            messagebox.showerror("格式错误", "请拖入 .npz 文件")

    def _pick_input(self):
        path = filedialog.askopenfilename(
            title="选择 .npz 文件",
            filetypes=[("NumPy NPZ", "*.npz"), ("所有文件", "*.*")]
        )
        if path:
            self._set_input(path)

    def _set_input(self, path):
        self.input_path.set(path)
        out = os.path.splitext(path)[0] + ".mat"
        self.output_path.set(out)
        self.drop_label.config(text="✅  " + os.path.basename(path))
        self.drop_frame.config(highlightbackground="#e94560")
        self.convert_btn.config(state="normal")
        self.status_text.set("已选择文件，点击开始转换")
        self.progress_var.set(0)

    def _pick_output(self):
        path = filedialog.asksaveasfilename(
            title="保存 .mat 文件",
            defaultextension=".mat",
            filetypes=[("MATLAB MAT", "*.mat")]
        )
        if path:
            self.output_path.set(path)

    def _start_convert(self):
        self.convert_btn.config(state="disabled")
        self.status_text.set("转换中...")
        self.progress_var.set(10)
        threading.Thread(target=self._convert, daemon=True).start()

    def _convert(self):
        try:
            inp = self.input_path.get()
            out = self.output_path.get()

            self.root.after(0, self.progress_var.set, 30)
            data = np.load(inp, allow_pickle=True)
            keys = list(data.files)

            self.root.after(0, self.progress_var.set, 60)
            mat_dict = {}
            for k in keys:
                arr = data[k]
                # MATLAB 变量名只能字母/数字/下划线开头
                safe_k = k if k[0].isalpha() or k[0] == "_" else "var_" + k
                safe_k = "".join(c if c.isalnum() or c == "_" else "_" for c in safe_k)
                mat_dict[safe_k] = arr

            self.root.after(0, self.progress_var.set, 85)
            savemat(out, mat_dict)

            self.root.after(0, self.progress_var.set, 100)
            summary = f"成功！共转换 {len(keys)} 个数组"
            keys_str = ", ".join(keys[:5]) + ("..." if len(keys) > 5 else "")
            self.root.after(0, self._on_success, summary, keys_str)

        except Exception as e:
            self.root.after(0, self._on_error, str(e))

    def _on_success(self, summary, keys_str):
        self.status_text.set(f"✅ {summary}  [{keys_str}]")
        self.convert_btn.config(state="normal")
        messagebox.showinfo("转换完成", f"{summary}\n变量: {keys_str}\n\n已保存到:\n{self.output_path.get()}")

    def _on_error(self, err):
        self.status_text.set(f"❌ 错误: {err}")
        self.progress_var.set(0)
        self.convert_btn.config(state="normal")
        messagebox.showerror("转换失败", err)


if __name__ == "__main__":
    try:
        from tkinterdnd2 import TkinterDnD
        root = TkinterDnD.Tk()
    except ImportError:
        root = tk.Tk()
    app = NPZ2MATApp(root)
    root.mainloop()