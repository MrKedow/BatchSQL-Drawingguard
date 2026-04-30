import os
import tkinter as tk
from tkinter import filedialog, messagebox
from sql_helper import init_db, check_existing, register_drawing
from datetime import datetime
import shutil

class DrawingGuardApp:
    def __init__(self, root):
        self.root = root
        root.title("图纸下发校验系统")
        root.geometry("500x400")
        self.source_dir = tk.StringVar()
        self.target_dir = tk.StringVar()

        # UI组件
        tk.Label(root, text="源图纸文件夹:").pack(pady=5)
        tk.Entry(root, textvariable=self.source_dir, width=50).pack()
        tk.Button(root, text="选择", command=self.select_source).pack()

        tk.Label(root, text="下发目标目录:").pack(pady=5)
        tk.Entry(root, textvariable=self.target_dir, width=50).pack()
        tk.Button(root, text="选择", command=self.select_target).pack()

        self.log_text = tk.Text(root, height=8, width=60)
        self.log_text.pack(pady=10)

        tk.Button(root, text="开始下发校验", command=self.start_release, bg="green", fg="white").pack(pady=5)

        # 初始化数据库
        init_db()
        self.log("系统就绪")

    def log(self, msg):
        self.log_text.insert(tk.END, f"{datetime.now().strftime('%H:%M:%S')}  {msg}\n")
        self.log_text.see(tk.END)
        self.root.update()

    def select_source(self):
        path = filedialog.askdirectory()
        if path:
            self.source_dir.set(path)

    def select_target(self):
        path = filedialog.askdirectory()
        if path:
            self.target_dir.set(path)

    def start_release(self):
        src = self.source_dir.get()
        dst = self.target_dir.get()
        if not src or not dst:
            messagebox.showerror("错误", "请选择源文件夹和目标文件夹")
            return

        error_count = 0
        for file in os.listdir(src):
            if not file.endswith(('.dwg', '.exb', '.dxf', '.pdf')):
                continue
            part = os.path.splitext(file)[0]
            src_path = os.path.join(src, file)
            result = check_existing(part, src_path)

            if result is False:
                self.log(f"  ❌ 版本冲突: {file} 已拦截")
                error_count += 1
            elif result is True:
                shutil.copy2(src_path, os.path.join(dst, file))
                register_drawing(part, os.path.join(dst, file))
                self.log(f"  ✅ 已下发: {file}")
            else:
                self.log(f"  ⏩ 跳过(未变更): {file}")

        if error_count == 0:
            messagebox.showinfo("完成", "所有图纸校验通过，无版本错误")
        else:
            messagebox.showwarning("警告", f"存在 {error_count} 个版本冲突，已拦截")

if __name__ == "__main__":
    root = tk.Tk()
    app = DrawingGuardApp(root)
    root.mainloop()