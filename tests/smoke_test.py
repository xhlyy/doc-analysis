"""冒烟测试：造一份「没有套用 Word 样式」的中文 docx，确认结构能被识别。

跑法：python tests/smoke_test.py
"""

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))

import doc_map  # noqa: E402

from docx import Document  # noqa: E402
from docx.shared import Pt  # noqa: E402


def build(path):
    doc = Document()
    body = doc.styles["Normal"]
    body.font.size = Pt(10.5)

    def para(text, size, bold=False):
        p = doc.add_paragraph()
        run = p.add_run(text)
        run.font.size = Pt(size)
        run.bold = bold
        return p

    para("一份普通的中文报告", 22, bold=True)
    para("姓名：＿＿＿＿　学号：＿＿＿＿", 10.5)
    para("一、背景", 14, bold=True)
    para("这是一段正文，用来确定正文字号的基准值。" * 3, 10.5)
    para("二、方法", 14, bold=True)
    para("同样是一段正文，字数要足够参与加权统计。" * 3, 10.5)
    para("1．数据来源", 12)
    para("正文段落，说明数据来自内部系统。" * 2, 10.5)
    para("三、结论", 14, bold=True)
    para("结论段落。" * 4, 10.5)

    table = doc.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "指标"
    table.cell(0, 1).text = "数值"
    table.cell(1, 0).text = "营收"
    table.cell(1, 1).text = "100"

    doc.save(path)


def main():
    tmp = os.path.join(tempfile.mkdtemp(), "smoke.docx")
    build(tmp)
    m = doc_map.docx_map(tmp)

    titles = [s["title"] for s in m["sections"]]
    assert any("背景" in t for t in titles), titles
    assert any("结论" in t for t in titles), titles
    assert m["body_size"] is not None and 10 <= m["body_size"] <= 11, m["body_size"]
    assert m["tables"] == 1, m["tables"]
    assert m["sections"][0]["level"] == 1, m["sections"][0]
    assert any("样式" in w for w in m["warnings"]), m["warnings"]

    md = doc_map.render_md(m, max_headings=2)
    assert "未显示" in md, md

    print("ok: %d sections, body %.1fpt, %d table(s)" % (len(m["sections"]), m["body_size"], m["tables"]))
    os.remove(tmp)


if __name__ == "__main__":
    main()
