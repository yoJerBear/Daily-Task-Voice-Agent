import unittest

from tools.summary_tools import render_summary_markdown


class TestSummaryMarkdown(unittest.TestCase):
    def test_renders_sections(self):
        summary = {
            "date": "2026-03-23",
            "energy": "medium",
            "completed": ["Task A"],
            "blockers": ["Blocked B"],
            "carry_overs": ["Carry C"],
            "meetings": [{"title": "Sync", "start": "09:00", "end": "09:30", "recurring": True, "notes": None}],
            "focus_blocks": [{"start": "10:00", "end": "11:00", "duration_minutes": 60, "anchor": "Task A"}],
            "top_priorities": ["Task A", "Task D"],
        }
        markdown = render_summary_markdown(summary)
        self.assertIn("# Daily Task Voice Agent", markdown)
        self.assertIn("## Yesterday", markdown)
        self.assertIn("## Today's Meetings", markdown)
        self.assertIn("## Focus Blocks", markdown)
        self.assertIn("## Today's Top Priorities", markdown)

    def test_handles_empty_fields(self):
        summary = {"date": "2026-03-23"}
        markdown = render_summary_markdown(summary)
        self.assertIn("- None", markdown)
        self.assertIn("No meetings", markdown)


if __name__ == "__main__":
    unittest.main()
