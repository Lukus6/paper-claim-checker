# 论文结论核查 Paper Claim Checker

AI 总结完论文，这句结论你敢直接引用吗？

输入一条结论 + 论文原文，工具回原文找证据，给四分类判定：**支持 / 部分支持 / 对不上 / 证据不足**，并逐字引用证据句、给出检查链。拿不准就弃判转人工，不硬编。判定全在本地跑，零依赖，不调用大模型，不上传文本。

## English summary

Paper Claim Checker verifies whether a claim (e.g. from an AI-generated paper summary) is actually supported by the source text you provide. It retrieves evidence sentences with a dual route (BM25 ranking + weighted concept coverage), then applies deterministic hard checks — number/unit normalization, number–anchor binding (catches table row mix-ups), negation binding, condition, comparison-direction and scope checks — and returns one of four verdicts (supported / partially supported / contradicted / insufficient evidence), abstaining to a human when unsure. Everything runs locally with zero dependencies and no LLM calls. Honest numbers: 38/40 on an adversarial development set (tuned on it, not a generalization claim), about 62–65% on sealed held-out sets; scope exaggeration is the biggest known miss. Real users so far: 0.

## 解决什么问题

读论文、用 AI 总结论文时，最费时间的是核对：这句结论到底是不是原文说的，数字有没有串行（93.2 是 v1.1 的分却安到 v2.0 头上）、单位有没有偷换、条件有没有变、范围有没有说满。本工具做引用前最后一道硬核查关：Agent 负责检索、阅读、归纳，它负责拦错，人只做判断。它不是终审。

## 机制

1. **双路证据召回**：BM25 相关度排序 + 加权概念覆盖（数字/实体权重最高）互相印证，证据句带分数和命中词展示。
2. **结论拆解**：数字与单位、指标锚点、否定、范围词、条件逐项拆开核。
3. **规则硬核查**：数字归一（billion/亿、分数、倍数）+ 数字-锚点绑定防表格串行；否定实体就近绑定；条件核查；比较方向核查；范围夸大检测。
4. **弃判**：低覆盖/出处缺失 → 证据不足转人工；严格度阈值可调。输出「为什么这么判」检查链和失败归因（幻觉 / 引用缺失 / 证据不足 / 工具失败）。

为什么不用大模型直接判：大模型判大模型是同源错误，还不可复现；数字、否定、条件这类硬项规则更稳、更便宜、能本地跑。语义判定是下一步，硬项继续由规则管。

JS 与 Python 双实现，判定逐条一致。

## 怎么跑

```bash
# 单条核查
python3 checker_v3.py --claim "BERT-large在GLUE上得分82.1" --source "BERT-large achieves 82.1 on GLUE."

# 跑公开评测集
python3 checker_v3.py --eval eval/eval_adversarial_v2.json

# 本地 HTTP API（只绑 127.0.0.1）
python3 servers/api_server.py 8765
curl -s localhost:8765/health

# MCP server（stdio，工具 check_claim）
python3 servers/mcp_server.py
```

## 评测口径（分层报，不混）

- 对抗开发集 38/40（边测边改，**不当泛化成绩**）；回归集 38/40；旧留出 17/20。以上三集随仓库公开，可复现。
- 密封留出集三轮 15/24、15/24、13/20，真实泛化约 **62–65%**。密封集原题不公开，防污染评测。
- 短板：隐含语义矛盾抓不到；范围夸大是最大漏检面（反事实测试改范围只拦下约 63%，改数字拦下 100%）。
- 真实用户：**0**。下一步找真读论文的人陪跑验证，打开/收藏不算用过。

## 局限

- 隐含反义、靠语义推的矛盾，规则法抓不到，必须靠模型语义层补。
- 概念词典是人工通用学术词表，冷门领域覆盖差；同义改写太远会漏证据、误弃判。
- 置信度是覆盖率分档，未做完整概率校准（已实算：中档真实判对率约 65–77%，偏虚高）。
- 只核所给原文，不检索外部文献；原文给错，判定跟着错。

## 下一步

真用户陪跑 → 向量召回（多语言模型，英文小模型治不了中文已实测）→ 模型语义判定 + 规则硬核查 → 评测扩容、密封集独立维护 → 范围夸大专项修复。

## 文件

- `checker_v3.py` / `checker_v3.js`：判定引擎双实现，零依赖
- `eval/`：公开评测集（开发/回归/旧留出）
- `servers/api_server.py`：本地 HTTP API
- `servers/mcp_server.py`：MCP server（stdio）

## 许可

MIT
