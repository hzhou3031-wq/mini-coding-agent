"""rag.py —— 最小 RAG 知识库。对应 Q16-Q22。"""
import re, math, hashlib

def clean_text(text):                       # Q17 去噪:去空行/过短行
    return "\n".join(l.strip() for l in text.splitlines() if len(l.strip()) >= 2)

def content_hash(text):                     # Q20/Q22 内容指纹:变更检测 + 去重
    return hashlib.md5(text.encode("utf-8")).hexdigest()

def chunk_text(text, max_len=120):          # Q19 切块 + 记录所属章节(轻量知识抽取)
    chunks, section, buf = [], "", ""
    for line in text.splitlines():
        if line.startswith("#") or (line.startswith("【") and line.endswith("】")):
            section = line.strip("# 【】"); continue
        if len(buf) + len(line) > max_len and buf:
            chunks.append((section, buf.strip())); buf = ""
        buf += line + " "
    if buf.strip(): chunks.append((section, buf.strip()))
    return chunks

def tokenize(text):                         # 分词:英文按词,中文单字+二字组合
    text = text.lower()
    toks = re.findall(r"[a-z0-9]+", text)
    cjk = re.findall(r"[\u4e00-\u9fff]", text)
    return toks + cjk + [cjk[i] + cjk[i+1] for i in range(len(cjk)-1)]

class KnowledgeBase:
    def __init__(self):
        self.chunks = []        # 每条带稳定ID+元数据(Q22前提)
        self.doc_hashes = {}    # doc_id -> hash(Q20变更检测)
        self._idf = {}

    def add_document(self, doc_id, text, source="unknown", version=1):   # Q16入库 / Q20增量
        text = clean_text(text)
        h = content_hash(text)
        if self.doc_hashes.get(doc_id) == h:
            return f"[跳过] {doc_id} 无变化"
        existed = doc_id in self.doc_hashes
        self.chunks = [c for c in self.chunks if c["doc_id"] != doc_id]   # 改:先删旧块
        seen, added = set(), 0
        for i, (section, ctext) in enumerate(chunk_text(text)):
            ch = content_hash(ctext)
            if ch in seen: continue          # Q17块内去重
            seen.add(ch)
            self.chunks.append({"chunk_id": f"{doc_id}#{i}", "doc_id": doc_id,
                                "source": source, "version": version,
                                "section": section, "text": ctext,
                                "tokens": tokenize(section + " " + ctext)})
            added += 1
        self.doc_hashes[doc_id] = h
        self._build_idf()
        return f"[{'更新' if existed else '新增'}] {doc_id}:入库 {added} 块 (v{version})"

    def delete_document(self, doc_id):        # Q22 错误文档下线
        before = len(self.chunks)
        self.chunks = [c for c in self.chunks if c["doc_id"] != doc_id]
        self.doc_hashes.pop(doc_id, None); self._build_idf()
        return f"[下线] {doc_id},删 {before - len(self.chunks)} 块"

    def _build_idf(self):
        n = len(self.chunks); df = {}
        for c in self.chunks:
            for t in set(c["tokens"]): df[t] = df.get(t, 0) + 1
        self._idf = {t: math.log((n+1)/(d+1)) + 1 for t, d in df.items()}

    def _vec(self, tokens):
        tf = {}
        for t in tokens: tf[t] = tf.get(t, 0) + 1
        return {t: tf[t]/len(tokens) * self._idf.get(t, 0) for t in tf}

    @staticmethod
    def _cos(a, b):
        common = set(a) & set(b)
        dot = sum(a[t]*b[t] for t in common)
        na = math.sqrt(sum(v*v for v in a.values())); nb = math.sqrt(sum(v*v for v in b.values()))
        return dot/(na*nb) if na and nb else 0.0

    def search(self, query, k=3):             # Q21 冲突:相似度接近时新版本优先
        if not self.chunks: return []
        qv = self._vec(tokenize(query))
        scored = [(self._cos(qv, self._vec(c["tokens"])), c) for c in self.chunks]
        scored.sort(key=lambda x: (round(x[0], 4), x[1]["version"]), reverse=True)
        return [(round(s, 3), c) for s, c in scored[:k] if s > 0]

GLOBAL_KB = KnowledgeBase()