import unittest

from prompts.system_prompt import build_system_prompt


class TestPromptBuilder(unittest.TestCase):
    def test_prompt_with_no_data(self):
        prompt = build_system_prompt([], [], "2026-03-23")
        self.assertIn("No meetings scheduled today.", prompt)
        self.assertNotIn("Today's flagged tasks", prompt)

    def test_prompt_with_events_and_tasks(self):
        events = [{"title": "Sync", "start": "09:00", "end": "09:30", "recurring": True}]
        tasks = [{"title": "Finish PR", "source": "linear", "priority": "high", "due": "2026-03-23"}]
        prompt = build_system_prompt(events, tasks, "2026-03-23")
        self.assertIn("09:00-09:30", prompt)
        self.assertIn("Finish PR", prompt)
        self.assertIn("Today's flagged tasks", prompt)


if __name__ == "__main__":
    unittest.main()
