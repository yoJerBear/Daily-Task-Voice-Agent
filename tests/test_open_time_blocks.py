import unittest

from tools.scheduling_tools import get_open_time_blocks


class TestOpenTimeBlocks(unittest.TestCase):
    def test_no_events_full_day_block(self):
        blocks = get_open_time_blocks([])
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0]["start"], "09:00")
        self.assertEqual(blocks[0]["end"], "18:00")

    def test_adjacent_and_overlapping_events(self):
        events = [
            {"start": "09:00", "end": "10:00"},
            {"start": "10:00", "end": "11:00"},
            {"start": "11:30", "end": "12:30"},
            {"start": "12:00", "end": "13:00"},
        ]
        blocks = get_open_time_blocks(events, min_duration_minutes=30)
        self.assertEqual(blocks[0]["start"], "11:00")
        self.assertEqual(blocks[0]["end"], "11:30")
        self.assertEqual(blocks[1]["start"], "13:00")
        self.assertEqual(blocks[1]["end"], "18:00")

    def test_events_outside_workday(self):
        events = [
            {"start": "07:00", "end": "08:00"},
            {"start": "17:30", "end": "19:00"},
        ]
        blocks = get_open_time_blocks(events)
        self.assertEqual(blocks[0]["start"], "09:00")
        self.assertEqual(blocks[0]["end"], "17:30")


if __name__ == "__main__":
    unittest.main()
