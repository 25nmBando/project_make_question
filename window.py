from tkinter import *
from tkinter import ttk, filedialog
import os
import make_AST

# ===== ウィンドウ設定 =====
root = Tk()
root.title("C AST Viewer")
root.geometry("900x600")

# ===== 状態 =====
c_files = []
current_index = 0
current_dir = ""

# ===== UI =====
top = ttk.Frame(root)
top.pack(fill=X, padx=10, pady=5)

path_label = ttk.Label(top, text="フォルダ未選択")
path_label.pack(side=LEFT)

btn_frame = ttk.Frame(top)
btn_frame.pack(side=RIGHT)

status_label = ttk.Label(root, text="", font=("Menlo", 11, "bold"))
status_label.pack(anchor="w", padx=10)

text = Text(root, wrap="none", font=("Menlo", 11))
text.pack(fill=BOTH, expand=True, padx=10, pady=5)


# ===== 表示更新 =====
def show_current_file():
    global current_index

    if not c_files:
        return

    file_path = os.path.join(current_dir, c_files[current_index])
    path_label.config(text=file_path)

    # --- ソース表示 ---
    text.delete("1.0", END)
    with open(file_path, "r", encoding="utf-8") as f:
        text.insert(END, f.read())

    # ===== コンパイルチェック=====
    tu_check = make_AST.parse_c_file_for_check(file_path)

    compile_ok = True
    if tu_check is None:
        compile_ok = False
    else:
        for diag in tu_check.diagnostics:
            if diag.severity >= make_AST.clang.cindex.Diagnostic.Error:
                compile_ok = False
                print(diag)

    if compile_ok:
        status_label.config(text="✅ コンパイル可能", foreground="green")
    else:
        status_label.config(text="❌ コンパイルエラーあり", foreground="red")

    # ===== AST表示（.cの中身のみ） =====
    tu_view = make_AST.parse_c_file_for_view(file_path)
    if tu_view:
        make_AST.dump_node(tu_view.cursor)

# ===== フォルダ選択 =====
def select_folder():
    global c_files, current_index, current_dir

    directory = filedialog.askdirectory(title="Cファイルのあるフォルダを選択")
    if not directory:
        return

    current_dir = directory
    c_files = sorted(f for f in os.listdir(directory) if f.endswith(".c"))
    current_index = 0

    show_current_file()

# ===== 矢印操作 =====
def prev_file():
    global current_index
    if c_files:
        current_index = (current_index - 1) % len(c_files)
        show_current_file()

def next_file():
    global current_index
    if c_files:
        current_index = (current_index + 1) % len(c_files)
        show_current_file()

# ===== ボタン =====
ttk.Button(btn_frame, text="フォルダ選択", command=select_folder).pack(side=LEFT, padx=5)
ttk.Button(btn_frame, text="⬅️", command=prev_file).pack(side=LEFT)
ttk.Button(btn_frame, text="➡️", command=next_file).pack(side=LEFT)

root.mainloop()
