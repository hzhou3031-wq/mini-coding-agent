from rag import GLOBAL_KB as kb

DOC_2023 = "# 报销制度2023\n【差旅】出差餐补每天100元,住宿上限每晚400元。"
DOC_2025 = "# 报销制度2025最新\n【差旅】出差餐补每天150元,住宿上限每晚500元。"
DOC_LEAVE = "# 请假制度\n【年假】满一年5天,满三年10天。"

print("== 入库(Q16/17) ==")
print(kb.add_document("报销", DOC_2023, source="hr/报销2023", version=2023))
print(kb.add_document("请假", DOC_LEAVE, source="hr/请假", version=1))

print("\n== 检索 ==")
for s, c in kb.search("出差餐补多少"):
    print(f"  [{s}|{c['source']}] {c['text']}")

print("\n== 增量更新(Q20) ==")
print(kb.add_document("报销", DOC_2023, source="hr/报销2023", version=2023))   # 无变化→跳过
print(kb.add_document("报销", DOC_2025, source="hr/报销2025", version=2025))   # 变了→更新

print("\n== 冲突处理(Q21:新版优先) ==")
kb.add_document("报销旧", DOC_2023, source="hr/报销2023", version=2023)
for s, c in kb.search("住宿上限多少"):
    print(f"  [{s}|v{c['version']}|{c['source']}] {c['text']}")

print("\n== 错误下线(Q22) ==")
print(kb.delete_document("报销旧"))