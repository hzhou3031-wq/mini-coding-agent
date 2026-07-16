"""main.py —— 入口,离线跑 mock。"""
from agent import Agent
from llm import MockLLM

if __name__ == "__main__":
    agent = Agent(MockLLM(), allowed_tools=None, max_steps=10)
    ans = agent.run("统计当前目录有多少个 .py 文件,写进 summary.txt")
    print("\n最终答案:", ans)