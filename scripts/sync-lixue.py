#!/usr/bin/env python3
"""Deterministic one-way compiler: 02-projects/books -> weathour.github.io/src/data/lixue/.

Zero-leak allowlist export preserving:
- Exact 12 active books (282 chapters, 3,372 framed Results, 32-item outlines,
  897 tasks, 3,372 bidirectional cross-reads, 335 thematic syntheses, 400 primary works,
  4 exact inline SVGs) + 2 frozen book stubs (untouched source).
- Unified 4-layer Tree+Web topology (Layer 0 Root -> Layer 1 哲学根基 ->
  Layer 2 已成诸学干支与跨支合论 -> Layer 3 往后留位五学部 & 八组专学起点) with
  typed edges (derive / concept / revise).
- 132 cross-book shared concept genealogies + 798 full terminology index.
- Structured 六书对读 (30 questions), 互证与改判 (12 paired transfer/breaking comparisons),
  五部合读 (32 questions), 附篇 1 独任与自由 (合1-合15), 学问归谁掌握 (合1-合11).
- Global reverse-dependency (backlinks) index & built-in zero-leak/zero-broken-ref audit.
"""

from __future__ import annotations

import ast
import collections
import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

BLOG_ROOT = Path(__file__).resolve().parents[1]
BOOKS_ROOT = Path("/home/weathour/space/02-projects/books")
OUT_DIR = BLOG_ROOT / "src/data/lixue"
PUBLIC_DATA_DIR = BLOG_ROOT / "public/lixue-data"

# ---------------------------------------------------------------------------
# 1. Canonical Book & Division Registry
# ---------------------------------------------------------------------------

ACTIVE_BOOKS: list[dict[str, Any]] = [
    {
        "slug": "roots-1",
        "code": "统",
        "roman": "Ⅰ",
        "title": "现实的自我规定",
        "subtitle": "根本哲学统论",
        "departmentId": "div-philosophy",
        "department": "哲学",
        "seriesId": "roots",
        "series": "根本哲学",
        "relPath": "哲学/根本哲学/Ⅰ　现实的自我规定",
        "question": "世界怎样造就有力量改变世界的人？",
        "status": "active",
        "layer": 1,
        "order": 1,
        "introChapters": 3,
    },
    {
        "slug": "roots-2",
        "code": "存",
        "roman": "Ⅱ",
        "title": "存在与概念",
        "subtitle": "根本哲学分论",
        "departmentId": "div-philosophy",
        "department": "哲学",
        "seriesId": "roots",
        "series": "根本哲学",
        "relPath": "哲学/根本哲学/Ⅱ　存在与概念",
        "question": "哪些变化是同一物的变化，概念何以必须发展？",
        "status": "active",
        "layer": 1,
        "order": 2,
        "introChapters": 3,
    },
    {
        "slug": "roots-3",
        "code": "主",
        "roman": "Ⅲ",
        "title": "主体的形成",
        "subtitle": "根本哲学分论",
        "departmentId": "div-philosophy",
        "department": "哲学",
        "seriesId": "roots",
        "series": "根本哲学",
        "relPath": "哲学/根本哲学/Ⅲ　主体的形成",
        "question": "人怎样凭从他人处取得的力量重议自己的目的？",
        "status": "active",
        "layer": 1,
        "order": 3,
        "introChapters": 3,
    },
    {
        "slug": "roots-4",
        "code": "真",
        "roman": "Ⅳ",
        "title": "认识与真理",
        "subtitle": "根本哲学分论",
        "departmentId": "div-philosophy",
        "department": "哲学",
        "seriesId": "roots",
        "series": "根本哲学",
        "relPath": "哲学/根本哲学/Ⅳ　认识与真理",
        "question": "何以得真，错误又怎样取得被纠正的条件？",
        "status": "active",
        "layer": 1,
        "order": 4,
        "introChapters": 3,
    },
    {
        "slug": "roots-5",
        "code": "社",
        "roman": "Ⅴ",
        "title": "社会的生产与人的自由",
        "subtitle": "根本哲学分论",
        "departmentId": "div-philosophy",
        "department": "哲学",
        "seriesId": "roots",
        "series": "根本哲学",
        "relPath": "哲学/根本哲学/Ⅴ　社会的生产与人的自由",
        "question": "人们怎样生产共同生活的关系，又怎样掌握它？",
        "status": "active",
        "layer": 1,
        "order": 5,
        "introChapters": 3,
    },
    {
        "slug": "roots-6",
        "code": "价",
        "roman": "Ⅵ",
        "title": "价值与自由",
        "subtitle": "根本哲学分论",
        "departmentId": "div-philosophy",
        "department": "哲学",
        "seriesId": "roots",
        "series": "根本哲学",
        "relPath": "哲学/根本哲学/Ⅵ　价值与自由",
        "question": "一个人凭什么要求别人分担一项共同的事业？",
        "status": "active",
        "layer": 1,
        "order": 6,
        "introChapters": 3,
    },
    {
        "slug": "practice-1",
        "code": "知",
        "roman": "Ⅰ",
        "title": "知识体系的建构与发展",
        "subtitle": "知识与实践",
        "departmentId": "div-creation",
        "department": "知识、技术与创造",
        "seriesId": "practice",
        "series": "知识与实践",
        "relPath": "知识、技术与创造/知识与实践/Ⅰ　知识体系的建构与发展",
        "question": "怎样把已有认识建成能推演新知、能重审自身的体系？",
        "status": "active",
        "layer": 2,
        "order": 7,
        "introChapters": 3,
    },
    {
        "slug": "practice-2",
        "code": "研",
        "roman": "Ⅱ",
        "title": "科学研究与工程建构",
        "subtitle": "知识与实践",
        "departmentId": "div-creation",
        "department": "知识、技术与创造",
        "seriesId": "practice",
        "series": "知识与实践",
        "relPath": "知识、技术与创造/知识与实践/Ⅱ　科学研究与工程建构",
        "question": "怎样识别真实关系，又怎样把所求的关系造成现实？",
        "status": "active",
        "layer": 2,
        "order": 8,
        "introChapters": 3,
    },
    {
        "slug": "practice-3",
        "code": "共",
        "roman": "Ⅲ",
        "title": "人与智能体的共同实践",
        "subtitle": "知识与实践",
        "departmentId": "div-creation",
        "department": "知识、技术与创造",
        "seriesId": "practice",
        "series": "知识与实践",
        "relPath": "知识、技术与创造/知识与实践/Ⅲ　人与智能体的共同实践",
        "question": "共同做成了什么，谁取得了本领，谁能重定目的？",
        "status": "active",
        "layer": 2,
        "order": 9,
        "introChapters": 3,
    },
    {
        "slug": "expr-5",
        "code": "表",
        "roman": "Ⅴ",
        "title": "表达的一般理论",
        "subtitle": "表达与传播一般原理",
        "departmentId": "div-culture",
        "department": "语言、文化与艺术",
        "seriesId": "expression",
        "series": "表达与传播",
        "relPath": "语言、文化与艺术/表达与传播/Ⅴ　表达的一般理论",
        "question": "人怎样在表达中形成思想和共同意志？作品如何教人判断，又让人改定判断的尺度？",
        "status": "active",
        "layer": 2,
        "order": 10,
        "introChapters": 3,
    },
    {
        "slug": "expr-1",
        "code": "中",
        "roman": "Ⅰ",
        "title": "中文表达",
        "subtitle": "表达与传播专论",
        "departmentId": "div-culture",
        "department": "语言、文化与艺术",
        "seriesId": "expression",
        "series": "表达与传播",
        "relPath": "语言、文化与艺术/表达与传播/Ⅰ　中文表达",
        "question": "人怎样取众人之言，成一家之言？",
        "status": "active",
        "layer": 2,
        "order": 11,
        "introChapters": 3,
    },
    {
        "slug": "expr-2",
        "code": "文",
        "roman": "Ⅱ",
        "title": "学术论文写作",
        "subtitle": "表达与传播专论",
        "departmentId": "div-culture",
        "department": "语言、文化与艺术",
        "seriesId": "expression",
        "series": "表达与传播",
        "relPath": "语言、文化与艺术/表达与传播/Ⅱ　学术论文写作",
        "question": "作者怎样合力写出值得内行力荐的一篇，凭它争取发表和接着研究的机会？",
        "status": "active",
        "layer": 2,
        "order": 12,
        "introChapters": 3,
    },
    {
        "slug": "expr-3",
        "code": "视",
        "roman": "Ⅲ",
        "title": "学术视觉呈现",
        "subtitle": "表达与传播专论",
        "departmentId": "div-culture",
        "department": "语言、文化与艺术",
        "seriesId": "expression",
        "series": "表达与传播",
        "relPath": "语言、文化与艺术/表达与传播/Ⅲ　学术视觉呈现",
        "question": "论文图表、三线表与学术 PPT 怎样做到既严格可核对、又具备成体系的学术高级感？",
        "status": "active",
        "layer": 2,
        "order": 13,
        "introChapters": 3,
    },
    {
        "slug": "expr-4",
        "code": "公",
        "roman": "Ⅳ",
        "title": "公共传播",
        "subtitle": "表达与传播专论",
        "departmentId": "div-culture",
        "department": "语言、文化与艺术",
        "seriesId": "expression",
        "series": "表达与传播",
        "relPath": "语言、文化与艺术/表达与传播/Ⅳ　公共传播",
        "question": "个人怎样在当代媒介与公共场域中先被看见，依不同目的赢得注意、传播、信任与长期影响力，并清醒权衡所要表达的内容？",
        "status": "active",
        "layer": 2,
        "order": 14,
        "introChapters": 3,
    },
]

FROZEN_BOOKS: list[dict[str, Any]] = []

BOOK_BY_CODE = {b["code"]: b for b in ACTIVE_BOOKS}
BOOK_BY_SLUG = {b["slug"]: b for b in ACTIVE_BOOKS + FROZEN_BOOKS}

RESULT_KIND_GROUPS: dict[str, tuple[str, str]] = {
    "立场": ("foundation", "立基"),
    "公理": ("foundation", "立基"),
    "定义": ("foundation", "立基"),
    "规定": ("foundation", "立基"),
    "辨析": ("foundation", "立基"),
    "原理": ("claim", "断定"),
    "命题": ("claim", "断定"),
    "定理": ("claim", "断定"),
    "引理": ("claim", "断定"),
    "推论": ("claim", "断定"),
    "推证": ("claim", "断定"),
    "主张": ("claim", "断定"),
    "论断": ("claim", "断定"),
    "假说": ("claim", "断定"),
    "假设": ("claim", "断定"),
    "原则": ("method", "施用"),
    "准则": ("method", "施用"),
    "判准": ("method", "施用"),
    "定式": ("method", "施用"),
    "方法": ("method", "施用"),
    "规范": ("method", "施用"),
    "惯例": ("method", "施用"),
    "禁则": ("prohibition", "禁戒"),
    "反例": ("prohibition", "反例"),
}

# Exact 4 geometric diagrams from the 12 active books translated faithfully to clean inline SVGs.
DIAGRAM_SVGS: dict[str, dict[str, str]] = {
    "practice-2:32": {
        "caption": "原形双细线在 1/2 像素采样下的光栅灰度对照（甲、乙两种渲染实现与理想值 1/2）。",
        "svg": """<svg viewBox="0 0 430 220" class="lx-svg-diagram" role="img" aria-label="双细线像素采样对照图">
  <style>
    .dg-lbl{font:13px var(--lx-sans,sans-serif);fill:currentColor;text-anchor:end;dominant-baseline:central}
    .dg-num{font:12.5px var(--lx-sans,sans-serif);text-anchor:middle;dominant-baseline:central;font-variant-numeric:tabular-nums}
    .dg-grid{stroke:currentColor;stroke-opacity:.38;stroke-width:1;fill:none}
    .dg-dark{fill:currentColor;fill-opacity:.82}
    .dg-inv{fill:var(--lx-paper,#fbfaf6)}
  </style>
  <text x="58" y="34" class="dg-lbl">原形</text>
  <rect x="115" y="18" width="80" height="32" fill="currentColor"/>
  <rect x="275" y="18" width="80" height="32" fill="currentColor"/>
  <g class="dg-grid">
    <line x1="75" y1="8" x2="75" y2="58"/><line x1="155" y1="8" x2="155" y2="58"/>
    <line x1="235" y1="8" x2="235" y2="58"/><line x1="315" y1="8" x2="315" y2="58"/>
    <line x1="395" y1="8" x2="395" y2="58"/>
  </g>
  <text x="58" y="92" class="dg-lbl">甲</text>
  <text x="58" y="138" class="dg-lbl">乙</text>
  <text x="58" y="184" class="dg-lbl">理想</text>
  <rect x="75" y="69" width="80" height="46" class="dg-dark"/><text x="115" y="92" class="dg-num dg-inv">119</text>
  <text x="195" y="92" class="dg-num" fill="currentColor">135</text>
  <rect x="235" y="69" width="80" height="46" class="dg-dark"/><text x="275" y="92" class="dg-num dg-inv">119</text>
  <text x="355" y="92" class="dg-num" fill="currentColor">135</text>
  <text x="115" y="138" class="dg-num" fill="currentColor">165</text>
  <rect x="155" y="115" width="80" height="46" class="dg-dark"/><text x="195" y="138" class="dg-num dg-inv">89</text>
  <text x="275" y="138" class="dg-num" fill="currentColor">165</text>
  <rect x="315" y="115" width="80" height="46" class="dg-dark"/><text x="355" y="138" class="dg-num dg-inv">89</text>
  <rect x="75" y="161" width="80" height="46" class="dg-dark"/><text x="115" y="184" class="dg-num dg-inv">1/2</text>
  <rect x="155" y="161" width="80" height="46" class="dg-dark"/><text x="195" y="184" class="dg-num dg-inv">1/2</text>
  <rect x="235" y="161" width="80" height="46" class="dg-dark"/><text x="275" y="184" class="dg-num dg-inv">1/2</text>
  <rect x="315" y="161" width="80" height="46" class="dg-dark"/><text x="355" y="184" class="dg-num dg-inv">1/2</text>
  <g class="dg-grid">
    <rect x="75" y="69" width="320" height="138"/>
    <line x1="155" y1="69" x2="155" y2="207"/><line x1="235" y1="69" x2="235" y2="207"/>
    <line x1="315" y1="69" x2="315" y2="207"/>
    <line x1="75" y1="115" x2="395" y2="115"/><line x1="75" y1="161" x2="395" y2="161"/>
  </g>
</svg>""",
    },
    "practice-3:27": {
        "caption": "一、二两样的相对瓣位相同。取第一样的内圈与第二样的外圈合成第三样，相对瓣位已变。",
        "svg": """<svg viewBox="0 0 460 156" class="lx-svg-diagram" role="img" aria-label="三瓣笺内外圈相对瓣位示意图">
  <defs>
    <path id="lx-petal-in" d="M 0,-4 C -11,-13 -7,-21 0,-27 C 7,-21 11,-13 0,-4 Z"/>
    <path id="lx-petal-out" d="M 0,-30 C -8,-22 -16,-21 -25,-25 C -16,-27 -8,-30 0,-43 C 8,-30 16,-27 25,-25 C 16,-21 8,-22 0,-30 Z"/>
  </defs>
  <style>
    .p-stroke{stroke:currentColor;stroke-width:1.1}
    .p-fill{fill:currentColor;fill-opacity:.84}
    .p-empty{fill:var(--lx-paper,#fbfaf6)}
    .p-cap{font:12.5px var(--lx-sans,sans-serif);fill:currentColor;text-anchor:middle}
  </style>
  <g transform="translate(82,66)">
    <use href="#lx-petal-in" class="p-stroke p-fill" transform="rotate(0)"/>
    <use href="#lx-petal-in" class="p-stroke p-empty" transform="rotate(120)"/>
    <use href="#lx-petal-in" class="p-stroke p-empty" transform="rotate(240)"/>
    <use href="#lx-petal-out" class="p-stroke p-empty" transform="rotate(0)"/>
    <use href="#lx-petal-out" class="p-stroke p-fill" transform="rotate(-120)"/>
    <use href="#lx-petal-out" class="p-stroke p-empty" transform="rotate(-240)"/>
    <circle cx="0" cy="0" r="2.5" fill="currentColor"/>
    <text x="0" y="64" class="p-cap">一　x=0, y=1</text>
  </g>
  <g transform="translate(230,66)">
    <use href="#lx-petal-in" class="p-stroke p-empty" transform="rotate(0)"/>
    <use href="#lx-petal-in" class="p-stroke p-fill" transform="rotate(120)"/>
    <use href="#lx-petal-in" class="p-stroke p-empty" transform="rotate(240)"/>
    <use href="#lx-petal-out" class="p-stroke p-fill" transform="rotate(0)"/>
    <use href="#lx-petal-out" class="p-stroke p-empty" transform="rotate(-120)"/>
    <use href="#lx-petal-out" class="p-stroke p-empty" transform="rotate(-240)"/>
    <circle cx="0" cy="0" r="2.5" fill="currentColor"/>
    <text x="0" y="64" class="p-cap">二　x=1, y=0</text>
  </g>
  <g transform="translate(378,66)">
    <use href="#lx-petal-in" class="p-stroke p-fill" transform="rotate(0)"/>
    <use href="#lx-petal-in" class="p-stroke p-empty" transform="rotate(120)"/>
    <use href="#lx-petal-in" class="p-stroke p-empty" transform="rotate(240)"/>
    <use href="#lx-petal-out" class="p-stroke p-fill" transform="rotate(0)"/>
    <use href="#lx-petal-out" class="p-stroke p-empty" transform="rotate(-120)"/>
    <use href="#lx-petal-out" class="p-stroke p-empty" transform="rotate(-240)"/>
    <circle cx="0" cy="0" r="2.5" fill="currentColor"/>
    <text x="0" y="64" class="p-cap">三　x=0, y=0</text>
  </g>
</svg>""",
    },
    "expr-2:25": {
        "caption": "甲、乙、丙三室样差闭路校验图：两段实测之和与直测相悖即可否证所设。",
        "svg": """<svg viewBox="0 0 460 124" class="lx-svg-diagram" role="img" aria-label="甲乙丙三室实测闭路图">
  <style>
    .r-box{fill:var(--lx-paper,#fbfaf6);stroke:currentColor;stroke-width:1.1}
    .r-title{font:600 14px var(--lx-serif,serif);fill:currentColor;text-anchor:middle;dominant-baseline:central}
    .r-lbl{font:12.5px var(--lx-sans,sans-serif);fill:currentColor;text-anchor:middle}
    .r-bg{fill:var(--lx-paper,#fbfaf6)}
    .r-line{stroke:currentColor;stroke-width:1.2;fill:none}
  </style>
  <rect x="26" y="24" width="54" height="28" rx="2" class="r-box"/><text x="53" y="38" class="r-title">甲室</text>
  <rect x="203" y="24" width="54" height="28" rx="2" class="r-box"/><text x="230" y="38" class="r-title">乙室</text>
  <rect x="380" y="24" width="54" height="28" rx="2" class="r-box"/><text x="407" y="38" class="r-title">丙室</text>
  <line x1="80" y1="38" x2="203" y2="38" class="r-line"/>
  <text x="141" y="24" class="r-lbl">红样实测 +2</text>
  <line x1="257" y1="38" x2="380" y2="38" class="r-line"/>
  <text x="318" y="24" class="r-lbl">白样实测 +3</text>
  <polyline points="53,52 53,76 407,76 407,52" class="r-line" stroke-dasharray="5 3"/>
  <rect x="172" y="66" width="116" height="20" class="r-bg"/>
  <text x="230" y="80" class="r-lbl">青样应得 +5</text>
  <polyline points="53,84 53,108 407,108 407,84" class="r-line"/>
  <rect x="128" y="98" width="204" height="20" class="r-bg"/>
  <text x="230" y="112" class="r-lbl">青样若得 +6，即与所设相悖</text>
</svg>""",
    },
    "expr-5:10": {
        "caption": "三组四点图：纵近看作两列，等距容许两读，横近看作两行。",
        "svg": """<svg viewBox="0 0 368 92" class="lx-svg-diagram" role="img" aria-label="三组四点视知觉图">
  <g fill="currentColor">
    <circle cx="36" cy="36" r="4.8"/><circle cx="76" cy="36" r="4.8"/>
    <circle cx="36" cy="52" r="4.8"/><circle cx="76" cy="52" r="4.8"/>
    <circle cx="164" cy="24" r="4.8"/><circle cx="204" cy="24" r="4.8"/>
    <circle cx="164" cy="64" r="4.8"/><circle cx="204" cy="64" r="4.8"/>
    <circle cx="292" cy="12" r="4.8"/><circle cx="332" cy="12" r="4.8"/>
    <circle cx="292" cy="76" r="4.8"/><circle cx="332" cy="76" r="4.8"/>
  </g>
</svg>""",
    },
}

