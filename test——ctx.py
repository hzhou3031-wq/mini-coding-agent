from context_manager import ContextManager, total
from llm import MockLLM

ctx = ContextManager(MockLLM())

# 第一层:裁剪一条超长结果
print("第一层裁剪演示:", ctx.layer1_trim("x" * 1000)[:40], "...")

# 造一堆假历史,把桌子撑爆,触发第二/三层
history = [{"role": "user", "content": "任务:做一个大项目"}]
for i in range(20):
    history.append({"role": "assistant", "content": f"第{i}轮想法" * 20})
    history.append({"role": "user", "content": f"第{i}轮工具结果" * 20})

print("压缩前:条数", len(history), "估算token", total(history))
history = ctx.maybe_compress(history)
print("压缩后:条数", len(history), "估算token", total(history))
print("压缩统计:", ctx.stats)
print("任务(第0条)还在吗:", history[0]["content"])