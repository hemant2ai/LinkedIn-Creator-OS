import tempfile
import unittest
import zipfile
from pathlib import Path

import linkedin_os


class TestLinkedInCreatorOS(unittest.TestCase):
    def test_unicode_formatter_and_post_audit(self) -> None:
        styled = linkedin_os.markdown_to_linkedin_unicode("**Bold Hook**\n- First point\n- *Italic tip*")
        self.assertIn("𝗕𝗼𝗹𝗱", styled)
        self.assertIn("• First point", styled)
        self.assertIn("𝘐𝘵𝘢𝘭𝘪𝘤", styled)

        slop_post = (
            "In today's fast-paced world, let's delve into why AI is a game-changer!\n"
            "Comment GUIDE below to get my link https://example.com #a #b #c #d #e #f"
        )
        slop_res = linkedin_os.score_post(slop_post)
        self.assertGreaterEqual(len(slop_res["ai_slop_hits"]), 2)
        self.assertEqual(slop_res["engagement_bait_hits"], 1)
        self.assertTrue(slop_res["has_body_link"])
        self.assertLess(slop_res["score"], 50)

        clean_post = (
            "We cut inference cost by 62% using 180 lines of Python.\n\n"
            "3 changes we shipped last week:\n"
            "- Batched peak detection offline\n"
            "- Removed 4 blocking API calls\n"
            "- Validated output with unittest\n\n"
            "Which bottleneck slows your pipeline most?\n"
            "#python #engineering #devtools"
        )
        clean_res = linkedin_os.score_post(clean_post)
        self.assertEqual(clean_res["ai_slop_hits"], [])
        self.assertGreaterEqual(clean_res["score"], 85)

    def test_generate_valid_multipage_4_5_pdf_carousel(self) -> None:
        slides = [
            {"title": "Stop Losing Mobile Fold Clicks", "body": "- Keep line 1 under 110 chars\n- Lead with numbers"},
            {"title": "Export Clean Carousels", "body": "Built with zero external dependencies in Python & JS."},
            {"title": "Save & Share", "body": "Star github.com/hemant2ai/LinkedIn-Creator-OS"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            out_pdf = Path(tmp) / "test_carousel.pdf"
            linkedin_os.generate_carousel_pdf(slides, out_pdf, theme_name="executive", author="@hemant2ai • Repo → v2")
            raw = out_pdf.read_bytes()
            self.assertTrue(raw.startswith(b"%PDF-1.4"))
            self.assertIn(b"/MediaBox [0 0 540 675]", raw)
            self.assertIn(b"/Count 3", raw)
            self.assertIn(b"@hemant2ai | Repo -> v2", raw)
            self.assertIn(b"%%EOF", raw)

    def test_profile_jd_keyword_audit(self) -> None:
        res = linkedin_os.audit_profile_vs_jd(
            "Python AI Automation Engineer | CI/CD & CLI Tools | Built 9 Open-Source Repos",
            "Shipped Python automation workflows reducing manual toil by 70%.",
            "Seeking a Senior Python Engineer experienced in Docker, Kubernetes, FastAPI, GitHub Actions CI/CD, and REST APIs.",
        )
        self.assertIn("python", res["matched_keywords"])
        self.assertIn("docker", res["missing_keywords"])
        self.assertTrue(res["has_proof_metrics"])

    def test_export_analyzer_handles_notes_preamble_and_zip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            zpath = Path(tmp) / "linkedin_export.zip"
            conn_csv = (
                "Notes:\nExported from LinkedIn\n\n"
                "First Name,Last Name,URL,Email Address,Company,Position,Connected On\n"
                "Alex,Roy,https://linkedin.com/in/alex,,Acme,VP Engineering,10 May 2025\n"
                "Sam,Lee,https://linkedin.com/in/sam,,Beta,Software Engineer,12 Jun 2025\n"
            )
            shares_csv = (
                "Date,ShareLink,ShareCommentary,SharedUrl,MediaUrl,Visibility\n"
                "2026-11-20,https://li/1,\"We benchmarked 20 LLMs locally in 10 minutes.\",,,PUBLIC\n"
            )
            with zipfile.ZipFile(zpath, "w") as zf:
                zf.writestr("Connections.csv", conn_csv)
                zf.writestr("Shares.csv", shares_csv)

            insights = linkedin_os.analyze_linkedin_export(zip_path=zpath)
            self.assertEqual(insights["total_connections"], 2)
            self.assertEqual(insights["priority_warm_contacts"][0]["name"], "Alex Roy")
            self.assertEqual(insights["total_posts_analyzed"], 1)
            self.assertGreaterEqual(insights["avg_post_score"], 75)

    def test_no_outbound_network_imports_and_bom_export(self) -> None:
        source = Path(linkedin_os.__file__).read_text(encoding="utf-8")
        for forbidden in ("urllib", "http.client", "requests", "httpx", "socket"):
            self.assertNotIn(f"import {forbidden}", source)

        with tempfile.TemporaryDirectory() as tmp:
            conn_path = Path(tmp) / "Connections.csv"
            conn_path.write_bytes(
                "\ufeffFirst Name,Last Name,URL,Email Address,Company,Position,Connected On\n"
                "Priya,Nair,https://linkedin.com/in/priya,,Acme,Founder,01 Jan 2026\n".encode("utf-8")
            )
            insights = linkedin_os.analyze_linkedin_export(connections_csv=conn_path)
            self.assertEqual(insights["total_connections"], 1)
            self.assertEqual(insights["priority_warm_contacts"][0]["name"], "Priya Nair")

    def test_signal_dimensions_distinguish_high_signal_vs_generic(self) -> None:
        high_signal = (
            "We migrated billing from REST to gRPC and cut p99 latency from 420ms to 90ms.\n\n"
            "But the hard part was not the proto files — the catch was auth middleware.\n\n"
            "Checklist before you switch:\n"
            "- Benchmark `p99` baseline first\n"
            "- Keep `jwt` verification outside the hot loop\n"
            "- Step 3: roll out 10% -> 100% traffic\n"
        )
        hi = linkedin_os.score_post(high_signal)
        self.assertGreaterEqual(hi["dimensions"]["entry_velocity"], 80)
        self.assertGreaterEqual(hi["dimensions"]["dwell_potential"], 80)
        self.assertGreaterEqual(hi["dimensions"]["save_trigger"], 80)
        self.assertEqual(hi["rewrites"], {})

        generic = (
            "Our journey in the AI innovation landscape has been an exciting paradigm shift "
            "as we think about the future of work and collaboration across teams everywhere."
        )
        lo = linkedin_os.score_post(generic)
        self.assertLess(lo["dimensions"]["entry_velocity"], 60)
        self.assertLess(lo["dimensions"]["save_trigger"], 60)
        self.assertIn("entry_velocity", lo["rewrites"])
        self.assertIn("save_trigger", lo["rewrites"])


if __name__ == "__main__":
    unittest.main()