# ---------------------------------------------------------------------------
# 2. Helpers: Chinese Numbers, TSV Reader, LaTeX Inline Converter
# ---------------------------------------------------------------------------


def ch_num(n: int) -> str:
    digits = "〇一二三四五六七八九"
    tens, ones = divmod(n, 10)
    return (
        "第"
        + (digits[tens] if tens > 1 else "")
        + ("十" if tens else "")
        + (digits[ones] if ones else "")
        + "章"
    )


def read_tsv(path: Path, expected_cols: int) -> list[list[str]]:
    out: list[list[str]] = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE), 1):
            if not row:
                continue
            cleaned = [c.strip() for c in row]
            if len(cleaned) != expected_cols:
                raise ValueError(f"{path}: line {i} expected {expected_cols} cols, got {len(cleaned)}")
            out.append(cleaned)
    return out


def parse_parts_from_bianyin(book_dir: Path) -> dict[int, str]:
    bi = (book_dir / "编校/排印/编印.py").read_text(encoding="utf-8")
    m = re.search(r"parts\s*=\s*(\{[^}]+\})", bi, re.S)
    if not m:
        raise ValueError(f"Missing parts dict in {book_dir}/编校/排印/编印.py")
    raw = ast.literal_eval(m.group(1))
    return {int(k): str(v) for k, v in raw.items()}


def normalize_katex_math(expr: str) -> str:
    """Normalize rare LaTeX-only print idioms so KaTeX renders 100% cleanly."""
    s = expr.strip()
    # KaTeX requires leading 0 before decimal in \raisebox{.46em}
    s = re.sub(r"\\raisebox\{\.(\d+em)\}", r"\\raisebox{0.\1}", s)
    # \mbox{$\displaystyle ...$} -> \displaystyle ...
    s = re.sub(r"\\mbox\{\$(.+?)\$\}", r"\1", s)
    # Remove print-only \vphantom{$\displaystyle\sum_j$}
    s = re.sub(r"\\vphantom\{\$[^$]*\$\}", "", s)
    return s


def protect_math(text: str) -> tuple[str, list[tuple[str, bool]]]:
    """Extract display (\\[...\\]) and inline ($...$, \\(...\\)) math into placeholders."""
    store: list[tuple[str, bool]] = []

    def sub_display(m: re.Match[str]) -> str:
        idx = len(store)
        store.append((normalize_katex_math(m.group(1)), True))
        return f"\x00MATH{idx}\x00"

    def sub_inline(m: re.Match[str]) -> str:
        idx = len(store)
        store.append((normalize_katex_math(m.group(1)), False))
        return f"\x00MATH{idx}\x00"

    t = re.sub(r"\\\[(.*?)\\\]", sub_display, text, flags=re.S)
    t = re.sub(r"\\\((.*?)\\\)", sub_inline, t, flags=re.S)
    # Careful $...$ matching (ignore escaped \$)
    t = re.sub(r"(?<!\\)\$(.+?)(?<!\\)\$", sub_inline, t, flags=re.S)
    return t, store


def restore_math_tokens(html_text: str, store: list[tuple[str, bool]], math_sink: list[dict[str, Any]], ctx: str) -> str:
    def repl(m: re.Match[str]) -> str:
        idx = int(m.group(1))
        expr, is_display = store[idx]
        math_sink.append({"expr": expr, "display": is_display, "ctx": ctx})
        esc = html.escape(expr, quote=True)
        if is_display:
            return f'<span class="lx-math-display" data-math="{esc}">$${html.escape(expr)}$$</span>'
        return f'<span class="lx-math-inline" data-math="{esc}">${html.escape(expr)}$</span>'

    return re.sub(r"\x00MATH(\d+)\x00", repl, html_text)


def extract_balanced_arg(s: str, start: int) -> tuple[str, int]:
    """Given s[start] == '{', return (inside_text, end_index_after_brace)."""
    assert start < len(s) and s[start] == "{", f"Expected '{{' at {start}: {s[start:start+20]!r}"
    depth = 0
    i = start
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s):
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return s[start + 1 : i], i + 1
        i += 1
    raise ValueError(f"Unclosed brace starting at {start}: {s[start:start+60]!r}")


def tex_inline_to_html(
    text: str,
    *,
    book_slug: str,
    book_code: str,
    chapter: int,
    rs_meta: dict[str, tuple[str, str]],
    sec_meta: dict[str, str],
    bib_meta: dict[str, dict[str, str]],
    xsee_map: dict[str, tuple[str, str]] | None,
    out_refs: list[str],
    out_srcs: list[str],
    out_terms: list[str],
    math_sink: list[dict[str, Any]],
    ctx: str,
    plate_meta: dict[str, tuple[int, int]] | None = None,
    _nested: bool = False,
) -> str:
    """Convert TeX prose fragment to clean semantic HTML while recording refs/srcs/terms/math."""
    if _nested:
        protected, store = text, []
    else:
        protected, store = protect_math(text)
    # Remove harmless print-only macros
    protected = re.sub(r"\\Needspace\{[^{}]*\}", "", protected)
    protected = re.sub(r"\\(?:clearpage|newpage|nobreak|thispagestyle\{[^{}]*\}|vspace\*?\{[^{}]*\}|setlength\{[^{}]*\}\{[^{}]*\}|parindent=\S+|renewcommand\{[^{}]*\}\{[^{}]*\}|indent\b\s*|noindent\b\s*)", "", protected)
    protected = protected.replace("\\qquad", "　　").replace("\\quad", "　").replace("~", " ")
    protected = protected.replace("\\%", "%").replace("\\&", "&").replace("\\_", "_").replace("\\#", "#")

    out: list[str] = []
    i = 0
    n = len(protected)
    while i < n:
        if protected[i] == "\\":
            m = re.match(r"\\([a-zA-Z]+)", protected[i:])
            if m:
                cmd = m.group(1)
                j = i + len(m.group(0))
                if cmd == "textbackslash":
                    out.append("\\")
                    i = j
                    while i < n and protected[i] == " ":
                        i += 1
                    continue
                if cmd in {"res", "term", "src", "chap", "loc", "pref", "textit", "textbf", "texttt", "strongsong", "figtext", "notetext", "footnote"} and j < n and protected[j] == "{":
                    arg, next_i = extract_balanced_arg(protected, j)
                    if cmd == "res":
                        kind, title = rs_meta[arg]
                        gid = f"{book_code}:{arg}"
                        if gid not in out_refs:
                            out_refs.append(gid)
                        target_ch = int(arg.split(".")[0])
                        href = f"/lixue/t/{book_slug}/{target_ch:02d}/#r{arg}"
                        out.append(
                            f'<a class="lx-ref" href="{href}" data-node="{html.escape(gid, quote=True)}" title="{html.escape(kind + " " + arg + " · " + title, quote=True)}">{html.escape(kind)} {html.escape(arg)}</a>'
                        )
                    elif cmd == "pref":
                        p_num, p_ch = (plate_meta or {}).get(arg, (0, chapter))
                        label_p = f"图版 {p_num}" if p_num else arg
                        out.append(
                            f'<a class="lx-ref lx-pref" href="/lixue/t/{book_slug}/{p_ch:02d}/#plate-{html.escape(arg, quote=True)}">{html.escape(label_p)}</a>'
                        )
                    elif cmd == "term":
                        if arg not in out_terms:
                            out_terms.append(arg)
                        out.append(
                            f'<a class="lx-term" href="/lixue/c/{html.escape(arg, quote=True)}/" data-term="{html.escape(arg, quote=True)}">{html.escape(arg)}</a>'
                        )
                    elif cmd == "src":
                        if arg not in out_srcs:
                            out_srcs.append(arg)
                        binfo = bib_meta.get(arg, {})
                        btitle = binfo.get("work", arg)
                        out.append(
                            f'<button type="button" class="lx-src" data-src-book="{book_slug}" data-src-key="{html.escape(arg, quote=True)}" title="{html.escape(btitle, quote=True)}">[{html.escape(arg)}]</button>'
                        )
                    elif cmd == "chap":
                        cnum = int(arg)
                        out.append(
                            f'<a class="lx-chap-ref" href="/lixue/t/{book_slug}/{cnum:02d}/">{ch_num(cnum)}</a>'
                        )
                    elif cmd == "loc":
                        c_part, s_part = map(int, arg.split("."))
                        label = f"§ {s_part}" if c_part == chapter else f"{ch_num(c_part)} § {s_part}"
                        out.append(
                            f'<a class="lx-sec-ref" href="/lixue/t/{book_slug}/{c_part:02d}/#s{arg}">{label}</a>'
                        )
                    elif cmd == "textit":
                        inner = tex_inline_to_html(
                            arg, book_slug=book_slug, book_code=book_code, chapter=chapter,
                            rs_meta=rs_meta, sec_meta=sec_meta, bib_meta=bib_meta, xsee_map=xsee_map,
                            out_refs=out_refs, out_srcs=out_srcs, out_terms=out_terms, math_sink=math_sink, ctx=ctx, plate_meta=plate_meta, _nested=True
                        )
                        out.append(f"<em>{inner}</em>")
                    elif cmd in {"textbf", "strongsong"}:
                        inner = tex_inline_to_html(
                            arg, book_slug=book_slug, book_code=book_code, chapter=chapter,
                            rs_meta=rs_meta, sec_meta=sec_meta, bib_meta=bib_meta, xsee_map=xsee_map,
                            out_refs=out_refs, out_srcs=out_srcs, out_terms=out_terms, math_sink=math_sink, ctx=ctx, plate_meta=plate_meta, _nested=True
                        )
                        out.append(f"<strong>{inner}</strong>")
                    elif cmd == "texttt":
                        inner_tt = arg.replace("\\textbackslash ", "\\").replace("\\textbackslash", "\\")
                        out.append(f"<code>{html.escape(inner_tt)}</code>")
                    elif cmd in {"figtext", "notetext"}:
                        out.append(f'<span class="lx-note-inline">{html.escape(arg)}</span>')
                    elif cmd == "footnote":
                        inner = tex_inline_to_html(
                            arg, book_slug=book_slug, book_code=book_code, chapter=chapter,
                            rs_meta=rs_meta, sec_meta=sec_meta, bib_meta=bib_meta, xsee_map=xsee_map,
                            out_refs=out_refs, out_srcs=out_srcs, out_terms=out_terms, math_sink=math_sink, ctx=ctx, plate_meta=plate_meta, _nested=True
                        )
                        out.append(f'<span class="lx-footnote" title="注">（注：{inner}）</span>')
                    i = next_i
                    continue
                if cmd == "href" and j < n and protected[j] == "{":
                    url_arg, j2 = extract_balanced_arg(protected, j)
                    label_arg, next_i = extract_balanced_arg(protected, j2)
                    out.append(
                        f'<a class="lx-ext" href="{html.escape(url_arg, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(label_arg)}</a>'
                    )
                    i = next_i
                    continue
                if cmd == "xsee" and xsee_map and j < n and protected[j] == "{":
                    bnum, j2 = extract_balanced_arg(protected, j)
                    rid, next_i = extract_balanced_arg(protected, j2)
                    t_code, t_slug = xsee_map[bnum]
                    gid = f"{t_code}:{rid}"
                    if gid not in out_refs:
                        out_refs.append(gid)
                    t_ch = int(rid.split(".")[0])
                    out.append(
                        f'<a class="lx-ref lx-xref" href="/lixue/t/{t_slug}/{t_ch:02d}/#r{rid}" data-node="{html.escape(gid, quote=True)}">{t_code} {html.escape(rid)}</a>'
                    )
                    i = next_i
                    continue
                if cmd in {"par"}:
                    out.append("<br/>")
                    i = j
                    continue
                if cmd in {"begingroup", "endgroup"}:
                    i = j
                    continue
        if protected[i] == "{":
            # Handle grouped {\bfseries ...}, {\itshape ...}, {\figtext ...} or {\strongsong ...}
            arg, next_i = extract_balanced_arg(protected, i)
            m_bf = re.match(r"\\(?:bfseries|bf)\s+", arg)
            m_it = re.match(r"\\(?:itshape|em)\s+", arg)
            m_style = re.match(r"\\(?:figtext|notetext|strongsong)\s+", arg)
            if m_bf:
                inner = tex_inline_to_html(
                    arg[m_bf.end():], book_slug=book_slug, book_code=book_code, chapter=chapter,
                    rs_meta=rs_meta, sec_meta=sec_meta, bib_meta=bib_meta, xsee_map=xsee_map,
                    out_refs=out_refs, out_srcs=out_srcs, out_terms=out_terms, math_sink=math_sink, ctx=ctx, _nested=True
                )
                out.append(f"<strong>{inner}</strong>")
            elif m_it:
                inner = tex_inline_to_html(
                    arg[m_it.end():], book_slug=book_slug, book_code=book_code, chapter=chapter,
                    rs_meta=rs_meta, sec_meta=sec_meta, bib_meta=bib_meta, xsee_map=xsee_map,
                    out_refs=out_refs, out_srcs=out_srcs, out_terms=out_terms, math_sink=math_sink, ctx=ctx, _nested=True
                )
                out.append(f"<em>{inner}</em>")
            elif m_style:
                inner = tex_inline_to_html(
                    arg[m_style.end():], book_slug=book_slug, book_code=book_code, chapter=chapter,
                    rs_meta=rs_meta, sec_meta=sec_meta, bib_meta=bib_meta, xsee_map=xsee_map,
                    out_refs=out_refs, out_srcs=out_srcs, out_terms=out_terms, math_sink=math_sink, ctx=ctx, _nested=True
                )
                out.append(f'<span class="lx-note-inline">{inner}</span>')
            else:
                inner = tex_inline_to_html(
                    arg, book_slug=book_slug, book_code=book_code, chapter=chapter,
                    rs_meta=rs_meta, sec_meta=sec_meta, bib_meta=bib_meta, xsee_map=xsee_map,
                    out_refs=out_refs, out_srcs=out_srcs, out_terms=out_terms, math_sink=math_sink, ctx=ctx, _nested=True
                )
                out.append(inner)
            i = next_i
            continue
        out.append(html.escape(protected[i]))
        i += 1

    joined = "".join(out)
    # Collapse stray internal newlines in prose to single space/empty for CJK, trim leading <br/>
    joined = re.sub(r"\s*\n\s*", "", joined)
    if _nested:
        return joined
    joined = re.sub(r"^(?:<br/>)+", "", joined)
    return restore_math_tokens(joined, store, math_sink, ctx)


