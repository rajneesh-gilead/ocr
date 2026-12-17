import unittest

from processors.data_processor import DataProcessor


class MetadataTests(unittest.TestCase):
    def test_extracts_agreement_version_and_parties_without_footer_or_prose(self):
        text = (
            "By and between Gilead Sciences\nInternational Limited\nand\n"
            "Swedish Orphan International AB\nfor the Safety Management of\n"
            "Version Number 1.0\nModel Document Final Version 4.0\n"
            "and Unlisted Adverse Drug Reactions are determined\n"
        )
        fields = DataProcessor().extract_metadata_fields(text)
        self.assertEqual(fields["version"], "1.0")
        self.assertEqual(fields["parties"], [
            "Gilead Sciences International Limited",
            "Swedish Orphan International AB",
        ])

    def test_does_not_infer_parties_from_an_unrelated_and(self):
        fields = DataProcessor().extract_metadata_fields(
            "The agreement describes safety reporting and regulatory requirements."
        )
        self.assertNotIn("parties", fields)


if __name__ == "__main__":
    unittest.main()
