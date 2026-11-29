# 文档分析 skill（doc-analysis）

![ci](https://github.com/<you>/doc-analysis/actions/workflows/ci.yml/badge.svg)

一个让「分析文档」不再等于「逐段复述」的 agent skill：先建结构地图，再取证据，最后才写判断，每条判断都能回溯到具体位置。

适用于 DeepSeek Harness（DSH），同一份 `SKILL.md` 也能装进 Claude Code 的 skills 目录（需替换工具名，见「兼容性」）。

## 它解决什么

默认状态下让模型「分析这份报告」，得到的是分段摘要 + 读后感。这个 skill 把分析限定为四件事：**定位、证据、判断、不确定性**，并用脚本和清单强制执行：

1. **先建地图再读正文** — `scripts/doc_map.py` 直接读 .docx/.pptx 结构，抽标题、层级、每节字数、表格图片数，并报告可疑项：目录域（段落里没有文字）、不依赖 Word 样式的标题、比正文只大 1–1.5pt 的「疑似标题」、封面未填的下划线、超长段、内嵌图片。
2. **每条主张必须能回溯** — 证据表强制写「主张 / 证据（≤30 字）/ 定位（段号·§·表行）/ 强度（实证·论断·断言）」，禁止没有定位的评价。
3. **证据不够就说不够** — 不确定性分级：已核实 / 依原文可推 / 待外部验证。
4. **不评文风** — 反模式清单明确禁止「本文首先……其次……最后……」和「语言优美、逻辑严密」这类空转。

## 工作流

```
定档位 → 建地图 → 取证据 → 证据表 → 写判断 → 选模版
```

- **档位**：L1 速读（只给地图 + 3 条结论）/ L2 结构分析（默认）/ L3 批判评审（按严重度出评审意见）
- **透镜**：学术论文、政策理论文章、技术报告、商业报告、合同规范、课件讲义，各有「看什么 / 红旗 / 输出重点」
- **模版**：分析备忘、评审意见、读书报告、多文档对比矩阵、证据表

## 安装

### DeepSeek Harness

```bash
git clone https://github.com/<you>/doc-analysis.git
# 用户级（所有项目可用）
cp -r doc-analysis ~/.dsh/skills/
# 或项目级
cp -r doc-analysis <project>/.dsh/skills/
```

Windows 对应 `%USERPROFILE%\.dsh\skills\`。DSH 会热加载，写入即生效，无需重启。

### 依赖

Python 3.9+，以及按需安装的解析库：

```bash
pip install python-docx python-pptx openpyxl
```

`doc_map.py` 只依赖标准库 + 上述包；缺哪个包会给出提示而不是崩溃。

## 使用

直接说「分析一下这份报告」并附文件即可自动触发，也可以显式点名：

```
用 doc-analysis 分析这个 docx，我要能回溯到段落的结论
用 doc-analysis 评审这份方案，按 Blocking / Non-blocking 给意见
速读这份 80 页的 PDF，只告诉我它想证明什么、证据够不够
```

脚本也可以单独用：

```bash
python scripts/doc_map.py 报告.docx          # 结构地图
python scripts/doc_map.py 报告.docx --json   # 机器可读
python scripts/doc_extract.py 报告.docx --from 12 --to 20
python scripts/doc_extract.py 报告.docx --find 营收 --context 2
python scripts/doc_extract.py 报告.docx --tables
```

## 示例输出

见 [EXAMPLE-output.md](EXAMPLE-output.md)：对一篇 2413 字理论文章做的 L2 分析。它抓出的是这类问题——作者自称「最本质的特征」却与其余四点并列、五个「超越」只有修辞对比没有对照证据、数据密度最高的一段回答的是「成就」而不是小标题的「机制」。

## 测试

```bash
pip install -r requirements.txt
python tests/smoke_test.py
```

冒烟测试现场造一份「标题没套用 Word 样式」的中文 docx，断言结构、正文字号、表格数、低置信告警和 `--max-headings` 截断都正常。CI 在 GitHub Actions 上跑同一条命令。

## 兼容性

- **DSH**：原生支持，`SKILL.md` + `references/` + `scripts/` 就是完整形态。
- **Claude Code**：目录结构与 `.claude/skills/<name>/SKILL.md` 一致，frontmatter 只用了 `name` 和 `description`，可直接复制。差异在于正文引用的工具（`office_render`、`office_convert`）是 DSH 的能力，换环境时把「看 PDF 用 office_render 转图」替换成对应平台的做法即可。
- **其他 agent**：任何能读 markdown 指令、能跑 python 的宿主都能用，把 `SKILL.md` 当成系统提示的一部分即可。

## 设计取舍

- **只用标准库 + 三个解析包**，不引入 LLM SDK：脚本负责结构，判断交给模型。
- **标题识别用五个依据投票**（样式名、大纲级别、编号正则、字号、加粗），因为现实中大量中文文档的标题根本没有套用 Word 样式——这是这类工具最常见的失效点。
- **宁可报可疑，不静默猜错**：低置信标题带 `?` 标记并在可疑项里点名，让模型自己决定要不要把它当标题。

## License

MIT