def strip_html_tags(s: str) -> str:
    t = re.sub(r"<[^>]+>", "", s)
    return html.unescape(t).strip()


# ---------------------------------------------------------------------------
# 3. Parse Single Active Book
# ---------------------------------------------------------------------------


def parse_tabular(tex_block: str, ctx_kwargs: dict[str, Any]) -> dict[str, Any]:
    m = re.search(r"\\begin\{tabular\}\{[^}]*\}(.*?)\\end\{tabular\}", tex_block, re.S)
    assert m, f"Invalid tabular block: {tex_block[:80]}"
    body = m.group(1)
    body = re.sub(r"\\(?:toprule|midrule|bottomrule|hline)\b", "", body).strip()
    raw_rows = [r.strip() for r in re.split(r"\\\\", body) if r.strip()]
    parsed_rows = []
    for r in raw_rows:
        cells = [
            tex_inline_to_html(c.strip(), **ctx_kwargs)
            for c in r.split("&")
        ]
        parsed_rows.append(cells)
    headers = parsed_rows[0] if parsed_rows else []
    rows = parsed_rows[1:] if len(parsed_rows) > 1 else []
    return {"type": "table", "headers": headers, "rows": rows}


def parse_outline(book_dir: Path, book_code: str, book_slug: str) -> list[dict[str, Any]]:
    txt = (book_dir / "正文/纲要.tex").read_text(encoding="utf-8")
    ideas: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    romans = ["Ⅰ", "Ⅱ", "Ⅲ", "Ⅳ", "Ⅴ", "Ⅵ", "Ⅶ", "Ⅷ", "Ⅸ", "Ⅹ"]
    for line in txt.splitlines():
        line = line.strip()
        if line.startswith("\\idea{"):
            target, p1 = extract_balanced_arg(line, 5)
            text, p2 = extract_balanced_arg(line, p1)
            theme, _ = extract_balanced_arg(line, p2)
            ch_num_val = int(target[1:]) if target.startswith("c") else int(target[1:].split(".")[0])
            current = {
                "roman": romans[len(ideas)],
                "target": target,
                "chapter": ch_num_val,
                "href": f"/lixue/t/{book_slug}/{ch_num_val:02d}/",
                "text": text,
                "theme": theme,
                "subideas": [],
            }
            ideas.append(current)
        elif line.startswith("\\subidea{"):
            assert current is not None
            target, p1 = extract_balanced_arg(line, 8)
            text, _ = extract_balanced_arg(line, p1)
            rid = target[1:] if target.startswith("r") else target
            ch_num_val = int(rid.split(".")[0])
            current["subideas"].append(
                {
                    "target": rid,
                    "globalId": f"{book_code}:{rid}",
                    "chapter": ch_num_val,
                    "href": f"/lixue/t/{book_slug}/{ch_num_val:02d}/#r{rid}",
                    "text": text,
                }
            )
    return ideas


