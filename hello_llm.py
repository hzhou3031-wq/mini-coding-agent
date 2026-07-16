import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()   # ← 关键:把 .env 里的变量读进来
load_dotenv()
key = os.environ["LLM_API_KEY"]
print("读到的key:", repr(key[:6]), "总长度:", len(key))
client = OpenAI(
    api_key=os.environ["LLM_API_KEY"],
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

resp = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "用一句话介绍你自己"}],
)
print(resp.choices[0].message.content)

