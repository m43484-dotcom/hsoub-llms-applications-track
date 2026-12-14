import unittest

from src.extract_text import build_chunks, chunk_text


class ChunkTextTests(unittest.TestCase):
    def test_chunk_text_preserves_overlap(self):
        text = "abcdefghijkl"
        chunks = chunk_text(text, chunk_size=6, overlap=2)
        self.assertEqual(chunks, ["abcdef", "efghij", "ijkl"])

    def test_build_chunks_creates_page_ids(self):
        pages = [{"source": "book.pdf", "page": 3, "text": "abcdef"}]
        chunks = build_chunks(pages, chunk_size=4, overlap=1)
        self.assertEqual(chunks[0]["chunk_id"], "p3_c1")
        self.assertEqual(chunks[0]["source"], "book.pdf")

    def test_invalid_overlap_is_rejected(self):
        with self.assertRaises(ValueError):
            chunk_text("abcdef", chunk_size=4, overlap=4)


if __name__ == "__main__":
    unittest.main()