def compile_book(meta: dict[str, Any], math_sink: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    bdir = BOOKS_ROOT / "著作" / meta["relPath"]
    src_dir = bdir / "正文"
    parts = parse_parts_from_bianyin(bdir)
    chapter_files = sorted(
        (int(p.stem), p)
        for p in src_dir.glob("*.tex")
        if re.fullmatch(r"\d+", p.stem)
    )
    assert chapter_files and [n for n, _ in chapter_files] == list(range(1, len(chapter_files) + 1))

    # Pass 1: collect all chapter titles, sections, results, and bibliography
    raw_chapters = {n: p.read_text(encoding="utf-8").strip() for n, p in chapter_files}
    rs_meta: dict[str, tuple[str, str]] = {}
    sec_meta: dict[str, str] = {}
    chap_titles: dict[int, str] = {}
    plate_meta: dict[str, tuple[int, int]] = {}
    plate_counter = 0

    for n, raw in raw_chapters.items():
        cm = re.findall(r"\\Chapter\{([^{}]+)\}", raw)
        assert len(cm) == 1, f"{meta['slug']} ch {n}: expected 1 Chapter"
        chap_titles[n] = cm[0]
        for sidx, stitle in enumerate(re.findall(r"\\Sec\{([^{}]+)\}", raw), 1):
            sec_meta[f"{n}.{sidx}"] = stitle
        for ridx, (rkind, rtitle) in enumerate(re.findall(r"\\Result\{([^{}]+)\}\{([^{}]+)\}", raw), 1):
            assert rkind in RESULT_KIND_GROUPS, f"Unknown Result kind {rkind} in {meta['slug']} {n}.{ridx}"
            rs_meta[f"{n}.{ridx}"] = (rkind, rtitle)
        for pid in re.findall(r"^\\Plate\{([A-Za-z0-9_-]+)\}\{", raw, re.M):
            plate_counter += 1
            plate_meta[pid] = (plate_counter, n)

    # Bibliography (allow 3 or 4 cols; 3-col rows have no external URL, e.g. internal cross-book citations)
    bib_meta: dict[str, dict[str, str]] = {}
    book_title_to_slug = {f"《{b['title']}》": b["slug"] for b in ACTIVE_BOOKS}
    bib_path = bdir / "编校/原典/题录.tsv"
    if bib_path.exists():
        with bib_path.open(encoding="utf-8-sig", newline="") as f:
            for i, row in enumerate(csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE), 1):
                if not row:
                    continue
                cleaned = [c.strip() for c in row]
                if len(cleaned) == 3:
                    cleaned.append("")
                if len(cleaned) != 4:
                    raise ValueError(f"{bib_path}: line {i} expected 3 or 4 cols, got {len(cleaned)}")
                key, work, note, url = cleaned
                if not url.startswith(("http://", "https://", "/")):
                    url = ""
                internal_slug = book_title_to_slug.get(work, "")
                if not url and internal_slug:
                    url = f"/lixue/t/{internal_slug}/"
                bib_meta[key] = {"key": key, "work": work, "note": note, "url": url, "internalSlug": internal_slug}

    # Tasks, Related (参读), Cross-Syntheses (联读)
    tasks: list[dict[str, Any]] = []
    for label, ids_str in read_tsv(src_dir / "任务.tsv", 2):
        ids = [s.strip() for s in ids_str.split(",") if s.strip()]
        for rid in ids:
            assert rid in rs_meta, f"{meta['slug']} 任务.tsv invalid id {rid}"
        tasks.append({"question": label, "targets": [f"{meta['code']}:{rid}" for rid in ids]})

    related: dict[str, list[str]] = {}
    for rid, rtitle, targets_str in read_tsv(src_dir / "参读.tsv", 3):
        assert rid in rs_meta and rs_meta[rid][1] == rtitle, f"{meta['slug']} 参读.tsv mismatch {rid}"
        t_ids = [s.strip() for s in targets_str.split(",") if s.strip()]
        for tid in t_ids:
            assert tid in rs_meta, f"{meta['slug']} 参读.tsv invalid target {tid}"
        related[rid] = [f"{meta['code']}:{tid}" for tid in t_ids]
    assert len(related) == len(rs_meta), f"{meta['slug']} 参读 count != Result count"

    syntheses: list[dict[str, Any]] = []
    liandu_path = src_dir / "联读.tsv"
    if liandu_path.exists():
        for theme, summary, ids_str in read_tsv(liandu_path, 3):
            t_ids = [s.strip() for s in ids_str.split() if s.strip()]
            for tid in t_ids:
                assert tid in rs_meta, f"{meta['slug']} 联读.tsv invalid target {tid}"
            syntheses.append(
                {
                    "title": theme,
                    "summary": summary,
                    "targets": [f"{meta['code']}:{tid}" for tid in t_ids],
                }
            )

    outline = parse_outline(bdir, meta["code"], meta["slug"])

    # Pass 2: parse full structured chapter blocks
    chapters_out: list[dict[str, Any]] = []
    results_index: list[dict[str, Any]] = []
    book_terms_occurrences: list[dict[str, Any]] = []
    book_src_occurrences: dict[str, list[str]] = collections.defaultdict(list)
    current_part = ""

    for n, raw in raw_chapters.items():
        if n in parts:
            current_part = parts[n]
        # Strip leading \Chapter{...}
        m_ch = re.match(r"\\Chapter\{[^{}]+\}\s*", raw)
        assert m_ch
        body = raw[m_ch.end():].strip()

        # Pre-replace diagram blocks with sentinel markers
        diag_key = f"{meta['slug']}:{n}"
        if diag_key in DIAGRAM_SVGS:
            # Handle center+tikzpicture or picture
            if "\\begin{tikzpicture}" in body:
                # If wrapped in \begin{center}...\end{center} that ALSO has caption text
                if re.search(r"\\begin\{center\}\s*\\begin\{tikzpicture\}.*?\\end\{center\}", body, re.S):
                    body = re.sub(
                        r"\\begin\{center\}\s*\\begin\{tikzpicture\}.*?\\end\{center\}",
                        f"\n\n__DIAGRAM__{diag_key}__\n\n",
                        body,
                        count=1,
                        flags=re.S,
                    )
                else:
                    body = re.sub(
                        r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}",
                        f"\n\n__DIAGRAM__{diag_key}__\n\n",
                        body,
                        count=1,
                        flags=re.S,
                    )
            elif "\\begin{picture}" in body:
                body = re.sub(
                    r"(?:\\begingroup.*?\\endgroup|\\begin\{picture\}.*?\\end\{picture\})",
                    f"\n\n__DIAGRAM__{diag_key}__\n\n",
                    body,
                    count=1,
                    flags=re.S,
                )

        # Pre-extract \Plate{id}{caption} blocks with balanced brace parsing
        plate_store: list[tuple[str, str]] = []
        if "\\Plate{" in body:
            parts_p: list[str] = []
            pos = 0
            while True:
                hit = body.find("\\Plate{", pos)
                if hit < 0:
                    parts_p.append(body[pos:])
                    break
                parts_p.append(body[pos:hit])
                pid, p1 = extract_balanced_arg(body, hit + 6)
                pcap, p2 = extract_balanced_arg(body, p1)
                idx_pl = len(plate_store)
                plate_store.append((pid.strip(), pcap.strip()))
                parts_p.append(f"\n\n__PLATE__{idx_pl}__\n\n")
                pos = p2
            body = "".join(parts_p)

        # Protect multi-paragraph \proof ... \qed blocks before blank-line splitting
        proof_store: list[str] = []

        def stash_proof(m: re.Match[str]) -> str:
            idx = len(proof_store)
            proof_store.append(m.group(1).strip())
            return f"\n\n__PROOF__{idx}__\n\n"

        body = re.sub(r"\\proof\b(.*?)\\qed", stash_proof, body, flags=re.S)

        # Protect \begin{center}...\end{center} (tables) and \begin{quote}...\end{quote} from blank-line splitting
        env_store: list[tuple[str, str]] = []

        def stash_env(m: re.Match[str]) -> str:
            idx = len(env_store)
            env_store.append((m.group(1), m.group(0)))
            return f"\n\n__ENV__{idx}__\n\n"

        body = re.sub(r"\\begin\{(center|quote)\}.*?\\end\{\1\}", stash_env, body, flags=re.S)
        # Also stash standalone tabular if any outside center
        body = re.sub(r"\\begin\{(tabular)\}.*?\\end\{\1\}", stash_env, body, flags=re.S)

        # Split into paragraphs by blank lines
        raw_paras = [p.strip() for p in re.split(r"\n[ \t]*\n+", body) if p.strip()]

        sections: list[dict[str, Any]] = [{"id": f"{n}.0", "number": 0, "title": "", "blocks": []}]
        sec_idx = 0
        res_idx = 0
        last_result_block: dict[str, Any] | None = None

        for para in raw_paras:
            if para.startswith("\\Sec{"):
                stitle, rest = extract_balanced_arg(para, 4)
                sec_idx += 1
                sections.append({"id": f"{n}.{sec_idx}", "number": sec_idx, "title": stitle, "blocks": []})
                last_result_block = None
                rem = para[rest:].strip()
                if not rem:
                    continue
                para = rem

            cur_blocks = sections[-1]["blocks"]
            ctx_label = f"{meta['slug']}:ch{n}:s{sec_idx}"

            # Diagram sentinel
            m_diag = re.fullmatch(r"__DIAGRAM__([^_]+:[^_]+)__", para)
            if m_diag:
                dk = m_diag.group(1)
                cur_blocks.append(
                    {
                        "type": "diagram",
                        "id": dk,
                        "caption": DIAGRAM_SVGS[dk]["caption"],
                        "svg": DIAGRAM_SVGS[dk]["svg"],
                    }
                )
                last_result_block = None
                continue

            # Plate sentinel (reads book's 图版/{pid}.svg directly as calibrated pure-vector diagram)
            m_pl = re.fullmatch(r"__PLATE__(\d+)__", para)
            if m_pl:
                pid, pcap_tex = plate_store[int(m_pl.group(1))]
                svg_path = bdir / "图版" / f"{pid}.svg"
                assert svg_path.is_file(), f"Missing plate SVG: {svg_path}"
                raw_svg = svg_path.read_text(encoding="utf-8").strip()
                raw_svg = re.sub(r"^<\?xml[^>]*\?>\s*", "", raw_svg)
                # Strip fixed pt width/height on outer <svg> so CSS scales cleanly via viewBox
                def _style_outer_svg(m_svg: re.Match[str]) -> str:
                    tag = m_svg.group(0)
                    tag = re.sub(r'\s+width="[^"]*"', "", tag)
                    tag = re.sub(r'\s+height="[^"]*"', "", tag)
                    if 'class="' in tag:
                        tag = re.sub(r'class="([^"]*)"', r'class="\1 lx-svg-diagram lx-plate-svg"', tag, count=1)
                    else:
                        tag = tag[:-1] + ' class="lx-svg-diagram lx-plate-svg">'
                    return tag
                clean_svg = re.sub(r"<svg\b[^>]*>", _style_outer_svg, raw_svg, count=1)
                p_num, _ = plate_meta[pid]
                b_refs, b_srcs, b_terms = [], [], []
                cap_html = tex_inline_to_html(
                    f"\\textbf{{图版 {p_num}}}　" + pcap_tex,
                    book_slug=meta["slug"], book_code=meta["code"], chapter=n,
                    rs_meta=rs_meta, sec_meta=sec_meta, bib_meta=bib_meta, xsee_map=None,
                    out_refs=b_refs, out_srcs=b_srcs, out_terms=b_terms,
                    math_sink=math_sink, ctx=f"{meta['slug']}:plate:{pid}", plate_meta=plate_meta,
                )
                cur_blocks.append(
                    {
                        "type": "diagram",
                        "id": f"{meta['slug']}:{pid}",
                        "anchorId": f"plate-{pid}",
                        "caption": strip_html_tags(cap_html),
                        "captionHtml": cap_html,
                        "svg": clean_svg,
                    }
                )
                last_result_block = None
                continue

            # Stashed environment
            m_env = re.fullmatch(r"__ENV__(\d+)__", para)
            if m_env:
                env_name, env_raw = env_store[int(m_env.group(1))]
                b_refs: list[str] = []
                b_srcs: list[str] = []
                b_terms: list[str] = []
                ckw = dict(
                    book_slug=meta["slug"], book_code=meta["code"], chapter=n,
                    rs_meta=rs_meta, sec_meta=sec_meta, bib_meta=bib_meta, xsee_map=None,
                    out_refs=b_refs, out_srcs=b_srcs, out_terms=b_terms,
                    math_sink=math_sink, ctx=ctx_label, plate_meta=plate_meta,
                )
                if "\\begin{tabular}" in env_raw:
                    cur_blocks.append(parse_tabular(env_raw, ckw))
                elif env_name == "quote":
                    inner_q = re.sub(r"^\\begin\{quote\}|\\end\{quote\}$", "", env_raw).strip()
                    cur_blocks.append({"type": "quote", "html": tex_inline_to_html(inner_q, **ckw)})
                else:
                    inner_c = re.sub(r"^\\begin\{center\}|\\end\{center\}$", "", env_raw).strip()
                    if inner_c:
                        cur_blocks.append({"type": "paragraph", "centered": True, "html": tex_inline_to_html(inner_c, **ckw)})
                for sk in b_srcs:
                    book_src_occurrences[sk].append(f"{n}.{sec_idx}")
                last_result_block = None
                continue

            # Framed Result
            if para.startswith("\\Result{"):
                m_res = re.fullmatch(r"\\Result\{([^{}]+)\}\{([^{}]+)\}\s+(.+)", para, re.S)
                assert m_res, f"Malformed Result in {meta['slug']} ch {n}: {para[:80]}"
                res_idx += 1
                rid = f"{n}.{res_idx}"
                rkind, rtitle, rbody = m_res.group(1), m_res.group(2), m_res.group(3)
                assert rs_meta[rid] == (rkind, rtitle)
                gid = f"{meta['code']}:{rid}"
                group_key, group_label = RESULT_KIND_GROUPS[rkind]
                b_refs, b_srcs, b_terms = [], [], []
                r_html = tex_inline_to_html(
                    rbody,
                    book_slug=meta["slug"], book_code=meta["code"], chapter=n,
                    rs_meta=rs_meta, sec_meta=sec_meta, bib_meta=bib_meta, xsee_map=None,
                    out_refs=b_refs, out_srcs=b_srcs, out_terms=b_terms,
                    math_sink=math_sink, ctx=gid, plate_meta=plate_meta,
                )
                rblock: dict[str, Any] = {
                    "type": "result",
                    "id": rid,
                    "globalId": gid,
                    "kind": rkind,
                    "group": group_key,
                    "groupLabel": group_label,
                    "title": rtitle,
                    "html": r_html,
                    "plain": strip_html_tags(r_html),
                    "proofHtml": None,
                    "refs": b_refs,
                    "sources": b_srcs,
                    "terms": b_terms,
                    "related": related.get(rid, []),
                    "isIntro": n <= meta["introChapters"],
                }
                cur_blocks.append(rblock)
                last_result_block = rblock
                results_index.append(
                    {
                        "id": rid,
                        "globalId": gid,
                        "chapter": n,
                        "sectionId": f"{n}.{sec_idx}",
                        "kind": rkind,
                        "group": group_key,
                        "title": rtitle,
                        "plain": rblock["plain"],
                        "html": r_html,
                        "refs": b_refs,
                        "sources": b_srcs,
                        "terms": b_terms,
                        "related": rblock["related"],
                    }
                )
                for tm in b_terms:
                    book_terms_occurrences.append(
                        {"term": tm, "globalId": gid, "chapter": n, "kind": rkind, "title": rtitle, "plain": rblock["plain"]}
                    )
                for sk in b_srcs:
                    book_src_occurrences[sk].append(gid)
                continue

            # Proof block (including multi-paragraph proofs stashed before splitting)
            m_prf = re.fullmatch(r"__PROOF__(\d+)__", para)
            if m_prf or para.startswith("\\proof"):
                pbody = proof_store[int(m_prf.group(1))] if m_prf else re.sub(r"\s*\\qed\s*$", "", re.sub(r"^\\proof\s*", "", para))
                b_refs, b_srcs, b_terms = [], [], []
                sub_paras = [sp.strip() for sp in re.split(r"\n[ \t]*\n+", pbody) if sp.strip()]
                rendered_sub = [
                    tex_inline_to_html(
                        sp,
                        book_slug=meta["slug"], book_code=meta["code"], chapter=n,
                        rs_meta=rs_meta, sec_meta=sec_meta, bib_meta=bib_meta, xsee_map=None,
                        out_refs=b_refs, out_srcs=b_srcs, out_terms=b_terms,
                        math_sink=math_sink, ctx=f"{ctx_label}:proof", plate_meta=plate_meta,
                    )
                    for sp in sub_paras
                ]
                p_html = "</p><p>".join(rendered_sub) if len(rendered_sub) > 1 else (rendered_sub[0] if rendered_sub else "")
                if last_result_block is not None and last_result_block["proofHtml"] is None:
                    last_result_block["proofHtml"] = p_html
                    for r in b_refs:
                        if r not in last_result_block["refs"]:
                            last_result_block["refs"].append(r)
                    for s in b_srcs:
                        if s not in last_result_block["sources"]:
                            last_result_block["sources"].append(s)
                            book_src_occurrences[s].append(last_result_block["globalId"])
                    for t in b_terms:
                        if t not in last_result_block["terms"]:
                            last_result_block["terms"].append(t)
                        book_terms_occurrences.append(
                            {
                                "term": t,
                                "globalId": last_result_block["globalId"],
                                "chapter": n,
                                "kind": last_result_block["kind"],
                                "title": last_result_block["title"],
                                "plain": last_result_block["plain"],
                            }
                        )
                else:
                    cur_blocks.append({"type": "proof", "html": p_html, "refs": b_refs, "sources": b_srcs})
                    for t in b_terms:
                        book_terms_occurrences.append(
                            {
                                "term": t,
                                "globalId": f"{meta['code']}:c{n}",
                                "chapter": n,
                                "kind": "证明",
                                "title": chap_titles[n],
                                "plain": strip_html_tags(p_html)[:180],
                            }
                        )
                    for s in b_srcs:
                        book_src_occurrences[s].append(f"{n}.{sec_idx}")
                last_result_block = None
                continue

            # Ordinary prose paragraph
            b_refs, b_srcs, b_terms = [], [], []
            p_html = tex_inline_to_html(
                para,
                book_slug=meta["slug"], book_code=meta["code"], chapter=n,
                rs_meta=rs_meta, sec_meta=sec_meta, bib_meta=bib_meta, xsee_map=None,
                out_refs=b_refs, out_srcs=b_srcs, out_terms=b_terms,
                math_sink=math_sink, ctx=ctx_label, plate_meta=plate_meta,
            )
            cur_blocks.append({"type": "paragraph", "html": p_html, "refs": b_refs, "sources": b_srcs, "terms": b_terms})
            for tm in b_terms:
                book_terms_occurrences.append(
                    {"term": tm, "globalId": f"{meta['code']}:c{n}", "chapter": n, "kind": "正文", "title": chap_titles[n], "plain": strip_html_tags(p_html)[:180]}
                )
            for s in b_srcs:
                book_src_occurrences[s].append(f"{meta['code']}:c{n}.{sec_idx}" if sec_idx else f"{meta['code']}:c{n}")
            last_result_block = None

        # Drop empty lead section if chapter starts directly with \Sec
        if not sections[0]["blocks"] and len(sections) > 1:
            sections = sections[1:]

        chapters_out.append(
            {
                "number": n,
                "label": ch_num(n),
                "title": chap_titles[n],
                "part": current_part,
                "isPartStart": n in parts,
                "isIntro": n <= meta["introChapters"],
                "resultCount": res_idx,
                "sections": sections,
            }
        )

    assert len(results_index) == len(rs_meta), f"{meta['slug']} result index mismatch"

    # Parts summary for catalog/navigation
    parts_list: list[dict[str, Any]] = []
    sorted_starts = sorted(parts.keys())
    for idx_p, start_ch in enumerate(sorted_starts):
        end_ch = sorted_starts[idx_p + 1] - 1 if idx_p + 1 < len(sorted_starts) else len(chapters_out)
        parts_list.append(
            {
                "title": parts[start_ch],
                "startChapter": start_ch,
                "endChapter": end_ch,
                "chapters": [
                    {"number": c["number"], "label": c["label"], "title": c["title"], "resultCount": c["resultCount"]}
                    for c in chapters_out
                    if start_ch <= c["number"] <= end_ch
                ],
            }
        )

    full_book = {
        **{k: meta[k] for k in ("slug", "code", "roman", "title", "subtitle", "departmentId", "department", "seriesId", "series", "question", "status", "layer", "order", "introChapters")},
        "stats": {
            "chapters": len(chapters_out),
            "results": len(results_index),
            "tasks": len(tasks),
            "syntheses": len(syntheses),
            "sources": len(bib_meta),
            "terms": len({t["term"] for t in book_terms_occurrences}),
        },
        "parts": parts_list,
        "outline": outline,
        "tasks": tasks,
        "syntheses": syntheses,
        "bibliography": list(bib_meta.values()),
        "chapters": chapters_out,
        "resultsIndex": results_index,
        "termOccurrences": book_terms_occurrences,
        "sourceOccurrences": dict(book_src_occurrences),
    }

    catalog_entry = {
        k: full_book[k]
        for k in ("slug", "code", "roman", "title", "subtitle", "departmentId", "department", "seriesId", "series", "question", "status", "layer", "order", "introChapters", "stats", "parts", "outline")
    }
    return full_book, catalog_entry


# ---------------------------------------------------------------------------
# 4. Parse Joint TeX Essays (附篇 1 独任与自由 & 学问归谁掌握)
# ---------------------------------------------------------------------------


def parse_joint_tex(
    rel_path: str,
    slug: str,
    code: str,
    title: str,
    subtitle: str,
    xsee_map: dict[str, tuple[str, str]],
    math_sink: list[dict[str, Any]],
) -> dict[str, Any]:
    raw = (BOOKS_ROOT / rel_path).read_text(encoding="utf-8")
    sections: list[dict[str, Any]] = []
    claims_index: list[dict[str, Any]] = []

    argue_store: list[str] = []

    def stash_argue(m: re.Match[str]) -> str:
        idx = len(argue_store)
        argue_store.append(m.group(1).strip())
        return f"\n\n__ARGUE__{idx}__\n\n"

    raw = re.sub(r"\\argue\b(.*?)\\done", stash_argue, raw, flags=re.S)
    raw_paras = [p.strip() for p in re.split(r"\n[ \t]*\n+", raw) if p.strip()]
    cur_sec: dict[str, Any] | None = None
    last_claim: dict[str, Any] | None = None

    for para in raw_paras:
        if para.startswith("\\joint{") or para.startswith("\\cont{"):
            lines = para.splitlines()
            first = lines[0].strip()
            if first.startswith("\\joint{"):
                sec_title, _ = extract_balanced_arg(first, 6)
            else:
                num_s, p1 = extract_balanced_arg(first, 5)
                t_s, _ = extract_balanced_arg(first, p1)
                sec_title = f"{num_s}　{t_s}"
            cur_sec = {"id": f"s{len(sections)+1}", "title": sec_title, "blocks": []}
            sections.append(cur_sec)
            last_claim = None
            continue
        if para.startswith("\\vspace") or para.startswith("\\centerline"):
            # Subheading inside section (e.g., 本书怎样受这一条约束)
            m_sub = re.search(r"\\strongsong\s+([^}]+)\}", para)
            if m_sub and cur_sec is not None:
                cur_sec["blocks"].append({"type": "subheading", "title": m_sub.group(1).strip()})
            continue

        if cur_sec is None:
            cur_sec = {"id": "s1", "title": title, "blocks": []}
            sections.append(cur_sec)

        if para.startswith("\\claim{"):
            kind, p1 = extract_balanced_arg(para, 6)
            num_str, p2 = extract_balanced_arg(para, p1)
            ctitle, p3 = extract_balanced_arg(para, p2)
            cbody, _ = extract_balanced_arg(para, p3)
            num_clean = num_str.replace("~", " ").strip()
            num_digits = re.sub(r"[^\d]", "", num_clean)
            cid = f"合{num_digits}"
            gid = f"{code}:{cid}"
            gkey, glabel = RESULT_KIND_GROUPS.get(kind, ("claim", "断定"))
            b_refs, b_srcs, b_terms = [], [], []
            chtml = tex_inline_to_html(
                cbody, book_slug=slug, book_code=code, chapter=1,
                rs_meta={}, sec_meta={}, bib_meta={}, xsee_map=xsee_map,
                out_refs=b_refs, out_srcs=b_srcs, out_terms=b_terms,
                math_sink=math_sink, ctx=gid,
            )
            block = {
                "type": "result",
                "id": cid,
                "globalId": gid,
                "kind": kind,
                "group": gkey,
                "groupLabel": glabel,
                "title": ctitle,
                "html": chtml,
                "plain": strip_html_tags(chtml),
                "proofHtml": None,
                "refs": b_refs,
                "sources": [],
                "terms": [],
                "related": [],
            }
            cur_sec["blocks"].append(block)
            last_claim = block
            claims_index.append(
                {
                    "id": cid,
                    "globalId": gid,
                    "kind": kind,
                    "group": gkey,
                    "title": ctitle,
                    "plain": block["plain"],
                    "html": chtml,
                    "refs": b_refs,
                }
            )
            continue

        m_arg = re.fullmatch(r"__ARGUE__(\d+)__", para)
        if m_arg or para.startswith("\\argue"):
            abody = argue_store[int(m_arg.group(1))] if m_arg else re.sub(r"\s*\\done\s*$", "", re.sub(r"^\\argue\s*", "", para))
            b_refs, b_srcs, b_terms = [], [], []
            sub_paras = [sp.strip() for sp in re.split(r"\n[ \t]*\n+", abody) if sp.strip()]
            rendered_sub = [
                tex_inline_to_html(
                    sp, book_slug=slug, book_code=code, chapter=1,
                    rs_meta={}, sec_meta={}, bib_meta={}, xsee_map=xsee_map,
                    out_refs=b_refs, out_srcs=b_srcs, out_terms=b_terms,
                    math_sink=math_sink, ctx=f"{slug}:argue",
                )
                for sp in sub_paras
            ]
            ahtml = "</p><p>".join(rendered_sub) if len(rendered_sub) > 1 else (rendered_sub[0] if rendered_sub else "")
            if last_claim is not None and last_claim["proofHtml"] is None:
                last_claim["proofHtml"] = ahtml
                for r in b_refs:
                    if r not in last_claim["refs"]:
                        last_claim["refs"].append(r)
            else:
                cur_sec["blocks"].append({"type": "proof", "html": ahtml, "refs": b_refs})
            last_claim = None
            continue

        b_refs, b_srcs, b_terms = [], [], []
        phtml = tex_inline_to_html(
            para, book_slug=slug, book_code=code, chapter=1,
            rs_meta={}, sec_meta={}, bib_meta={}, xsee_map=xsee_map,
            out_refs=b_refs, out_srcs=b_srcs, out_terms=b_terms,
            math_sink=math_sink, ctx=f"{slug}:p",
        )
        cur_sec["blocks"].append({"type": "paragraph", "html": phtml, "refs": b_refs})
        last_claim = None

    return {
        "slug": slug,
        "code": code,
        "title": title,
        "subtitle": subtitle,
        "epistemicStatus": "synthesis",
        "claimCount": len(claims_index),
        "sections": sections,
        "claimsIndex": claims_index,
    }


