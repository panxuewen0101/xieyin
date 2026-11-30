#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 xieyin contributors
"""刮削脚本的解析行为测试（不联网）。

用法：
    python3 tools/test_scrape_parsing.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "src", "xieyin", "app", "xieyin", "scripts")
sys.path.insert(0, os.path.abspath(SCRIPTS))

import jav_scrape as j  # noqa: E402
import tmdb_scrape as t  # noqa: E402


class CodeOfTest(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(j.code_of("ABC-123-UC"), "ABC-123")

    def test_spaced(self):
        self.assertEqual(j.code_of("PRED- 566- UC"), "PRED-566")

    def test_suffix(self):
        self.assertEqual(j.code_of("VENX-282_FHD_CH"), "VENX-282")

    def test_digit_only(self):
        self.assertEqual(j.code_of("071518-714"), "071518-714")


    def test_at_prefix_code(self):
        self.assertEqual(j.code_of("kss55______cc@ROE-578"), "ROE-578")
        self.assertEqual(j.code_of("example.com@ABC-123.mp4"), "ABC-123")

    def test_at_group_is_not_code(self):
        self.assertEqual(j.code_of("Movie.2024@GROUP"), "")

    def test_no_code(self):
        self.assertEqual(j.code_of("演员名目录"), "")


class ParseActorsTest(unittest.TestCase):
    """多演员：JavBus 每个女优是一个 <div id="star_*">，块内还有 <li>。"""

    PAGE = """
<div id="star_aaa" class="star-box"><ul><li>
  <a href="/star/aaa"><img src="/pics/actress/aaa_a.jpg" title="演员A"></a>
  <div class="star-name"><a href="/star/aaa" title="演员A">演员A</a></div>
</li></div>
<div id="star_bbb" class="star-box"><ul><li>
  <a href="/star/bbb"><img src="/pics/actress/bbb_a.jpg" title="演员B"></a>
  <div class="star-name"><a href="/star/bbb" title="演员B">演员B</a></div>
</li></div>
</ul>
"""

    def test_all_star_blocks_are_kept(self):
        d = j.parse_page(self.PAGE)
        self.assertEqual(d["actors"], ["演员A", "演员B"])
        self.assertEqual([x["name"] for x in d["actor_images"]], ["演员A", "演员B"])

    def test_multi_word_actor_is_not_split(self):
        xml = j.build_nfo({"code": "TEST-001", "title": "t",
                           "actors": ["Sayaka Otoshiro"]}, {}, "TEST-001")
        self.assertEqual(xml.count("<actor>"), 1)
        self.assertIn("Sayaka Otoshiro", xml)

    def test_ideographic_space_still_splits(self):
        xml = j.build_nfo({"code": "TEST-002", "title": "t",
                           "actors": ["演员A　演员B"]}, {}, "TEST-002")
        self.assertEqual(xml.count("<actor>"), 2)


class ParseFolderTest(unittest.TestCase):
    def test_bracket_zh(self):
        zh, en, year = t.parse_folder("[中文名].Example.Movie.2024.2160p.WEB-DL")
        self.assertEqual((zh, en, year), ("中文名", "Example Movie", "2024"))

    def test_zh_dot_en(self):
        zh, en, year = t.parse_folder("蜘蛛侠：崭新之日.Spider-Man.Brand.New.Day.2026.2160p.WEB-DL")
        self.assertEqual((zh, en, year), ("蜘蛛侠：崭新之日", "Spider-Man Brand New Day", "2026"))

    def test_zh_year_only(self):
        zh, en, year = t.parse_folder("中文名.2023.1080p.BluRay")
        self.assertEqual(year, "2023")
        self.assertEqual(zh, "中文名")

    def test_en_year(self):
        zh, en, year = t.parse_folder("Example.Movie.2025.1080p.WEBRip")
        self.assertEqual((zh, en, year), ("", "Example Movie", "2025"))

    def test_paren_year(self):
        zh, en, year = t.parse_folder("Movie (2024)")
        self.assertEqual((zh, en, year), ("", "Movie", "2024"))

    def test_no_code_name(self):
        zh, en, year = t.parse_folder("071518-714")
        self.assertEqual(j.code_of("071518-714"), "071518-714")
        self.assertEqual(year, "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
