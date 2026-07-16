from llm import MockLLM, build_messages

m = MockLLM()
msgs = build_messages("规则", "list_dir: 列目录", [{"role": "user", "content": "任务:统计.py文件"}])
print("发给模型的第一条:", msgs[0]["content"][:20], "...")
print("模型返回:", m.chat(msgs))