# ---------------------------------------------------------------------------
# 5. Parse Comparisons: 六书对读 (30) + 互证与改判 (12 pairs + 8 fields) + 合读问题 (32)
# ---------------------------------------------------------------------------


def parse_shorthand_ref(token: str) -> str | None:
    token = token.strip().replace(" ", "")
    m = re.fullmatch(r"([统存主真社价知研共中文表])(\d+\.\d+)", token)
    if m:
        return f"{m.group(1)}:{m.group(2)}"
    m2 = re.fullmatch(r"([统存主真社价])§(\d+\.\d+)", token)
    if m2:
        return f"{m2.group(1)}:s{m2.group(2)}"
    m3 = re.fullmatch(r"合(\d+)", token)
    if m3:
        return f"合:合{m3.group(1)}"
    return None


def parse_six_book_comparison() -> list[dict[str, Any]]:
    md = (BOOKS_ROOT / "专题/根本哲学联读/Ⅰ—Ⅵ　对读/六书对读.md").read_text(encoding="utf-8")
    items: list[dict[str, Any]] = []
    cur_group = ""
    cur: dict[str, Any] | None = None
    for line in md.splitlines():
        s = line.strip()
        if s.startswith("## "):
            cur_group = s[3:].strip()
        elif s.startswith("### "):
            m = re.search(r"(\d+)[　\s]+([^\]\n]+)", s)
            if m:
                cur = {
                    "number": int(m.group(1)),
                    "group": cur_group,
                    "title": m.group(2).strip(),
                    "summary": "",
                    "leftRefs": [],
                    "rightRefs": [],
                }
                items.append(cur)
        elif cur is not None:
            if s.startswith("统论"):
                for label in re.findall(r"\[([^\]]+)\]\([^)]+\)", s):
                    gid = parse_shorthand_ref(label)
                    if gid:
                        cur["leftRefs"].append({"label": label, "globalId": gid})
            elif s.startswith("分论"):
                for label in re.findall(r"\[([^\]]+)\]\([^)]+\)", s):
                    gid = parse_shorthand_ref(label)
                    if gid:
                        cur["rightRefs"].append({"label": label, "globalId": gid})
            elif s and not s.startswith("#"):
                cur["summary"] = (cur["summary"] + " " + s).strip() if cur["summary"] else s
    assert len(items) == 30, f"Expected 30 六书对读 items, got {len(items)}"
    return items


def parse_twelve_correspondences_and_eight_fields() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    md = (BOOKS_ROOT / "专题/根本哲学联读/Ⅱ—Ⅵ　合订/互证与改判.md").read_text(encoding="utf-8")
    sec3 = md.split("## 三　十二种对应各能推出什么", 1)[1].split("## 四　八种后续研究现在能从哪里开始", 1)[0]
    sec4 = md.split("## 四　八种后续研究现在能从哪里开始", 1)[1]

    def parse_md_table(block: str) -> list[list[str]]:
        rows = []
        for line in block.splitlines():
            s = line.strip()
            if s.startswith("|") and s.endswith("|"):
                cells = [c.strip() for c in s.strip("|").split("|")]
                if all(re.fullmatch(r"[-:\s]+", c) for c in cells):
                    continue
                rows.append(cells)
        return rows[1:] if len(rows) > 1 else []

    def extract_refs(cell: str) -> list[dict[str, str]]:
        refs = []
        for label in re.findall(r"\[([^\]]+)\]\([^)]+\)", cell):
            gid = parse_shorthand_ref(label)
            if gid:
                refs.append({"label": label, "globalId": gid})
        return refs

    def strip_md_links(cell: str) -> str:
        return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cell)

    pairs: list[dict[str, Any]] = []
    for idx, row in enumerate(parse_md_table(sec3), 1):
        if len(row) < 3:
            continue
        title = re.sub(r"\[[^\]]+\]\([^)]+\)", "", row[0]).strip("　 ")
        pairs.append(
            {
                "number": idx,
                "title": title,
                "refs": extract_refs(row[0]),
                "transferable": strip_md_links(row[1]),
                "breakingCondition": strip_md_links(row[2]),
            }
        )
    assert len(pairs) == 12, f"Expected 12 correspondences, got {len(pairs)}"

    fields: list[dict[str, Any]] = []
    for row in parse_md_table(sec4):
        if len(row) < 3:
            continue
        fields.append(
            {
                "name": row[0],
                "established": strip_md_links(row[1]),
                "refs": extract_refs(row[1]),
                "openProblem": strip_md_links(row[2]),
            }
        )
    assert len(fields) == 8, f"Expected 8 specialized fields, got {len(fields)}"
    return pairs, fields


def parse_thirty_two_joint_questions() -> list[dict[str, Any]]:
    md = (BOOKS_ROOT / "专题/根本哲学联读/Ⅱ—Ⅵ　合订/合读问题.md").read_text(encoding="utf-8")
    items: list[dict[str, Any]] = []
    for line in md.splitlines():
        s = line.strip()
        if s.startswith("## "):
            items.append({"number": len(items) + 1, "title": s[3:].strip(), "summary": "", "refs": []})
        elif items and s.startswith("〔") and s.endswith("〕"):
            cur = items[-1]
            inner = s[1:-1].strip()
            for tok in inner.split():
                gid = parse_shorthand_ref(tok)
                if gid and all(r["globalId"] != gid for r in cur["refs"]):
                    cur["refs"].append({"label": tok, "globalId": gid})
        elif items and s and not s.startswith("#") and not s.startswith("["):
            cur = items[-1]
            clean_s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
            cur["summary"] = (cur["summary"] + " " + clean_s).strip() if cur["summary"] else clean_s
    assert len(items) == 32, f"Expected 32 合读问题 items, got {len(items)}"
    return items


# ---------------------------------------------------------------------------
# 6. Public Docs Sanitizer & Link Rewriter
# ---------------------------------------------------------------------------

PUBLIC_DOCS: list[dict[str, Any]] = [
    {"slug": "plan", "relPath": "立学/立学总纲.md", "title": "立学总纲", "group": "立学总纲", "epistemicStatus": "foundation"},
    {"slug": "positions", "relPath": "立学/基本立场.md", "title": "立学的基本立场", "group": "立学总纲", "epistemicStatus": "foundation"},
    {"slug": "map-doc", "relPath": "立学/诸学总图.md", "title": "诸学总图", "group": "立学总纲", "epistemicStatus": "foundation"},
    {"slug": "common", "relPath": "立学/共同原理.md", "title": "诸书的共同原理", "group": "立学总纲", "epistemicStatus": "foundation"},
    {"slug": "change", "relPath": "立学/体系的分合与发展.md", "title": "学问的分合与修订", "group": "立学总纲", "epistemicStatus": "foundation"},
    {"slug": "building", "relPath": "立学/知识体系的建设与发展.md", "title": "知识体系的建设与发展（总论）", "group": "立学总纲", "epistemicStatus": "foundation"},
    {"slug": "open-questions", "relPath": "立学/待研究的问题.md", "title": "待研究的问题", "group": "开放前沿", "epistemicStatus": "open"},
    {"slug": "writing-principles", "relPath": "维护/著作原则.md", "title": "原理著作的成书原则", "group": "立学方法", "epistemicStatus": "method"},
    {"slug": "four-books-reading", "relPath": "维护/四书取法.md", "title": "四部原理本的读法", "group": "立学方法", "epistemicStatus": "method"},
    {"slug": "topic-academy", "relPath": "专题/学术共同体/README.md", "title": "从概念的发展到学术共同体的现实", "group": "跨支合论", "epistemicStatus": "synthesis"},
    {"slug": "topic-academy-three", "relPath": "专题/学术共同体/立题、成学与作主.md", "title": "立题、成学与作主（三卷同名与反例）", "group": "跨支合论", "epistemicStatus": "synthesis"},
    {"slug": "topic-expression", "relPath": "专题/表达四书/README.md", "title": "表达四书的定位与取舍", "group": "跨支合论", "epistemicStatus": "synthesis"},
    {"slug": "topic-cross-check", "relPath": "专题/诸书互校/README.md", "title": "诸书互校：同一个判断在何处变了意思", "group": "回审与互校", "epistemicStatus": "audit"},
    {"slug": "topic-subject-world", "relPath": "专题/主体与共同世界/README.md", "title": "主体与共同世界：从根本哲学到诸学", "group": "开放前沿", "epistemicStatus": "open"},
    {"slug": "topic-subject-lacan", "relPath": "专题/主体与共同世界/主体理论与拉康派立场.md", "title": "主体理论与拉康派立场（讨论存本）", "group": "公开讨论底稿", "epistemicStatus": "discussion-draft"},
    {"slug": "topic-subject-proposal", "relPath": "专题/主体与共同世界/从主体到共同世界的理论基础.md", "title": "从主体到共同世界的理论基础（分工提案）", "group": "公开讨论底稿", "epistemicStatus": "discussion-draft"},
    {"slug": "topic-roots-sources", "relPath": "专题/根本哲学联读/原典与取法/README.md", "title": "根本哲学 · 原典与取法", "group": "原典与回审", "epistemicStatus": "synthesis"},
    {"slug": "topic-roots-interplay", "relPath": "专题/根本哲学联读/Ⅱ—Ⅵ　合订/互证与改判.md", "title": "五部怎样互相改变（互证与改判）", "group": "回审与互校", "epistemicStatus": "audit"},
    {"slug": "topic-roots-review-1", "relPath": "专题/根本哲学联读/Ⅰ—Ⅵ　对读/成书回审.md", "title": "统论成书回审", "group": "回审与互校", "epistemicStatus": "audit"},
    {"slug": "topic-roots-review-5", "relPath": "专题/根本哲学联读/Ⅱ—Ⅵ　合订/成书回审.md", "title": "五部成书回审：发生、贯通与自我批判", "group": "回审与互校", "epistemicStatus": "audit"},
]

DOC_PATH_TO_SLUG = {d["relPath"]: d["slug"] for d in PUBLIC_DOCS}

BOOK_DIR_TO_SLUG = {f"著作/{b['relPath']}": b["slug"] for b in ACTIVE_BOOKS}
BOOK_DIR_TO_CODE = {f"著作/{b['relPath']}": b["code"] for b in ACTIVE_BOOKS}
FROZEN_DIR_TO_SLUG: dict[str, str] = {}

EXCLUDED_LINK_MARKERS = (
    "接入与维护",
    "维护原则",
    "著作与能力",
    "跨书查用索引",
    "版本与依赖",
    "试用记录",
    "八拍再问",
    "交验.md",
    "01-wiki/",
    "05-system/",
    "04-archives/",
    "03-library/",
    ".py",
    "维护/工具/",
    "配套/",
    "编校/",
)


def resolve_doc_link(src_rel: str, href: str, label: str) -> str | None:
    """Resolve a local markdown link inside books/ to a clean /lixue/ route, or None to unwrap."""
    u = urlsplit(href)
    if u.scheme in ("http", "https", "mailto"):
        return href
    if not u.path:
        # In-page anchor
        return f"#{u.fragment}" if u.fragment else None

    src_abs = (BOOKS_ROOT / src_rel).parent
    target_abs = (src_abs / unquote(u.path)).resolve()
    try:
        rel = target_abs.relative_to(BOOKS_ROOT).as_posix()
    except ValueError:
        return None  # Outside books/ (e.g. 01-wiki/ismism-system) -> unwrap cleanly

    if any(m in rel for m in EXCLUDED_LINK_MARKERS):
        return None

    # Exact public doc match
    if rel in DOC_PATH_TO_SLUG:
        frag = f"#{u.fragment}" if u.fragment else ""
        return f"/lixue/doc/{DOC_PATH_TO_SLUG[rel]}/{frag}"

    # Special well-known topic targets
    if rel == "README.md" or rel == "立学/立学一览.html":
        return "/lixue/"
    if rel == "著作/README.md":
        return "/lixue/#map"
    if rel == "专题/根本哲学联读/README.md" or rel.startswith("专题/根本哲学联读/Ⅰ—Ⅵ　对读/六书对读"):
        return "/lixue/compare/"
    if rel.startswith("专题/根本哲学联读/Ⅱ—Ⅵ　合订/"):
        if rel.endswith("合读问题.md"):
            return "/lixue/compare/#joint32"
        if rel.endswith("根本哲学Ⅱ—Ⅵ.pdf") or rel.endswith("README.md") or rel.endswith("五部联查.html"):
            # Try to resolve shorthand label like 存1.1 or 价12.5!
            gid = parse_shorthand_ref(label)
            if gid and ":" in gid:
                c, rid = gid.split(":", 1)
                if c == "合":
                    return f"/lixue/doc/appendix-1/#r{rid}"
                if c in BOOK_BY_CODE and "." in rid:
                    ch = int(rid.split(".")[0])
                    return f"/lixue/t/{BOOK_BY_CODE[c]['slug']}/{ch:02d}/#r{rid}"
            return "/lixue/compare/"
    if rel.startswith("专题/根本哲学联读/附篇1　独任与自由/"):
        return "/lixue/doc/appendix-1/"
    if rel == "专题/学术共同体/学问归谁掌握.tex":
        return "/lixue/doc/essay-academy/"

    # Active book targets
    for bprefix, bslug in BOOK_DIR_TO_SLUG.items():
        if rel == bprefix or rel.startswith(bprefix + "/"):
            sub = rel[len(bprefix):].lstrip("/")
            # Try shorthand from label first (e.g. [统 12.10](...))
            gid = parse_shorthand_ref(label)
            if gid and ":" in gid and "." in gid.split(":", 1)[1]:
                rid = gid.split(":", 1)[1].lstrip("s")
                ch = int(rid.split(".")[0])
                return f"/lixue/t/{bslug}/{ch:02d}/#r{rid}"
            # Also try plain result number in label like [3.11—12] or [12.5]
            m_num = re.search(r"(\d+)\.(\d+)", label)
            m_tex = re.fullmatch(r"正文/(\d+)\.tex", sub)
            if m_tex:
                ch = int(m_tex.group(1))
                if m_num and int(m_num.group(1)) == ch:
                    return f"/lixue/t/{bslug}/{ch:02d}/#r{m_num.group(1)}.{m_num.group(2)}"
                return f"/lixue/t/{bslug}/{ch:02d}/"
            if sub in ("README.md", "", "正文/纲要.tex", "正文"):
                return f"/lixue/t/{bslug}/"
            if sub.startswith("读本/"):
                if m_num:
                    ch = int(m_num.group(1))
                    return f"/lixue/t/{bslug}/{ch:02d}/#r{m_num.group(1)}.{m_num.group(2)}"
                return f"/lixue/t/{bslug}/"
            return f"/lixue/t/{bslug}/"

    # Frozen book targets
    for fprefix, fslug in FROZEN_DIR_TO_SLUG.items():
        if rel == fprefix or rel.startswith(fprefix + "/"):
            return f"/lixue/?node={fslug}"

    return None


