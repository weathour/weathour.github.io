#!/usr/bin/env python3
"""Parity, link-integrity, topology, and zero-leak test suite for Lixue IR."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BLOG_ROOT = Path(__file__).resolve().parents[1]
BOOKS_ROOT = Path("/home/weathour/space/02-projects/books")
IR_DIR = BLOG_ROOT / "src/data/lixue"


class TestLixueIR(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads((IR_DIR / "manifest.json").read_text(encoding="utf-8"))
        cls.books_catalog = json.loads((IR_DIR / "books.json").read_text(encoding="utf-8"))
        cls.topology = json.loads((IR_DIR / "topology.json").read_text(encoding="utf-8"))
        cls.concepts = json.loads((IR_DIR / "concepts.json").read_text(encoding="utf-8"))
        cls.sources = json.loads((IR_DIR / "sources.json").read_text(encoding="utf-8"))
        cls.comparisons = json.loads((IR_DIR / "comparisons.json").read_text(encoding="utf-8"))
        cls.docs = json.loads((IR_DIR / "docs.json").read_text(encoding="utf-8"))
        cls.backlinks = json.loads((IR_DIR / "backlinks.json").read_text(encoding="utf-8"))
        cls.search_index = json.loads((IR_DIR / "search-index.json").read_text(encoding="utf-8"))
        cls.active_books = {
            b["slug"]: json.loads((IR_DIR / "books" / f"{b['slug']}.json").read_text(encoding="utf-8"))
            for b in cls.books_catalog
            if b["status"] == "active"
        }

    def test_exact_book_and_count_parity(self) -> None:
        self.assertEqual(self.manifest["activeBooks"], 14)
        self.assertEqual(self.manifest["frozenBooks"], 0)
        self.assertEqual(self.manifest["chapters"], 325)
        self.assertEqual(self.manifest["results"], 3646)
        self.assertEqual(self.manifest["jointClaims"], 26)
        self.assertGreaterEqual(self.manifest["sharedConcepts"], 137)
        self.assertGreaterEqual(self.manifest["uniqueTerms"], 1150)
        self.assertGreaterEqual(self.manifest["uniqueWorks"], 450)
        # Ensure frozen books have NO full book JSON exported
        for b in self.books_catalog:
            if b["status"] == "frozen":
                self.assertFalse((IR_DIR / "books" / f"{b['slug']}.json").exists())

    def test_every_active_book_matches_raw_tex_counts(self) -> None:
        rel_paths = {
            "roots-1": "哲学/根本哲学/Ⅰ　现实的自我规定",
            "roots-2": "哲学/根本哲学/Ⅱ　存在与概念",
            "roots-3": "哲学/根本哲学/Ⅲ　主体的形成",
            "roots-4": "哲学/根本哲学/Ⅳ　认识与真理",
            "roots-5": "哲学/根本哲学/Ⅴ　社会的生产与人的自由",
            "roots-6": "哲学/根本哲学/Ⅵ　价值与自由",
            "practice-1": "知识、技术与创造/知识与实践/Ⅰ　知识体系的建构与发展",
            "practice-2": "知识、技术与创造/知识与实践/Ⅱ　科学研究与工程建构",
            "practice-3": "知识、技术与创造/知识与实践/Ⅲ　人与智能体的共同实践",
            "expr-1": "语言、文化与艺术/表达与传播/Ⅰ　中文表达",
            "expr-2": "语言、文化与艺术/表达与传播/Ⅱ　学术论文写作",
            "expr-3": "语言、文化与艺术/表达与传播/Ⅲ　学术视觉呈现",
            "expr-4": "语言、文化与艺术/表达与传播/Ⅳ　公共传播",
            "expr-5": "语言、文化与艺术/表达与传播/Ⅴ　表达的一般理论",
        }
        for slug, rel in rel_paths.items():
            fb = self.active_books[slug]
            raw_dir = BOOKS_ROOT / "著作" / rel / "正文"
            tex_chaps = [p for p in raw_dir.glob("*.tex") if re.fullmatch(r"\d+", p.stem)]
            raw_results = sum(
                len(re.findall(r"\\Result\{[^{}]+\}\{[^{}]+\}", p.read_text(encoding="utf-8")))
                for p in tex_chaps
            )
            self.assertEqual(len(fb["chapters"]), len(tex_chaps), f"{slug} chapter count")
            self.assertEqual(len(fb["resultsIndex"]), raw_results, f"{slug} Result count")
            # Outline must have 32+ total items (ideas + subideas)
            outline_total = sum(1 + len(i["subideas"]) for i in fb["outline"])
            self.assertGreaterEqual(outline_total, 32, f"{slug} outline count")

    def test_no_raw_latex_prose_macros_leaked(self) -> None:
        raw_macro_pat = re.compile(
            r"\\(?:Result|Chapter|Sec|Plate|pref|toprule|midrule|bottomrule|res|term|src|proof|qed|chap|loc|xsee|claim|argue|done|idea|subidea|textit|textbf|texttt|footnote|href)\b"
        )
        bad = []
        for slug, fb in self.active_books.items():
            for ch in fb["chapters"]:
                for sec in ch["sections"]:
                    for blk in sec["blocks"]:
                        for field in ("html", "proofHtml"):
                            val = blk.get(field)
                            if not val:
                                continue
                            # Strip math data attributes before scanning prose HTML
                            cleaned = re.sub(r'<span class="lx-math-(?:inline|display)"[^>]*>.*?</span>', "", val, flags=re.S)
                            if raw_macro_pat.search(cleaned):
                                bad.append((slug, ch["number"], field, raw_macro_pat.findall(cleaned), cleaned[:120]))
        for jdoc in self.docs["jointTexDocs"]:
            for sec in jdoc["sections"]:
                for blk in sec["blocks"]:
                    for field in ("html", "proofHtml"):
                        val = blk.get(field)
                        if not val:
                            continue
                        cleaned = re.sub(r'<span class="lx-math-(?:inline|display)"[^>]*>.*?</span>', "", val, flags=re.S)
                        if raw_macro_pat.search(cleaned):
                            bad.append((jdoc["slug"], sec["id"], field, raw_macro_pat.findall(cleaned), cleaned[:120]))
        self.assertEqual(bad, [], f"Unparsed prose LaTeX macros found: {bad[:5]}")

    def test_twelve_diagrams_and_plates_embedded_as_svgs(self) -> None:
        expected = {
            "practice-2:32", "practice-3:27", "expr-2:25", "expr-5:10",
            "expr-3:p01", "expr-3:p02", "expr-3:p03", "expr-3:p04",
            "expr-3:p05", "expr-3:p06", "expr-3:p07", "expr-3:p08",
        }
        found = set()
        for slug, fb in self.active_books.items():
            for ch in fb["chapters"]:
                for sec in ch["sections"]:
                    for blk in sec["blocks"]:
                        if blk.get("type") == "diagram":
                            self.assertIn("<svg", blk["svg"])
                            found.add(blk["id"])
        self.assertEqual(found, expected)

    def test_topology_invariants_and_three_edge_families(self) -> None:
        node_ids = {n["id"] for n in self.topology["nodes"]}
        self.assertEqual(len(node_ids), len(self.topology["nodes"]), "Duplicate topology node IDs")
        self.assertEqual({n["layer"] for n in self.topology["nodes"]}, {0, 1, 2, 3})

        # 5 reserved divisions
        reserved = [n for n in self.topology["nodes"] if n["status"] == "reserved"]
        self.assertEqual(len(reserved), 5)
        self.assertEqual(len(self.topology["reservedDivisions"]), 5)
        for rd in self.topology["reservedDivisions"]:
            self.assertTrue(rd["subfields"], f"{rd['id']} missing subfields")
            self.assertTrue(rd["upstreamRoots"], f"{rd['id']} missing upstreamRoots")

        # All edge endpoints exist & all 3 edge types present
        edge_types = set()
        for e in self.topology["edges"]:
            self.assertIn(e["from"], node_ids, f"Invalid edge from={e['from']}")
            self.assertIn(e["to"], node_ids, f"Invalid edge to={e['to']}")
            edge_types.add(e["type"])
        self.assertEqual(edge_types, {"derive", "concept", "revise"})

    def test_theoretical_fidelity_correspondences_and_epistemic_statuses(self) -> None:
        # All 12 correspondences must pair transferable judgment WITH breaking condition!
        pairs = self.comparisons["twelveCorrespondences"]
        self.assertEqual(len(pairs), 12)
        for p in pairs:
            self.assertTrue(p["transferable"], f"Missing transferable in pair {p['number']}")
            self.assertTrue(p["breakingCondition"], f"Missing breakingCondition in pair {p['number']}")
        self.assertEqual(len(self.comparisons["sixBookQuestions"]), 30)
        self.assertEqual(len(self.comparisons["eightFields"]), 8)
        self.assertEqual(len(self.comparisons["thirtyTwoJoint"]), 32)

        # Archived discussion drafts must carry explicit discussion-draft epistemic status
        by_slug = {d["slug"]: d for d in self.docs["markdownDocs"]}
        self.assertEqual(by_slug["topic-subject-lacan"]["epistemicStatus"], "discussion-draft")
        self.assertEqual(by_slug["topic-subject-proposal"]["epistemicStatus"], "discussion-draft")

    def test_all_internal_lixue_links_resolve(self) -> None:
        valid_book_chaps = {
            (slug, ch["number"]) for slug, fb in self.active_books.items() for ch in fb["chapters"]
        }
        valid_doc_slugs = {d["slug"] for d in self.docs["markdownDocs"]} | {
            d["slug"] for d in self.docs["jointTexDocs"]
        }
        valid_div_ids = {d["id"] for d in self.topology["reservedDivisions"]}
        valid_terms = {g["term"] for g in self.concepts["all"]}

        def check_href(href: str, where: str) -> None:
            if not href.startswith("/lixue/"):
                return
            path_part = href.split("?", 1)[0].split("#", 1)[0]
            if path_part in ("/lixue/", "/lixue/compare/", "/lixue/concepts/", "/lixue/sources/"):
                return
            m_t = re.fullmatch(r"/lixue/t/([^/]+)/(?:(\d{2})/)?", path_part)
            if m_t:
                slug, ch_s = m_t.group(1), m_t.group(2)
                self.assertIn(slug, self.active_books, f"{where}: invalid book slug {href}")
                if ch_s:
                    self.assertIn((slug, int(ch_s)), valid_book_chaps, f"{where}: invalid chapter {href}")
                return
            m_d = re.fullmatch(r"/lixue/doc/([^/]+)/", path_part)
            if m_d:
                self.assertIn(m_d.group(1), valid_doc_slugs, f"{where}: invalid doc slug {href}")
                return
            m_div = re.fullmatch(r"/lixue/div/([^/]+)/", path_part)
            if m_div:
                self.assertIn(m_div.group(1), valid_div_ids, f"{where}: invalid div id {href}")
                return
            m_c = re.fullmatch(r"/lixue/c/([^/]+)/", path_part)
            if m_c:
                self.assertIn(m_c.group(1), valid_terms, f"{where}: invalid term {href}")
                return
            self.fail(f"{where}: unrecognized /lixue/ link format: {href}")

        for n in self.topology["nodes"]:
            check_href(n["href"], f"topology:{n['id']}")
        for d in self.docs["markdownDocs"]:
            for href in re.findall(r"\]\((/lixue/[^)]+)\)", d["markdown"]):
                check_href(href, f"doc:{d['slug']}")
        for c in self.concepts["shared"]:
            for b in c["books"]:
                check_href(b["href"], f"concept:{c['term']}")

    def test_zero_internal_leaks(self) -> None:
        forbidden = re.compile(
            r"/home/|yxj-basis|yxj-wiki|ismism-system|05-system|01-wiki|03-library|04-archives|"
            r"接入与维护|著作与能力\.json|试用记录|书仓版次|06107d2|8a7b8c0|9e522d1|4223100|"
            r"df0ead13bed54ff7b792006e3e76ce55|主义主义库|本地对读|整理行号|"
            r"products_and_power|第 275 讲|第 289 讲|主义主义的取法|取回四部原案|修订与交验|交验与复算|九项追问与交验|总仓|"
            r"诸书互校\.py|深化复验\.py|复建校对\.py|断网查读\.py|异议\.py|反验\.py"
        )
        for jf in sorted(IR_DIR.rglob("*.json")):
            txt = jf.read_text(encoding="utf-8")
            m = forbidden.search(txt)
            self.assertIsNone(m, f"Leak in {jf.name}: {m.group(0) if m else ''}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
