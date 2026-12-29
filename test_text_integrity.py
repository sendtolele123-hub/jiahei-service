"""Offline regression tests for EPUB extraction and model responses."""
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ebooklib import epub

import tools


class TextIntegrityTests(unittest.TestCase):
    def test_inline_elements_preserve_word_boundaries(self):
        book = epub.EpubBook()
        book.set_identifier("inline-sample")
        book.set_title("Test")
        book.set_language("zh")
        chapter = epub.EpubHtml(title="Test", file_name="test.xhtml")
        chapter.content = (
            "<h2>Chapter <em>one</em></h2>"
            "<p>Learn <b>machine</b> learning with <i>Python</i>.</p>"
            "<p>学习<strong>机器</strong>学习</p>"
        )
        book.add_item(chapter)
        book.spine = [chapter]
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "test.epub")
            epub.write_epub(path, book)
            result = tools.extract_text_blocks(path)
        blocks = tools.WORKSPACE.pop(result["workspace_key"])
        self.assertEqual([b["text"] for b in blocks], [
            "Chapter one", "Learn machine learning with Python.", "学习机器学习",
        ])

    def batch(self, originals, response):
        data = {"choices": [{"message": {"content": response}}]}
        with patch("tools.urllib.request.urlopen", return_value=io.BytesIO(json.dumps(data).encode())):
            return tools._bold_batch(originals, 0.3, max_retries=0)

    def test_reject_changed_whitespace_per_paragraph(self):
        originals = ["A B test", "one\ntwo", "知识与实践", "keep  both"]
        result = self.batch(originals, (
            "<<PARA_0>>\n**AB** test\n"
            "<<PARA_1>>\n**one** two\n"
            "<<PARA_2>>\n**知识**与实践\n"
            "<<PARA_3>>\nkeep **both**"
        ))
        self.assertEqual(result, ["A B test", "one\ntwo", "**知识**与实践", "keep  both"])

    def test_preserve_edges_and_reject_unbalanced_markers(self):
        originals = ["  有效标记  ", "词语加粗", "missing"]
        self.assertEqual(self.batch(originals, "<<PARA_0>>\n**有效**标记\n<<PARA_1>>\n**词语加粗"),
                         ["  **有效**标记  ", "词语加粗", "missing"])

    def test_existing_markup_and_empty_spans_are_preserved(self):
        for original, candidate in [("**原文**", "原文"), ("甲乙", "甲****乙"), ("甲乙", "**甲丙**")]:
            self.assertEqual(tools._validated_paragraph(original, candidate), original)

    def test_transport_failure_preserves_input(self):
        with patch("tools.urllib.request.urlopen", side_effect=TimeoutError), patch("tools.time.sleep"):
            self.assertEqual(tools._bold_batch(["  keep me  "], 0.3, max_retries=0), ["  keep me  "])


if __name__ == "__main__":
    unittest.main()
