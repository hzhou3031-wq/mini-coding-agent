"""llm.py —— 大模型封装层。对应面试 Q3:一整段 prompt 由哪些部分组成。"""
import os, json

# System Prompt:规定 Agent 行为 + 要求它只输出 JSON(必须注入)
SYSTEM_PROMPT = """你是一个编程助手 Agent,通过调用工具完成任务。
每次只输出一个 JSON,格式二选一:
1) 调工具: {"thought":"想法","tool":"工具名","args":{...}}
2) 完成:   {"thought":"想法","tool":"finish","args":{"answer":"最终回答"}}
只能用下面列出的工具。"""

def build_messages(system_prompt, tools_desc, history):
    """拼装真正发给模型的内容:静态(system+工具定义) + 动态(history)。"""
    system = system_prompt + "\n\n# 可用工具\n" + tools_desc
    return [{"role": "system", "content": system}] + history


class MockLLM:
    """离线假模型:按脚本走一遍,让你没 key 也能看循环转起来。
    演示任务:统计当前目录 .py 文件数,写进 summary.txt。"""
    def __init__(self):
        self.step = 0

    def chat(self, messages):
        last = messages[-1]["content"]
        self.step += 1
        if self.step == 1:
            return json.dumps({"thought": "先看看目录里有什么", "tool": "list_dir",
                               "args": {"path": "."}}, ensure_ascii=False)
        if self.step == 2:
            n = last.count(".py")
            return json.dumps({"thought": "统计并写文件", "tool": "write_file",
                               "args": {"path": "summary.txt", "content": f"共有 {n} 个 .py 文件"}},
                              ensure_ascii=False)
        return json.dumps({"thought": "完成", "tool": "finish",
                           "args": {"answer": "已统计并写入 summary.txt"}}, ensure_ascii=False)

class MockRagLLM:
    """RAG 演示:先查知识库,再基于检索结果回答并注明来源。"""
    def __init__(self):
        self.step = 0
    def chat(self, messages):
        last = messages[-1]["content"]
        self.step += 1
        if self.step == 1:
            return json.dumps({"thought": "先查知识库", "tool": "search_kb",
                               "args": {"query": "出差餐补"}}, ensure_ascii=False)
        return json.dumps({"thought": "根据检索结果回答", "tool": "finish",
                           "args": {"answer": "根据知识库:出差餐补每天150元(来源 hr/报销2025)。"}},
                          ensure_ascii=False)
class OpenAILLM:
    """真模型(以后接 DeepSeek/OpenAI 用)。接口和 MockLLM 一样,随时替换。"""
    def __init__(self, model=None, base_url=None):
        self.model = model or os.environ.get("LLM_MODEL", "deepseek-chat")
        self.base_url = base_url or os.environ.get("LLM_BASE_URL", "https://api.deepseek.com")

    def chat(self, messages):
        from openai import OpenAI
        client = OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=self.base_url)
        resp = client.chat.completions.create(model=self.model, messages=messages, temperature=0)
        return resp.choices[0].message.content