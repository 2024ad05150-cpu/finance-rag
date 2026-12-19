import unittest

import rag


class ChunkingTests(unittest.TestCase):
    def test_fixed_split_preserves_text_with_overlap(self):
        text = "a" * (rag.SIZE + 100)

        chunks = rag.fixed_split(text)

        self.assertEqual(len(chunks), 2)
        self.assertEqual(chunks[0][-rag.OVERLAP :], chunks[1][: rag.OVERLAP])
        self.assertEqual("".join([chunks[0], chunks[1][rag.OVERLAP :]]), text)

    def test_recursive_split_prefers_paragraph_boundaries(self):
        first = "First financial paragraph. " * 24
        second = "Second financial paragraph. " * 24
        text = first + "\n\n" + second

        chunks = rag.recursive_split(text)

        self.assertGreater(len(chunks), 1)
        self.assertIn("First financial paragraph.", chunks[0])
        self.assertTrue(all(chunk.strip() for chunk in chunks))

    def test_empty_input_produces_no_chunks(self):
        self.assertEqual(rag.fixed_split(""), [])
        self.assertEqual(rag.recursive_split(""), [])

    def test_text_parser_handles_utf8_bom(self):
        parsed = rag.parse("brief.txt", b"\xef\xbb\xbfMarkets rose.")

        self.assertEqual(parsed, [("text", "Markets rose.")])

    def test_unsupported_file_extension_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsupported file type"):
            rag.parse("notes.docx", b"not supported")


if __name__ == "__main__":
    unittest.main()
