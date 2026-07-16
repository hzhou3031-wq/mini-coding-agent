"""context_manager.py —— 上下文压缩。对应 Q5(怎么压)/Q6(三层触发)/Q7(压过头咋办)。"""

# ⭐ 三条警戒线 = 你的设计决定(面试会问"阈值怎么定")。demo 故意设小好触发。
TRIM_SINGLE = 200   # 第一层:单条工具结果超此长度就裁剪
SOFT_LIMIT  = 800   # 第二层:总量超此就摘要老历史
HARD_LIMIT  = 1500  # 第三层:逼近上限就全局重构

def est(text):                     # 粗略估 token(真实项目用 tiktoken)
    return len(text) // 2
def total(history):
    return sum(est(m["content"]) for m in history)

class ContextManager:
    def __init__(self, llm):
        self.llm = llm
        self.stats = {"trim": 0, "summary": 0, "rebuild": 0}   # Q7 可观测:压了几次

    def layer1_trim(self, text):                # 第一层:裁剪过长单条(最便宜)
        if est(text) <= TRIM_SINGLE: return text
        self.stats["trim"] += 1
        k = TRIM_SINGLE
        return text[:k] + "\n...[裁剪]...\n" + text[-k:]

    def layer2_summarize(self, history):        # 第二层:摘要老历史(中等)
        if total(history) <= SOFT_LIMIT or len(history) <= 3: return history
        self.stats["summary"] += 1
        task, old, recent = history[0], history[1:-2], history[-2:]   # task[0]保护,永不压
        summ = self._summarize("\n".join(m["content"] for m in old))
        return [task, {"role": "system", "content": "【早期摘要】" + summ}] + recent

    def layer3_rebuild(self, history):          # 第三层:全局重构(最狠)
        if total(history) <= HARD_LIMIT: return history
        self.stats["rebuild"] += 1
        task = history[0]
        summ = self._summarize("\n".join(m["content"] for m in history[1:]))
        return [task, {"role": "system", "content": "【任务级摘要】" + summ}]

    def _summarize(self, text):                 # 真模型才会摘要;mock 下走兜底截断
        try:
            out = self.llm.chat([{"role": "user", "content": "压成要点:\n" + text}])
            if out.strip().startswith("{"): raise ValueError
            return out
        except Exception:
            return text[:200] + " ...[摘要兜底截断]"

    def maybe_compress(self, history):          # 每轮结束调:逐层判断
        history = self.layer2_summarize(history)
        return self.layer3_rebuild(history)