def sanitize_public_markdown(src_rel: str, raw: str, valid_global_ids: set[str]) -> tuple[str, list[str]]:
    """Sanitize internal workspace notes, rewrite local links to /lixue/, and extract cross-book refs."""
    text = raw

    # Remove top/bottom internal-only breadcrumb links cleanly & workspace-specific lines
    if src_rel == "专题/诸书互校/README.md":
        # Remove git-hash provenance paragraph (line 19) & local python command phrase
        text = re.sub(r"\*\*来历可查。\*\*[^\n]+\n?", "", text)
        text = re.sub(r"在本目录运行 `python3 -B 诸书互校\.py`，见\[程序\]\(诸书互校\.py\)。", "以下为三项独立构造的有限检验。", text)
        text = re.sub(r"见\[换题复验\]\(试用记录\.md#revision\)。", "", text)
        text = re.sub(r"\[Ⅰ—Ⅵ 对读\]\(\.\./根本哲学联读/Ⅰ—Ⅵ　对读/交验\.md\)[^\n]+", "", text)
        text = re.sub(r"查\[反验\]\([^)]+\)中的 `products_and_power`，同算无余与余一两种情况。", "对无余与余一两种情形分别作有限核验。", text)
    elif src_rel == "专题/主体与共同世界/主体理论与拉康派立场.md":
        text = re.sub(
            r"我重新查了主义主义库。\n\n其中第 275 讲[^\n]+\n\n尤其是第 289 讲，",
            "对照相关历史实践与主体化讨论可以看到，既有关于资本主义精神分析与历史实践生成的研究恰好触及这一方向；尤其是",
            text,
        )
    elif src_rel == "专题/主体与共同世界/从主体到共同世界的理论基础.md":
        text = re.sub(r"　·　\[取回四部原案\]\([^)]+\)", "", text)
        text = re.sub(r"，尚未改变书目、八书审阅稿及其采用状态。", "，仅供开放讨论，不替代各卷正式立论。", text)
        text = re.sub(r"原案见总仓 `06107d2` 的 `[^`]+` 及所配各书原理本。", "以下保留原提案的问题结构与分工设想。", text)
        text = re.sub(
            r"\*\*本地对读。\*\*[^\n]+",
            "**与既有讨论的对读。** 审美对象的独立性、无头主体与去主体化、特殊利益与普遍规则、主体化与客体化，以及特定历史关系中政治经济与爱欲的结合等问题，仅沿用其中提出的追问；关于唯一历史道路的强断语另待举证。",
            text,
        )
        text = re.sub(r"yxj-wiki 的[^\n]+", "所列原典链接供核查所取的问题；候选整理、讲课转述与本案推论各按其据区分，不冒充哲学家原话。", text)
    elif src_rel == "专题/学术共同体/立题、成学与作主.md":
        text = re.sub(r"\*\*有限复验。\*\*[^\n]+", "**有限复验。** 以下各组以逐份造报告或实际接续另算，一般证明见各卷正文。", text)
        text = re.sub(r"\*\*交付和界限。\*\*[^\n]+", "", text)
    elif src_rel == "专题/学术共同体/README.md":
        text = re.sub(r"\[有限复验\]\([^)]+\)[　\s·]*\[合 11 复验\]\([^)]+\)", "", text)
    elif src_rel == "专题/表达四书/README.md":
        text = re.sub(r"，争议和适用范围见\[交验\]\([^)]+\)", "", text)
        text = re.sub(r"见\[全书设计\]\([^)]+\)与\[发表与共同著述\]\([^)]+\)。执笔试式的归处见\[承接表\]\([^)]+\)。", "", text)
        text = re.sub(r"见\[九项追问与交验\]\([^)]+\)。", "", text)
    elif src_rel == "专题/根本哲学联读/原典与取法/README.md":
        text = re.sub(r"　·　\[版本、段落与限度\]\([^)]+\)　·　\[主义主义的取法\]\([^)]+\)", "", text)
    elif src_rel == "专题/根本哲学联读/Ⅰ—Ⅵ　对读/成书回审.md":
        text = re.sub(r"\[换成逐份列举\]\(异议\.py\)", "逐份穷举", text)
        text = re.sub(r"见\[两种办法的复算\]\([^)]+\)。", "", text)
    elif src_rel == "专题/根本哲学联读/Ⅱ—Ⅵ　合订/成书回审.md":
        text = re.sub(r"　·　\[原典与判断\]\([^)]+\)", "", text)
        text = re.sub(r"　·　\[交验与复算\]\([^)]+\)", "", text)
        text = re.sub(r"课程\[第275行\]\([^)]+\)末段相接的", "既有文献中相接的", text)
    elif src_rel == "维护/著作原则.md":
        text = re.sub(r"　·　\[取用原典\]\([^)]+\)　·　\[修订与交验\]\([^)]+\)", "", text)
    elif src_rel == "立学/立学总纲.md":
        text = re.sub(r"查用、审定与技能启用分别按\[接入与维护\]\([^)]+\)核定。", "", text)
    elif src_rel == "立学/诸学总图.md":
        text = re.sub(r"，技能状态查\[实际登记\]\([^)]+\)", "", text)
    elif src_rel == "立学/体系的分合与发展.md":
        text = re.sub(r"　·　\[书系现行维护办法\]\([^)]+\)", "", text)
        text = re.sub(r"试将总仓一条共同判准", "试将书系一条共同判准", text)
        text = re.sub(r"已有原著和技能的具体接入、撤回及恢复，依\[接入与维护\]\([^)]+\)。", "", text)
    elif src_rel == "立学/知识体系的建设与发展.md":
        text = re.sub(r"\[接入、停用和恢复\]\([^)]+\) · ", "", text)
        text = re.sub(r"\[试用与反证\]\([^)]+\) · ", "", text)

    # Rewrite all markdown links [label](href)
    def repl_link(m: re.Match[str]) -> str:
        label, href = m.group(1), m.group(2)
        resolved = resolve_doc_link(src_rel, href, label)
        if resolved is None:
            return label
        return f"[{label}]({resolved})"

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)

    # Clean up orphan separator dots if a breadcrumb link was removed
    text = re.sub(r"\n{3,}", "\n\n", text).strip()

    # Extract all cross-book shorthand citations mentioned in this doc for backlinks!
    found_refs: list[str] = []
    for m in re.finditer(r"([统存主真社价知研共中文表])\s*(\d+\.\d+)", text):
        gid = f"{m.group(1)}:{m.group(2)}"
        if gid in valid_global_ids and gid not in found_refs:
            found_refs.append(gid)
    return text, found_refs


# ---------------------------------------------------------------------------
# 7. Layered Tree+Web Topology Builder (Clean, Deterministic, Clearer than ISMISM)
# ---------------------------------------------------------------------------


