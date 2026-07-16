"""tools.py —— 工具系统。对应 Q9(工具流程)、Q15(授权/最小权限)。"""
import os, subprocess

# ---- 工具的具体实现(真正干活、有副作用的部分)----
def list_dir(path="."):
    try:
        return "目录内容:\n" + "\n".join(os.listdir(path))
    except Exception as e:
        return f"[错误] {e}"

def read_file(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"[错误] {e}"

def write_file(path, content):
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"[成功] 已写入 {path}({len(content)} 字符)"
    except Exception as e:
        return f"[错误] {e}"

def search_kb(query, k=3):
    """RAG 检索工具(Q9:检索也是一种能力)。首次调用时灌入内置文档。"""
    from rag import GLOBAL_KB as kb
    if not kb.chunks:
        kb.add_document("报销", "# 报销制度\n【差旅】出差餐补每天150元,住宿上限每晚500元。",
                        source="hr/报销2025", version=2025)
        kb.add_document("请假", "# 请假制度\n【年假】满一年5天,满三年10天。",
                        source="hr/请假", version=1)
    hits = kb.search(query, k=k)
    if not hits:
        return "知识库无相关内容。"
    return "检索到:\n" + "\n".join(f"[来源:{c['source']}] {c['text']}" for _, c in hits)
# ---- 工具注册表:名字 -> {函数, 描述} ----
TOOLS = {
    "list_dir":   {"func": list_dir,   "desc": "列出目录下的文件。参数: path"},
    "read_file":  {"func": read_file,  "desc": "读取文本文件。参数: path"},
    "write_file": {"func": write_file, "desc": "写入文件(覆盖)。参数: path, content"},
    "search_kb": {"func": search_kb, "desc": "在公司知识库检索资料(RAG)。参数: query"},
}

def render_tools_description(allowed=None):
    """把工具列表渲染成文字注入 prompt(Q3 的'工具定义')。allowed=只暴露部分工具(最小权限)。"""
    names = allowed if allowed is not None else list(TOOLS.keys())
    return "\n".join(f"- {n}: {TOOLS[n]['desc']}" for n in names)

def execute_tool(name, args, allowed=None):
    """真正执行工具(Q9 第3步),带授权检查(Q15 最小权限)。"""
    if allowed is not None and name not in allowed:
        return f"[拒绝] 无权调用 {name}"
    if name not in TOOLS:
        return f"[错误] 不存在的工具: {name}"
    try:
        return TOOLS[name]["func"](**args)
    except TypeError as e:
        return f"[错误] 参数不对: {e}"