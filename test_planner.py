import unittest
from datetime import date
from pathlib import Path

from planner import Task, build_plan, load_tasks, render_report


class PlannerTests(unittest.TestCase):
    def test_loads_example_csv(self):
        csv_path = Path(__file__).parent / "examples" / "tasks.csv"

        tasks = load_tasks(csv_path)

        self.assertEqual(len(tasks), 4)
        self.assertEqual(
            tasks[1],
            Task("Решить задачи по математике", date(2026, 12, 8), 1, 3),
        )

    def test_splits_work_and_respects_priority_and_deadline(self):
        start = date(2026, 12, 7)
        deadline = date(2026, 12, 8)
        urgent = Task("Математика", deadline, 1, 3)
        regular = Task("Презентация", deadline, 2, 3)

        plan = build_plan([regular, urgent], start, daily_limit=2)

        self.assertEqual(
            [(entry.day, entry.task, entry.hours) for entry in plan.entries],
            [(start, urgent, 2), (deadline, urgent, 1), (deadline, regular, 1)],
        )
        self.assertEqual(plan.unscheduled, [(regular, 2)])

    def test_reports_overdue_task(self):
        task = Task("Конспект", date(2026, 12, 6), 2, 1)

        plan = build_plan([task], date(2026, 12, 7), daily_limit=2)

        self.assertEqual(plan.overdue, [task])
        self.assertEqual(plan.entries, [])
        self.assertIn("- Конспект — срок 06.12.2026", render_report(plan))

    def test_rejects_zero_daily_limit(self):
        with self.assertRaises(ValueError):
            build_plan([], date(2026, 12, 7), daily_limit=0)
