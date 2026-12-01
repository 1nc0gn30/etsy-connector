"""Test suite for SEO Engine and Profit Calculator."""

from __future__ import annotations

import unittest
from etsy_connector.seo_engine import audit_listing, audit_tags, audit_title, calculate_profit


class TestSeoEngine(unittest.TestCase):
    def test_audit_title_valid(self):
        title = "Grandma's Garden Wildflower Sweatshirt, Cozy Cottagecore Gift, Floral Crewneck"
        res = audit_title(title)
        self.assertTrue(res["valid"])
        self.assertTrue(res["score"] >= 90)
        self.assertEqual(res["char_length"], len(title))

    def test_audit_title_too_long(self):
        long_title = "A" * 150
        res = audit_title(long_title)
        self.assertFalse(res["valid"])
        self.assertTrue(res["score"] < 70)
        self.assertTrue(any("exceeds" in issue.lower() for issue in res["issues"]))

    def test_audit_tags_valid_13(self):
        tags = [
            "grandma sweatshirt", "garden crewneck", "cottagecore gift",
            "wildflower shirt", "mothers day gift", "comfort colors 1717",
            "plant lover gift", "floral sweater", "grandparent gift",
            "gardening era", "botanical pullover", "watercolor flower",
            "cozy grandma gift"
        ]
        res = audit_tags(tags)
        self.assertTrue(res["valid"])
        self.assertEqual(res["tag_count"], 13)
        self.assertEqual(len(res["invalid_tags"]), 0)
        self.assertEqual(res["score"], 100)

    def test_audit_tags_over_20_chars(self):
        tags = ["this tag is way too long over 20 chars", "valid tag"]
        res = audit_tags(tags)
        self.assertFalse(res["valid"])
        self.assertEqual(len(res["invalid_tags"]), 1)

    def test_audit_listing_full(self):
        title = "Grandma's Garden Wildflower Sweatshirt, Cozy Cottagecore Gift, Floral Crewneck"
        tags = [
            "grandma sweatshirt", "garden crewneck", "cottagecore gift",
            "wildflower shirt", "mothers day gift", "comfort colors 1717",
            "plant lover gift", "floral sweater", "grandparent gift",
            "gardening era", "botanical pullover", "watercolor flower",
            "cozy grandma gift"
        ]
        desc = "Cozy garment-dyed crewneck sweatshirt perfect for grandmas, moms, and garden lovers. Crafted with premium soft fleece."
        res = audit_listing(title, tags, desc)
        self.assertTrue(res["is_ready_to_publish"])
        self.assertIn(res["grade"], ["A+", "A"])
        self.assertTrue(res["overall_score"] >= 90)

    def test_profit_calculator(self):
        # Gildan 18000 sweatshirt: $38.99 retail, $15.50 POD cost
        res = calculate_profit(retail_price=38.99, pod_base_cost=15.50)
        self.assertTrue(res["profitable"])
        self.assertAlmostEqual(res["retail_price"], 38.99)
        self.assertAlmostEqual(res["pod_base_cost"], 15.50)
        self.assertTrue(res["net_profit"] > 18.00)
        self.assertTrue(res["net_margin_pct"] > 45.0)
        self.assertEqual(res["etsy_fees"]["listing_fee"], 0.20)


if __name__ == "__main__":
    unittest.main()


class TestSeoMarkdownReport(unittest.TestCase):
    def test_export_seo_markdown_complete_report(self):
        from etsy_connector.seo_engine import audit_listing, export_seo_markdown

        title = "Grandma's Garden Wildflower Sweatshirt, Cozy Cottagecore Gift, Floral Crewneck"
        tags = [
            "grandma sweatshirt", "garden crewneck", "cottagecore gift",
            "wildflower shirt", "mothers day gift", "comfort colors 1717",
            "plant lover gift", "floral sweater", "grandparent gift",
            "gardening era", "botanical pullover", "watercolor flower",
            "cozy grandma gift",
        ]
        desc = "Cozy garment-dyed crewneck sweatshirt perfect for grandmas, moms, and garden lovers. Crafted with premium soft fleece."
        md = export_seo_markdown(audit_listing(title, tags, desc))
        self.assertTrue(md.startswith("# Etsy SEO Audit Report\n"))
        self.assertIn("| Title |", md)
        self.assertIn("| Tags |", md)
        self.assertIn("zero-egress Etsy SEO engine.", md)
        self.assertTrue(md.endswith("\n"))
        for line in md.split("\n"):
            self.assertFalse("\r" in line)

    def test_export_seo_markdown_neutralizes_table_breaks(self):
        from etsy_connector.seo_engine import export_seo_markdown

        audit = {
            "overall_score": 80, "grade": "B", "is_ready_to_publish": False,
            "title_audit": {"score": 80, "issues": ["Bad | pipe\nnewline"], "recommendations": ["Fix | it"], "valid": True},
            "tags_audit": {"score": 80, "issues": [], "recommendations": [], "valid": True},
            "description_score": 70, "description_issues": [], "description_recommendations": [],
            "shared_keywords_count": 0, "shared_keywords": [],
        }
        md = export_seo_markdown(audit)
        rows = [l for l in md.split("\n") if l.startswith("|")]
        self.assertGreaterEqual(len(rows), 5)
        for row in rows:
            self.assertEqual(row.count("|"), 5, f"broken row: {row}")
        self.assertNotIn("Bad | pipe", md)

    def test_export_seo_markdown_rejects_invalid_input(self):
        from etsy_connector.seo_engine import export_seo_markdown

        for bad in (None, 42, "x", {}, {"title_audit": {}, "tags_audit": "x"}):
            with self.assertRaises(ValueError):
                export_seo_markdown(bad)
