"""agent.py —— ReAct 主循环 + 上下文压缩。对应 Q9、Q12、Q5/Q6/Q7。"""
import json
from llm import SYSTEM_PROMPT, build_messages
from tools import render_tools_description, execute_tool
from context_manager import ContextManager          # ← 新增1

class Agent:
    def __init__(self, llm, allowed_tools=None, max_steps=10, verbose=True):
        self.llm = llm
        self.allowed_tools = allowed_tools
        self.max_steps = max_steps
        self.verbose = verbose
        self.history = []
        self.ctx = ContextManager(llm)               # ← 新增2:挂上上下文管理器

    def run(self, task):
        self.history.append({"role": "user", "content": f"任务:{task}"})
        tools_desc = render_tools_description(self.allowed_tools)

        for step in range(1, self.max_steps + 1):
            if self.verbose: print(f"\n===== 第 {step} 步 =====")
            messages = build_messages(SYSTEM_PROMPT, tools_desc, self.history)
            raw = self.llm.chat(messages)
            action = self._parse(raw)
            if action is None:
                self.history.append({"role": "user", "content": "输出不是合法JSON,请重发。"})
                continue

            thought, tool, args = action.get("thought", ""), action.get("tool"), action.get("args", {})
            if self.verbose: print(f"[想] {thought}")

            if tool == "finish":
                if self.verbose: print(f"[完成] {args.get('answer','')}\n压缩统计: {self.ctx.stats}")
                return args.get("answer", "")

            if self.verbose: print(f"[做] 调用 {tool} {args}")
            obs = execute_tool(tool, args, self.allowed_tools)
            obs = self.ctx.layer1_trim(obs)          # ← 新增3:第一层裁剪过长结果
            if self.verbose: print(f"[看] {obs[:100]}")

            self.history.append({"role": "assistant", "content": raw})
            self.history.append({"role": "user", "content": f"工具结果:\n{obs}"})
            self.history = self.ctx.maybe_compress(self.history)   # ← 新增4:每轮判断压缩

        return "未在最大步数内完成。"

    @staticmethod
    def _parse(raw):
        try:
            return json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
        except Exception:
            return None