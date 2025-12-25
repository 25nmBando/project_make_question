import platform
import clang.cindex

# macOS: libclang の絶対パスを指定
if platform.system() == 'Darwin':
    clang.cindex.Config.set_library_file(
        "/opt/homebrew/Cellar/llvm/21.1.5/lib/libclang.dylib"
    )


# ===== 改良版 AST 出力関数 =====
def dump_node(cursor, prefix="", is_last=True, depth=0):
    """
    見やすいツリー形式で AST を表示する。
    - spelling 表示
    - リテラル値表示（例: = 100）
    - 行番号表示（@12）
    - ファイル名は省略
    """

    kind = cursor.kind.name
    spelling = cursor.spelling or cursor.displayname or ""

    # --- リテラル値の表示 ---
    literal_value = ""
    if cursor.kind == clang.cindex.CursorKind.INTEGER_LITERAL:
        try:
            tokens = list(cursor.get_tokens())
            if tokens:
                literal_value = tokens[0].spelling
        except:
            pass

    # --- 行番号の取得（ファイル名は省略） ---
    line_info = ""
    if cursor.location and cursor.location.file:
        line_num = cursor.location.line
        if line_num:
            line_info = f" @line:{line_num}"

    # --- 表示用ラベル ---
    label = kind
    if spelling:
        label += f" ({spelling})"
    if literal_value:
        label += f" = {literal_value}"
    label += line_info

    connector = "└─ " if is_last else "├─ "
    line = (prefix + connector + label) if depth > 0 else label
    print(line)

    # --- 子ノード処理 ---
    children = list(cursor.get_children())
    for i, child in enumerate(children):
        child_is_last = (i == len(children) - 1)
        new_prefix = prefix + ("   " if is_last else "│  ")
        dump_node(child, new_prefix, child_is_last, depth + 1)

# libclang 設定
if platform.system() == 'Darwin':
    clang.cindex.Config.set_library_file(
        "/opt/homebrew/Cellar/llvm/21.1.5/lib/libclang.dylib"
    )

# ===== CファイルのAST解析（コンパイルチェック用） =====
def parse_c_file_for_check(file_path: str) -> clang.cindex.TranslationUnit | None:
    try:
        index = clang.cindex.Index.create()
        tu = index.parse(
            file_path,
            args=[
                "-std=c11",
                "-isysroot/Applications/Xcode.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk",
            ],
        )
        return tu
    except Exception as e:
        print(f"AST parse error (check): {e}")
        return None
# ===== CファイルのAST解析（表示用） =====
def parse_c_file_for_view(file_path: str) -> clang.cindex.TranslationUnit | None:
    try:
        index = clang.cindex.Index.create()
        tu = index.parse(
            file_path,
            args=[
                "-std=c11",
                "-fsyntax-only",
                "-nostdinc",
            ],
        )
        return tu
    except Exception as e:
        print(f"AST parse error (view): {e}")
        return None