def build_topology(
    books_full: dict[str, dict[str, Any]],
    concepts_shared: list[dict[str, Any]],
    eight_fields: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build the 4-layer directed Tree+Web topology with explicit derive/concept/revise edges."""

    # Map the 8 specialized fields from 互证与改判 to the 5 reserved divisions (and 2 built divisions)
    field_by_name = {f["name"]: f for f in eight_fields}

    reserved_divisions = [
        {
            "id": "div-form",
            "title": "形式与结构",
            "status": "reserved",
            "layer": 3,
            "question": "依给定关系能推出什么，怎样证明？",
            "subfields": [
                {"name": "数学与结构", "question": "数量、空间、次序、变换和结构怎样确定？何种性质在变换下保持？", "connects": "物理建模须说明现实的什么量服从所选结构，哲学须说明数学对象和证明的地位。"},
                {"name": "逻辑与证明", "question": "在何种语义和证明规则下，什么结论随前提成立？存在、构造、可能和矛盾怎样处理？", "connects": "古典、直觉主义、模态和容矛盾等逻辑的不同后果，要求哲学和计算各自申明所用的推法。"},
                {"name": "概率、统计与因果", "question": "样本使人知道什么？怎样根据观察分辨不同机制，估计改变条件的后果？", "connects": "实验设计、历史解释和制度评价分别要补入能识别其对象的根据。"},
                {"name": "信息、计算与系统", "question": "给定信息、时间、资源和交互方式，哪些问题可解，哪些变化可控？", "connects": "算法能否实际运行，分处行动的人能否共同办成一件事，都取决于现实中取得信息的条件。"},
            ],
            "upstreamRoots": ["roots-2", "roots-4", "practice-1", "practice-2"],
            "foundations": [],
            "bridgeConcepts": ["概念", "证明", "条件", "根据", "尺度", "因果", "模型选择"],
        },
        {
            "id": "div-nature",
            "title": "自然与生命",
            "status": "reserved",
            "layer": 3,
            "question": "自然怎样变化，生命如何发生、维持和演化？",
            "subfields": [
                {"name": "物质、时空与宇宙", "question": "从基本相互作用到物质结构、恒星和宇宙历史，哪些规律贯通尺度，哪些描述须重新建立？", "connects": "自然哲学接受具体理论和观测的约束。人类存续以前的历史自有研究价值。"},
                {"name": "地球与环境", "question": "岩石、水、大气和生物圈在不同时间尺度上如何作用？怎样从今天的痕迹重建从前的变化？", "connects": "对资源、区域历史和长期风险的判断，要接上自然过程的节律。"},
                {"name": "生命、演化与生态", "question": "个体怎样维持自身，种群和群落怎样变化，功能与适应如何解释？", "connects": "心灵与技术研究须重新分辨生物功能、设计目的和有意行动。"},
                {"name": "身体、疾病与照护", "question": "正常与病变如何分辨？身体状态、痛苦经验、照护条件和生活质量怎样相联？", "connects": "医学所能改变的状况与当事人值得过的生活，需要在具体处境中一同判断。"},
            ],
            "upstreamRoots": ["roots-1", "roots-2", "roots-3"],
            "foundations": [f for f in [field_by_name.get("生命、身体与感受")] if f],
            "bridgeConcepts": ["自然", "对象", "自我维持", "身体", "经验"],
        },
        {
            "id": "div-subject",
            "title": "主体与精神",
            "status": "reserved",
            "layer": 3,
            "question": "主体如何形成、分裂、欲望和行动？",
            "subfields": [
                {"name": "感知、心智与学习", "question": "感觉、动作、记忆、情绪、习惯与推理怎样组成能力？", "connects": "一次答对怎样归因，学习能否迁移，要求教育和人机协作给出不同的检验。"},
                {"name": "主体、欲望与无意识", "question": "人怎样经由他人、语言和认同取得自我关系？为什么会反复追求使自己受挫的东西？", "connects": "委托、消费和政治认同都须容纳当事人对自己所求的误认。具体成因待各自查证。"},
                {"name": "伦理与人生", "question": "爱、友谊、亲属、独处、承诺、衰老和死亡怎样进入一个人的好生活？", "connects": "劳动、技术和制度的得失，要经受当事人一生所珍视之物的衡量。"},
            ],
            "upstreamRoots": ["roots-1", "roots-3", "roots-6"],
            "foundations": [f for f in [field_by_name.get("爱欲经济")] if f],
            "bridgeConcepts": ["主体", "自我", "欲望", "剩余享乐", "享乐", "承认", "能指", "理想自我", "自我理想"],
        },
        {
            "id": "div-society",
            "title": "社会与历史",
            "status": "reserved",
            "layer": 3,
            "question": "人们怎样生产、维持和变革自己的社会关系？",
            "subfields": [
                {"name": "亲属、群体与组织", "question": "个体怎样结成家庭、社群、职业和组织？分工怎样形成资格、等级与服从？", "connects": "教育、研究和技术协作中的实际决定权常须另查非正式关系。"},
                {"name": "劳动、资本与社会再生产", "question": "劳动怎样组织，成果如何占有和分配，货币、资本、阶级和照料劳动怎样维持或改变社会关系？", "connects": "分析知识生产要追到设备、时间、数据、劳动和成果的支配权。"},
                {"name": "国家、法律与治理", "question": "公共权力怎样组织，怎样通过财政、行政、法律、教育和其他国家机构发生作用？", "connects": "大学、企业和社会团体具有哪些实际权限，需要查具体制度及其执行。"},
                {"name": "权力、意识形态与社会变革", "question": "何种社会关系取得正当性并持续再生产？冲突怎样引起改良、改革、革命或新秩序的形成？", "connects": "对一项制度能否改变的判断，须同时说明利益、认同、组织能力和历史条件。"},
                {"name": "历史、地域与世界关系", "question": "怎样说明一个具体社会的生成、不同文明的交往和冲突、国家间的依赖及世界秩序的变化？", "connects": "中国史、区域史和世界史能够改变关于国家、现代化、生产与社会形态的一般判断。"},
            ],
            "upstreamRoots": ["roots-1", "roots-5", "roots-6"],
            "foundations": [
                f for f in [
                    field_by_name.get("政治经济学批判"),
                    field_by_name.get("意识形态与社会精神分析"),
                    field_by_name.get("法、国家与政治"),
                ] if f
            ],
            "bridgeConcepts": ["劳动", "剩余价值", "再生产", "异化", "历史主体", "话语", "共同自由", "学术共同体"],
        },
        {
            "id": "div-world",
            "title": "具体世界与共同生活",
            "status": "reserved",
            "layer": 3,
            "question": "多种关系怎样在同一处境中共同发生作用，给人以哪些选择？",
            "subfields": [
                {"name": "一个自然过程", "question": "同一痕迹究竟来自一次事件，还是几种过程在时间上的叠加？", "connects": "地球史、气候变动、物种与栖息地的共同变迁。"},
                {"name": "一个时代和地方", "question": "自然条件、技术、生产关系、国家与文化怎样在此处组成这一局势？", "connects": "中国社会的历史形成与当代处境、他国与地域、世界体系。"},
                {"name": "一种制度", "question": "制度的公开目的、实际运行及其再生产的条件为何相合或相悖？谁能改变它？", "connects": "大学、劳动市场、家庭、医疗、司法、公共平台。"},
                {"name": "一项共同事业", "question": "同一成果怎样改变参与者下一次合作、退出和选择方向的能力？", "connects": "研究组织、工程建设、艺术生产、公共教育。"},
                {"name": "一个人的一生", "question": "同一选择怎样影响所爱之人、谋生的条件、可用的时间和企望的生活？当事人为何愿意承担这种取舍？", "connects": "生计、职业、亲密关系、教养、疾病、衰老和死亡。"},
            ],
            "upstreamRoots": ["roots-1", "roots-5", "roots-6", "practice-3", "expr-5"],
            "foundations": [],
            "bridgeConcepts": ["实践", "共同自由", "对象化", "客体化", "主体化", "人工智能体"],
            "featuredQuestion": "人何以拿自己反对的尺度衡量自己？谁评得准、谁有权定夺、谁的认可又是当事人最想得到的——三者何以落在同一处，又怎样分开？",
        },
    ]

    # Built divisions also carry reserved sibling directions and specialized-field foundations per 诸学总图.md
    built_division_extensions = [
        {
            "division": "语言、文化与艺术",
            "activeSeries": "表达与传播（Ⅰ 中、Ⅱ 文、Ⅲ 视、Ⅳ 公、Ⅴ 表）",
            "foundations": [
                f for f in [
                    field_by_name.get("语言、符号与意义"),
                    field_by_name.get("审美、形式与艺术"),
                ] if f
            ],
            "reservedDirections": [
                {"name": "语言、符号与交往", "question": "指称、意义、语法和语境怎样使表达、误解、承诺和争论成为可能？"},
                {"name": "美学与鉴赏", "question": "形式、感受和判断怎样相联？人为什么能就美发生有理由的争论？"},
                {"name": "艺术与创作", "question": "音乐、诗、叙事、绘画、建筑、表演和影像各凭什么材料与形式创造经验？"},
                {"name": "宗教、仪式与信仰", "question": "人怎样理解神圣、苦难、救赎和终极关怀？仪式如何组织生活？"},
                {"name": "记忆、诠释与传统", "question": "文本、器物与习俗怎样被保存、解释、遗忘和重建？"},
            ],
        },
        {
            "division": "知识、技术与创造",
            "activeSeries": "知识与实践（Ⅰ 知、Ⅱ 研、Ⅲ 共）",
            "foundations": [f for f in [field_by_name.get("技术与智能")] if f],
            "reservedDirections": [
                {"name": "技术、工程与生产", "question": "怎样把一种可理解的关系造成能长期工作的事物和生产条件？怎样辨明失效、耗费和外部后果？"},
                {"name": "教育、教养与人的发展", "question": "一个人怎样学会判断，形成趣味、品格和独立研究的能力？谁能改变教育的目的？"},
            ],
        },
    ]

    # Nodes for the Layered Tree+Web Map (deterministic coordinates in a 1200 x 820 viewBox!)
    nodes: list[dict[str, Any]] = [
        # Layer 0: Root
        {
            "id": "root-plan",
            "label": "立学总纲与基本立场",
            "short": "总纲",
            "code": "纲",
            "layer": 0,
            "kind": "root",
            "status": "active",
            "x": 600,
            "y": 64,
            "href": "/lixue/doc/plan/",
            "question": "我们怎样认识这个世界，怎样成为今天的我们，又怎样共同掌握自己创造的力量？",
        },
        # Layer 1: Fundamental Philosophy (统论中心 + 五大支柱 + 附篇)
        {"id": "roots-1", "label": "现实的自我规定", "short": "统论 Ⅰ", "code": "统", "layer": 1, "kind": "root-book", "status": "active", "x": 600, "y": 176, "href": "/lixue/t/roots-1/", "question": books_full["roots-1"]["question"]},
        {"id": "roots-2", "label": "存在与概念", "short": "存 Ⅱ", "code": "存", "layer": 1, "kind": "root-book", "status": "active", "x": 140, "y": 286, "href": "/lixue/t/roots-2/", "question": books_full["roots-2"]["question"]},
        {"id": "roots-3", "label": "主体的形成", "short": "主 Ⅲ", "code": "主", "layer": 1, "kind": "root-book", "status": "active", "x": 365, "y": 286, "href": "/lixue/t/roots-3/", "question": books_full["roots-3"]["question"]},
        {"id": "roots-4", "label": "认识与真理", "short": "真 Ⅳ", "code": "真", "layer": 1, "kind": "root-book", "status": "active", "x": 590, "y": 286, "href": "/lixue/t/roots-4/", "question": books_full["roots-4"]["question"]},
        {"id": "roots-5", "label": "社会的生产与人的自由", "short": "社 Ⅴ", "code": "社", "layer": 1, "kind": "root-book", "status": "active", "x": 820, "y": 286, "href": "/lixue/t/roots-5/", "question": books_full["roots-5"]["question"]},
        {"id": "roots-6", "label": "价值与自由", "short": "价 Ⅵ", "code": "价", "layer": 1, "kind": "root-book", "status": "active", "x": 1055, "y": 286, "href": "/lixue/t/roots-6/", "question": books_full["roots-6"]["question"]},
        {"id": "appendix-1", "label": "独任与自由", "short": "附篇 1", "code": "合", "layer": 1, "kind": "synthesis", "status": "active", "x": 945, "y": 374, "href": "/lixue/doc/appendix-1/", "question": "共同生活有赖于一人时，谁决定去留、谁承担停手损失，决定支配的方向。"},
        # Layer 2: Developed Disciplines & Cross-Branch Syntheses
        {"id": "practice-1", "label": "知识体系的建构与发展", "short": "知 Ⅰ", "code": "知", "layer": 2, "kind": "discipline-book", "status": "active", "x": 150, "y": 488, "href": "/lixue/t/practice-1/", "question": books_full["practice-1"]["question"]},
        {"id": "practice-2", "label": "科学研究与工程建构", "short": "研 Ⅱ", "code": "研", "layer": 2, "kind": "discipline-book", "status": "active", "x": 345, "y": 488, "href": "/lixue/t/practice-2/", "question": books_full["practice-2"]["question"]},
        {"id": "practice-3", "label": "人与智能体的共同实践", "short": "共 Ⅲ", "code": "共", "layer": 2, "kind": "discipline-book", "status": "active", "x": 545, "y": 488, "href": "/lixue/t/practice-3/", "question": books_full["practice-3"]["question"]},
        {"id": "expr-5", "label": "表达的一般理论", "short": "表 Ⅴ", "code": "表", "layer": 2, "kind": "discipline-book", "status": "active", "x": 865, "y": 462, "href": "/lixue/t/expr-5/", "question": books_full["expr-5"]["question"]},
        {"id": "expr-1", "label": "中文表达", "short": "中 Ⅰ", "code": "中", "layer": 2, "kind": "discipline-book", "status": "active", "x": 765, "y": 552, "href": "/lixue/t/expr-1/", "question": books_full["expr-1"]["question"]},
        {"id": "expr-2", "label": "学术论文写作", "short": "文 Ⅱ", "code": "文", "layer": 2, "kind": "discipline-book", "status": "active", "x": 965, "y": 552, "href": "/lixue/t/expr-2/", "question": books_full["expr-2"]["question"]},
        {"id": "expr-3", "label": "学术视觉呈现", "short": "视 Ⅲ", "code": "视", "layer": 2, "kind": "discipline-book", "status": "active", "x": 765, "y": 624, "href": "/lixue/t/expr-3/", "question": books_full["expr-3"]["question"]},
        {"id": "expr-4", "label": "公共传播", "short": "公 Ⅳ", "code": "公", "layer": 2, "kind": "discipline-book", "status": "active", "x": 965, "y": 624, "href": "/lixue/t/expr-4/", "question": books_full["expr-4"]["question"]},
        {"id": "topic-academy", "label": "学术共同体", "short": "合论", "code": "学", "layer": 2, "kind": "synthesis", "status": "active", "x": 450, "y": 592, "href": "/lixue/doc/topic-academy/", "question": "概念何以必须继续展开？学术共同体如何维持或损害它所承认的原则？"},
        {"id": "topic-cross", "label": "诸书互校与回审", "short": "互校", "code": "校", "layer": 2, "kind": "synthesis", "status": "active", "x": 230, "y": 592, "href": "/lixue/doc/topic-cross-check/", "question": "同一个判断换一处条件在哪里变了意思？反例如何改写旧稿？"},
        # Layer 3: Reserved Future Divisions (Five Remaining Divisions of 八学部)
        {"id": "div-form", "label": "形式与结构", "short": "留位", "code": "形", "layer": 3, "kind": "reserved", "status": "reserved", "x": 135, "y": 736, "href": "/lixue/div/div-form/", "question": reserved_divisions[0]["question"]},
        {"id": "div-nature", "label": "自然与生命", "short": "留位", "code": "然", "layer": 3, "kind": "reserved", "status": "reserved", "x": 365, "y": 736, "href": "/lixue/div/div-nature/", "question": reserved_divisions[1]["question"]},
        {"id": "div-subject", "label": "主体与精神", "short": "留位", "code": "神", "layer": 3, "kind": "reserved", "status": "reserved", "x": 600, "y": 736, "href": "/lixue/div/div-subject/", "question": reserved_divisions[2]["question"]},
        {"id": "div-society", "label": "社会与历史", "short": "留位", "code": "史", "layer": 3, "kind": "reserved", "status": "reserved", "x": 835, "y": 736, "href": "/lixue/div/div-society/", "question": reserved_divisions[3]["question"]},
        {"id": "div-world", "label": "具体世界与共同生活", "short": "留位", "code": "世", "layer": 3, "kind": "reserved", "status": "reserved", "x": 1065, "y": 736, "href": "/lixue/div/div-world/", "question": reserved_divisions[4]["question"]},
    ]

    # Explicit typed edges:
    # 1. derive (实线：向下展开 / 从根分化 / 演绎支撑)
    # 2. revise (朱砂回线：专学与反例回改上游根本哲学)
    # 3. concept (青虚线：自动统计的强跨卷概念互通边)
    edges: list[dict[str, Any]] = [
        # Root -> 统论 -> 五支柱
        {"from": "root-plan", "to": "roots-1", "type": "derive", "label": "以基本立场与核心五问立定统论"},
        {"from": "roots-1", "to": "roots-2", "type": "derive", "label": "由同一活动分出存在与概念之问"},
        {"from": "roots-1", "to": "roots-3", "type": "derive", "label": "分出主体如何形成与分裂之问"},
        {"from": "roots-1", "to": "roots-4", "type": "derive", "label": "分出何以得真与改错条件之问"},
        {"from": "roots-1", "to": "roots-5", "type": "derive", "label": "分出社会再生产与共同掌握之问"},
        {"from": "roots-1", "to": "roots-6", "type": "derive", "label": "分出价值、义务与共同自由之问"},
        {"from": "roots-5", "to": "appendix-1", "type": "derive", "label": "生产与分工条件下的独任结构"},
        {"from": "roots-6", "to": "appendix-1", "type": "derive", "label": "未许诺义务、解除独任与离开自由"},
        # 哲学根基 -> 已成诸学干支
        {"from": "roots-2", "to": "practice-1", "type": "derive", "label": "概念规定与根据支撑知识体系建构"},
        {"from": "roots-4", "to": "practice-1", "type": "derive", "label": "求真、证成与复查条件支撑体系保存"},
        {"from": "roots-4", "to": "practice-2", "type": "derive", "label": "经验检验、反例与因果识别"},
        {"from": "roots-2", "to": "practice-2", "type": "derive", "label": "对象的同一、尺度与模型构造"},
        {"from": "roots-3", "to": "practice-3", "type": "derive", "label": "主体位置、委托与人工能动性边界"},
        {"from": "roots-5", "to": "practice-3", "type": "derive", "label": "分工、劳动与共同生产力支配权"},
        {"from": "roots-6", "to": "practice-3", "type": "derive", "label": "分工、责任与个人成长的选择权"},
        {"from": "roots-3", "to": "expr-5", "type": "derive", "label": "言说主体、他者欲望与相互承认"},
        {"from": "roots-5", "to": "expr-5", "type": "derive", "label": "话语、听众生产与客体化尺度"},
        {"from": "roots-6", "to": "expr-5", "type": "derive", "label": "审美形式、思想之美与改定尺度的自由"},
        # 表达一般理论 -> 表达四专论
        {"from": "expr-5", "to": "expr-1", "type": "derive", "label": "汉语成意、留两解与风格创造"},
        {"from": "expr-5", "to": "expr-2", "type": "derive", "label": "作者判断、同行承认与作品自立"},
        {"from": "expr-5", "to": "expr-3", "type": "derive", "label": "视觉语法、高级感四层本体与论文/演示双载体转换"},
        {"from": "roots-4", "to": "expr-3", "type": "derive", "label": "视觉证据映射链、不可恢复性与反例自审"},
        {"from": "roots-6", "to": "expr-3", "type": "derive", "label": "形式必然、秩序之美与证据正当优先律"},
        {"from": "practice-2", "to": "expr-3", "type": "derive", "label": "实验度量、统计推断与可复现制图链"},
        {"from": "expr-5", "to": "expr-4", "type": "derive", "label": "个人公共传播、注意可见与五媒介实战"},
        {"from": "roots-5", "to": "expr-4", "type": "derive", "label": "平台设施、流量现实抽象与个人持续生产底账"},
        {"from": "roots-6", "to": "expr-4", "type": "derive", "label": "表达主权、真担责更正与反媚俗底线"},
        # 跨支合论
        {"from": "practice-1", "to": "topic-academy", "type": "derive", "label": "复查之力与知识公共性"},
        {"from": "practice-2", "to": "topic-academy", "type": "derive", "label": "研究议程与仪器配置"},
        {"from": "expr-2", "to": "topic-academy", "type": "derive", "label": "同行评审、署名与论学关系"},
        {"from": "roots-5", "to": "topic-academy", "type": "derive", "label": "评价制度改变下一轮研究条件"},
        {"from": "practice-1", "to": "topic-cross", "type": "derive", "label": "前提撤回与删省界限互校"},
        {"from": "practice-3", "to": "topic-cross", "type": "derive", "label": "告知守密与紧迫义务互校"},
        # 哲学根基 -> 五个往后留位学部
        {"from": "roots-2", "to": "div-form", "type": "derive", "label": "形式结构、证明与必然性的本体地位〔留位〕"},
        {"from": "practice-1", "to": "div-form", "type": "derive", "label": "公理体系与形式推演〔留位〕"},
        {"from": "roots-2", "to": "div-nature", "type": "derive", "label": "自然的先在与自然史〔留位〕"},
        {"from": "roots-3", "to": "div-nature", "type": "derive", "label": "生命、身体与切身感受的界限〔留位〕"},
        {"from": "roots-3", "to": "div-subject", "type": "derive", "label": "无意识、欲望、重复与爱欲经济学起点〔留位〕"},
        {"from": "roots-6", "to": "div-subject", "type": "derive", "label": "伦理与人生的善〔留位〕"},
        {"from": "roots-5", "to": "div-society", "type": "derive", "label": "政治经济学批判、意识形态批判与国家〔留位〕"},
        {"from": "roots-1", "to": "div-world", "type": "derive", "label": "多关系在同一处境相遇的合论起点〔留位〕"},
        {"from": "roots-6", "to": "div-world", "type": "derive", "label": "共同事业与一生取舍〔留位〕"},
        # 逆向改判边（revise：专学与反例迫使上游根本哲学改说！）
        {"from": "topic-cross", "to": "roots-2", "type": "revise", "label": "山脉隆起与学派承继反例，收准《存在与概念》1.1 开篇"},
        {"from": "topic-cross", "to": "roots-5", "type": "revise", "label": "两部类实物余量反验，修订《社会》8.16 与再生产论证"},
        {"from": "practice-3", "to": "roots-6", "type": "revise", "label": "举手开门与毕生自立之别，细化《价值与自由》12.5/12.14 极限义务"},
        {"from": "practice-2", "to": "roots-6", "type": "revise", "label": "换证与限制转构造，推动《价值与自由》6.10 补立思想之美"},
        {"from": "expr-2", "to": "expr-5", "type": "revise", "label": "论文 17.2 荐一法与列全名单之别，推动《表达一般理论》21 章推广"},
        {"from": "practice-3", "to": "roots-3", "type": "revise", "label": "同步配合与径办分界，促使《主体的形成》14.2 兼收同时与相继配合、16.3 划定交还边界，并反查主体与支配权之别"},
        {"from": "expr-1", "to": "div-world", "type": "derive", "label": "称谓传给第三人与评判权相遇，引出“人何以拿反对的尺度衡量自己”〔留位〕"},
    ]

    # Auto-derive top cross-book concept bridges (ordered upstream -> downstream by ACTIVE_BOOKS order)
    slug_order = {b["slug"]: b["order"] for b in ACTIVE_BOOKS}
    pair_concepts: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    for c in concepts_shared:
        slugs = [occ["bookSlug"] for occ in c["books"]]
        for idx_a in range(len(slugs)):
            for idx_b in range(idx_a + 1, len(slugs)):
                sa, sb = slugs[idx_a], slugs[idx_b]
                pair = (sa, sb) if slug_order[sa] <= slug_order[sb] else (sb, sa)
                pair_concepts[pair].append(c["term"])

    for (a, b), shared_list in sorted(pair_concepts.items(), key=lambda kv: -len(kv[1])):
        if len(shared_list) >= 5:
            edges.append(
                {
                    "from": a,
                    "to": b,
                    "type": "concept",
                    "weight": len(shared_list),
                    "concepts": shared_list[:12],
                    "label": f"互通概念 {len(shared_list)} 项：" + "、".join(shared_list[:6]) + ("等" if len(shared_list) > 6 else ""),
                }
            )

    return {
        "viewBox": {"width": 1200, "height": 810},
        "layers": [
            {"id": 0, "title": "总根", "subtitle": "立学总纲与基本立场"},
            {"id": 1, "title": "哲学根基", "subtitle": "根本哲学统论 Ⅰ · 五大支柱 Ⅱ–Ⅵ · 附篇"},
            {"id": 2, "title": "已成诸学与合论", "subtitle": "知识与实践 · 表达与传播 · 跨支合论与互校"},
            {"id": 3, "title": "往后留位（五学部）", "subtitle": "八学部完整版图与八组专学理论基础起点"},
        ],
        "nodes": nodes,
        "edges": edges,
        "reservedDivisions": reserved_divisions,
        "builtDivisionExtensions": built_division_extensions,
    }


# ---------------------------------------------------------------------------
# 8. Main Compiler Entrypoint
# ---------------------------------------------------------------------------


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "books").mkdir(parents=True, exist_ok=True)

    math_sink: list[dict[str, Any]] = []
    books_full: dict[str, dict[str, Any]] = {}
    books_catalog: list[dict[str, Any]] = []

    print(f"[1/7] Parsing {len(ACTIVE_BOOKS)} active books (TeX + TSV + 原典题录)...")
    for meta in ACTIVE_BOOKS:
        full_book, cat_entry = compile_book(meta, math_sink)
        books_full[meta["slug"]] = full_book
        books_catalog.append(cat_entry)
        (OUT_DIR / "books" / f"{meta['slug']}.json").write_text(
            json.dumps(full_book, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )
    # Append 2 frozen stubs cleanly
    for fm in FROZEN_BOOKS:
        books_catalog.append(fm)

    # Global lookup of all valid atomic globalIds
    valid_global_ids: set[str] = set()
    node_meta_map: dict[str, dict[str, Any]] = {}
    for slug, fb in books_full.items():
        for r in fb["resultsIndex"]:
            valid_global_ids.add(r["globalId"])
            node_meta_map[r["globalId"]] = {
                "globalId": r["globalId"],
                "bookSlug": slug,
                "bookTitle": fb["title"],
                "code": fb["code"],
                "id": r["id"],
                "chapter": r["chapter"],
                "kind": r["kind"],
                "group": r["group"],
                "title": r["title"],
                "plain": r["plain"],
                "href": f"/lixue/t/{slug}/{r['chapter']:02d}/#r{r['id']}",
            }

    print("[2/7] Parsing 附篇 1《独任与自由》 & 《学问归谁掌握》...")
    xsee_5 = {
        "1": ("存", "roots-2"),
        "2": ("主", "roots-3"),
        "3": ("真", "roots-4"),
        "4": ("社", "roots-5"),
        "5": ("价", "roots-6"),
    }
    xsee_8 = {
        "1": ("存", "roots-2"),
        "2": ("主", "roots-3"),
        "3": ("真", "roots-4"),
        "4": ("社", "roots-5"),
        "5": ("知", "practice-1"),
        "6": ("共", "practice-3"),
        "7": ("研", "practice-2"),
        "8": ("文", "expr-2"),
    }
    appendix_1 = parse_joint_tex(
        "专题/根本哲学联读/附篇1　独任与自由/独任与自由.tex",
        "appendix-1",
        "合",
        "附篇 1　独任与自由",
        "根本哲学合论",
        xsee_5,
        math_sink,
    )
    essay_academy = parse_joint_tex(
        "专题/学术共同体/学问归谁掌握.tex",
        "essay-academy",
        "学",
        "学问归谁掌握",
        "学术共同体合论",
        xsee_8,
        math_sink,
    )
    for jdoc in (appendix_1, essay_academy):
        for cl in jdoc["claimsIndex"]:
            valid_global_ids.add(cl["globalId"])
            node_meta_map[cl["globalId"]] = {
                "globalId": cl["globalId"],
                "bookSlug": jdoc["slug"],
                "bookTitle": jdoc["title"],
                "code": jdoc["code"],
                "id": cl["id"],
                "chapter": 1,
                "kind": cl["kind"],
                "group": cl["group"],
                "title": cl["title"],
                "plain": cl["plain"],
                "href": f"/lixue/doc/{jdoc['slug']}/#r{cl['id']}",
            }

    print("[3/7] Building 132 cross-book concept genealogies & 798 glossary...")
    term_map: dict[str, dict[str, list[dict[str, Any]]]] = collections.defaultdict(
        lambda: collections.defaultdict(list)
    )
    for meta in ACTIVE_BOOKS:
        fb = books_full[meta["slug"]]
        for occ in fb["termOccurrences"]:
            term_map[occ["term"]][meta["slug"]].append(occ)

    book_order = {b["slug"]: b["order"] for b in ACTIVE_BOOKS}
    concepts_shared: list[dict[str, Any]] = []
    glossary_all: list[dict[str, Any]] = []

    for term, by_book in sorted(term_map.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        ordered_books = []
        for bslug in sorted(by_book.keys(), key=lambda s: book_order[s]):
            fb = books_full[bslug]
            occs = by_book[bslug]
            # Prefer Result occurrences over prose occurrences for clean primary definition
            primary = next((o for o in occs if o["kind"] != "正文"), occs[0])
            ordered_books.append(
                {
                    "bookSlug": bslug,
                    "bookCode": fb["code"],
                    "bookRoman": fb["roman"],
                    "bookTitle": fb["title"],
                    "series": fb["series"],
                    "layer": fb["layer"],
                    "primaryId": primary["globalId"],
                    "primaryKind": primary["kind"],
                    "primaryTitle": primary["title"],
                    "primaryPlain": primary["plain"],
                    "href": (
                        f"/lixue/t/{bslug}/{primary['chapter']:02d}/#r{primary['globalId'].split(':', 1)[1]}"
                        if primary["kind"] != "正文"
                        else f"/lixue/t/{bslug}/{primary['chapter']:02d}/"
                    ),
                    "occurrences": [
                        {"globalId": o["globalId"], "chapter": o["chapter"], "kind": o["kind"], "title": o["title"]}
                        for o in occs
                    ],
                }
            )
        entry = {
            "term": term,
            "bookCount": len(ordered_books),
            "occurrenceCount": sum(len(b["occurrences"]) for b in ordered_books),
            "isShared": len(ordered_books) >= 2,
            "books": ordered_books,
        }
        glossary_all.append(entry)
        if entry["isShared"]:
            concepts_shared.append(entry)

    print("[4/7] Aggregating primary works & thinker dialogues...")
    works_agg: dict[str, dict[str, Any]] = {}
    thinkers_agg: dict[str, list[str]] = collections.defaultdict(list)
    internal_bib_edges: list[dict[str, str]] = []
    for meta in ACTIVE_BOOKS:
        fb = books_full[meta["slug"]]
        for bib in fb["bibliography"]:
            if bib.get("internalSlug"):
                internal_bib_edges.append(
                    {
                        "from": meta["slug"],
                        "to": bib["internalSlug"],
                        "key": bib["key"],
                        "note": bib["note"],
                    }
                )
                continue
            wname = bib["work"]
            if wname.startswith("《"):
                author = "古典典籍与文献"
            else:
                m_auth = re.match(r"^([^《，,（(]+)", wname)
                author = m_auth.group(1).strip() if m_auth else "其他"
            if wname not in works_agg:
                works_agg[wname] = {"work": wname, "author": author, "citations": []}
                thinkers_agg[author].append(wname)
            works_agg[wname]["citations"].append(
                {
                    "bookSlug": meta["slug"],
                    "bookCode": fb["code"],
                    "bookTitle": fb["title"],
                    "key": bib["key"],
                    "note": bib["note"],
                    "url": bib["url"],
                    "places": fb["sourceOccurrences"].get(bib["key"], []),
                }
            )
    works_list = sorted(works_agg.values(), key=lambda w: (-len(w["citations"]), w["work"]))
    thinkers_list = [
        {
            "author": auth,
            "workCount": len(wnames),
            "citationCount": sum(len(works_agg[w]["citations"]) for w in wnames),
            "works": sorted(wnames),
        }
        for auth, wnames in sorted(
            thinkers_agg.items(),
            key=lambda kv: (-sum(len(works_agg[w]["citations"]) for w in kv[1]), kv[0]),
        )
    ]

    print("[5/7] Parsing comparisons (六书对读 30 · 互证与改判 12 · 五部合读 32) & public docs...")
    six_book_comp = parse_six_book_comparison()
    twelve_pairs, eight_fields = parse_twelve_correspondences_and_eight_fields()
    thirty_two_joint = parse_thirty_two_joint_questions()

    docs_out: list[dict[str, Any]] = []
    doc_refs_map: dict[str, list[str]] = {}
    for d in PUBLIC_DOCS:
        raw_md = (BOOKS_ROOT / d["relPath"]).read_text(encoding="utf-8")
        sanitized, refs = sanitize_public_markdown(d["relPath"], raw_md, valid_global_ids)
        docs_out.append(
            {
                "slug": d["slug"],
                "title": d["title"],
                "group": d["group"],
                "epistemicStatus": d["epistemicStatus"],
                "markdown": sanitized,
                "refs": refs,
            }
        )
        doc_refs_map[d["slug"]] = refs

    # Add structured joint TeX essays into docs bundle
    docs_bundle = {
        "markdownDocs": docs_out,
        "jointTexDocs": [appendix_1, essay_academy],
    }

    print("[6/7] Computing global reverse-dependency index (波及 →) & Layered Tree+Web topology...")
    backlinks: dict[str, list[dict[str, str]]] = collections.defaultdict(list)

    def add_bl(target_gid: str, source_gid: str, source_label: str, href: str, rel_type: str) -> None:
        if target_gid == source_gid or target_gid not in valid_global_ids:
            return
        lst = backlinks[target_gid]
        if not any(x["from"] == source_gid and x["rel"] == rel_type for x in lst):
            lst.append({"from": source_gid, "label": source_label, "href": href, "rel": rel_type})

    # Intra-book \res and 参读
    for slug, fb in books_full.items():
        for r in fb["resultsIndex"]:
            src_gid = r["globalId"]
            src_label = f"{fb['code']} {r['id']} · {r['title']}"
            src_href = f"/lixue/t/{slug}/{r['chapter']:02d}/#r{r['id']}"
            for tgt in r["refs"]:
                add_bl(tgt, src_gid, src_label, src_href, "deduce")
            for tgt in r["related"]:
                add_bl(tgt, src_gid, src_label, src_href, "related")

    # Joint TeX \xsee
    for jdoc in (appendix_1, essay_academy):
        for cl in jdoc["claimsIndex"]:
            src_gid = cl["globalId"]
            src_label = f"{jdoc['title']} {cl['id']} · {cl['title']}"
            src_href = f"/lixue/doc/{jdoc['slug']}/#r{cl['id']}"
            for tgt in cl["refs"]:
                add_bl(tgt, src_gid, src_label, src_href, "cross")
        for sec in jdoc["sections"]:
            for blk in sec["blocks"]:
                if blk["type"] == "paragraph":
                    for tgt in blk.get("refs", []):
                        add_bl(tgt, jdoc["slug"], jdoc["title"], f"/lixue/doc/{jdoc['slug']}/", "cross")

    # Public docs cross-book citations
    for d in docs_out:
        for tgt in d["refs"]:
            add_bl(tgt, f"doc:{d['slug']}", d["title"], f"/lixue/doc/{d['slug']}/", "doc")

    topology = build_topology(books_full, concepts_shared, eight_fields)

    # Compact search index for client-side instant lookup
    search_items = {
        "nodes": [
            {
                "globalId": v["globalId"],
                "bookSlug": v["bookSlug"],
                "code": v["code"],
                "id": v["id"],
                "kind": v["kind"],
                "title": v["title"],
                "snippet": v["plain"][:96],
                "href": v["href"],
            }
            for v in node_meta_map.values()
        ],
        "terms": [
            {"term": g["term"], "bookCount": g["bookCount"], "isShared": g["isShared"], "primary": g["books"][0]["primaryTitle"]}
            for g in glossary_all
        ],
        "tasks": [
            {
                "bookSlug": fb["slug"],
                "bookCode": fb["code"],
                "bookTitle": fb["title"],
                "question": t["question"],
                "targets": t["targets"],
            }
            for fb in books_full.values()
            for t in fb["tasks"]
        ],
        "works": [
            {"work": w["work"], "author": w["author"], "count": len(w["citations"])}
            for w in works_list
        ],
    }

    print("[7/7] Writing Lixue IR JSON bundles & running built-in leak audit...")
    payloads = {
        "books.json": books_catalog,
        "topology.json": topology,
        "concepts.json": {"shared": concepts_shared, "all": glossary_all},
        "sources.json": {
            "works": works_list,
            "thinkers": thinkers_list,
            "internalCrossCitations": internal_bib_edges,
        },
        "comparisons.json": {
            "sixBookQuestions": six_book_comp,
            "twelveCorrespondences": twelve_pairs,
            "eightFields": eight_fields,
            "thirtyTwoJoint": thirty_two_joint,
        },
        "docs.json": docs_bundle,
        "backlinks.json": dict(backlinks),
        "search-index.json": search_items,
        "math-audit.json": math_sink,
    }
    for fname, obj in payloads.items():
        (OUT_DIR / fname).write_text(
            json.dumps(obj, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )

    manifest = {
        "schemaVersion": 1,
        "activeBooks": len(ACTIVE_BOOKS),
        "frozenBooks": len(FROZEN_BOOKS),
        "chapters": sum(fb["stats"]["chapters"] for fb in books_full.values()),
        "results": sum(fb["stats"]["results"] for fb in books_full.values()),
        "jointClaims": appendix_1["claimCount"] + essay_academy["claimCount"],
        "tasks": sum(fb["stats"]["tasks"] for fb in books_full.values()),
        "syntheses": sum(fb["stats"]["syntheses"] for fb in books_full.values()),
        "uniqueTerms": len(glossary_all),
        "sharedConcepts": len(concepts_shared),
        "uniqueWorks": len(works_list),
        "internalCrossCitations": len(internal_bib_edges),
        "backlinkTargets": len(backlinks),
        "topologyNodes": len(topology["nodes"]),
        "topologyEdges": len(topology["edges"]),
        "mathExpressions": len(math_sink),
        "publicDocs": len(docs_out) + 2,
    }
    (OUT_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # Compact client popover lookup (propositions + per-book primary sources)
    popover_payload = {
        "nodes": {
            gid: {
                "c": v["code"],
                "id": v["id"],
                "t": v["title"],
                "k": v["kind"],
                "g": v["group"],
                "b": v["bookTitle"],
                "s": v["plain"][:200],
                "h": v["href"],
            }
            for gid, v in node_meta_map.items()
        },
        "sources": {
            f"{slug}:{bib['key']}": {
                "w": bib["work"],
                "n": bib["note"],
                "u": bib.get("url", ""),
                "i": bib.get("internalSlug", ""),
            }
            for slug, fb in books_full.items()
            for bib in fb["bibliography"]
        },
    }

    PUBLIC_DATA_DIR.mkdir(parents=True, exist_ok=True)
    (PUBLIC_DATA_DIR / "search-index.json").write_text(
        json.dumps(search_items, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    (PUBLIC_DATA_DIR / "popovers.json").write_text(
        json.dumps(popover_payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # Built-in zero-leak assertion across EVERY emitted file in OUT_DIR & PUBLIC_DATA_DIR!
    forbidden = re.compile(
        r"/home/|yxj-basis|yxj-wiki|ismism-system|05-system|01-wiki|03-library|04-archives|"
        r"接入与维护|著作与能力\.json|试用记录|书仓版次|06107d2|8a7b8c0|9e522d1|4223100|"
        r"df0ead13bed54ff7b792006e3e76ce55|主义主义库|本地对读|整理行号|"
        r"products_and_power|第 275 讲|第 289 讲|主义主义的取法|取回四部原案|修订与交验|交验与复算|九项追问与交验|总仓|"
        r"诸书互校\.py|深化复验\.py|复建校对\.py|断网查读\.py|异议\.py|反验\.py"
    )
    leaks: list[str] = []
    for jf in sorted(list(OUT_DIR.rglob("*.json")) + list(PUBLIC_DATA_DIR.rglob("*.json"))):
        txt = jf.read_text(encoding="utf-8")
        for m in forbidden.finditer(txt):
            snippet = txt[max(0, m.start() - 30) : min(len(txt), m.end() + 30)]
            leaks.append(f"{jf.relative_to(BLOG_ROOT)}: {m.group(0)!r} in {snippet!r}")
    if leaks:
        print("LEAK AUDIT FAILED:", file=sys.stderr)
        for lk in leaks[:20]:
            print("  -", lk, file=sys.stderr)
        return 2

    print("SYNC OK:", json.dumps(manifest, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
