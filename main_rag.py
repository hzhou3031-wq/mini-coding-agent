from agent import Agent
from llm import MockRagLLM

if __name__ == "__main__":
    agent = Agent(MockRagLLM(), max_steps=6)
    ans = agent.run("公司出差餐补是多少?先查知识库,回答时注明来源")
    print("\n最终答案:", ans)