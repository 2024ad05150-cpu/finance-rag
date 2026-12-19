import hashlib
import unittest
from unittest.mock import Mock, patch

from src.ingestion import is_indexed


class ExistingIndexTests(unittest.TestCase):
    def test_skips_only_when_both_indexes_contain_unchanged_content(self):
        data = b"Financial report content."
        source_hash = hashlib.sha256(data).hexdigest()
        fixed = Mock()
        fixed.get.return_value = {"metadatas": [{"source_hash": source_hash}]}
        recursive = Mock()
        recursive.get.return_value = {"metadatas": [{"source_hash": source_hash}]}

        with patch("src.ingestion.collection", side_effect=[fixed, recursive]):
            self.assertTrue(is_indexed("report.txt", data))

        fixed.get.assert_called_once_with(
            where={"file": "report.txt"}, include=["metadatas"]
        )
        recursive.get.assert_called_once_with(
            where={"file": "report.txt"}, include=["metadatas"]
        )

    def test_changed_content_requires_reindexing(self):
        data = b"Changed financial report content."
        fixed = Mock()
        fixed.get.return_value = {"metadatas": [{"source_hash": "old-hash"}]}
        recursive = Mock()
        recursive.get.return_value = {"metadatas": [{"source_hash": "new-hash"}]}

        with patch("src.ingestion.collection", side_effect=[fixed, recursive]):
            self.assertFalse(is_indexed("report.txt", data))

    def test_missing_strategy_index_requires_indexing(self):
        data = b"Financial report content."
        source_hash = hashlib.sha256(data).hexdigest()
        fixed = Mock()
        fixed.get.return_value = {"metadatas": [{"source_hash": source_hash}]}
        recursive = Mock()
        recursive.get.return_value = {"metadatas": []}

        with patch("src.ingestion.collection", side_effect=[fixed, recursive]):
            self.assertFalse(is_indexed("report.txt", data))


if __name__ == "__main__":
    unittest.main()
