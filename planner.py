import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class Task:
    title: str
    deadline: date
    priority: int
    hours: int


def load_tasks(path: str | Path) -> list[Task]:
    """Читает учебные задачи из CSV-файла."""
    required_columns = {"title", "deadline", "priority", "hours"}
    tasks = []

    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        missing_columns = required_columns - set(reader.fieldnames or [])
        if missing_columns:
            names = ", ".join(sorted(missing_columns))
            raise ValueError(f"В CSV отсутствуют столбцы: {names}")

        for row in reader:
            try:
                title = (row["title"] or "").strip()
                deadline = date.fromisoformat((row["deadline"] or "").strip())
                priority = int((row["priority"] or "").strip())
                hours = int((row["hours"] or "").strip())

                if not title:
                    raise ValueError("название задачи пустое")
                if not 1 <= priority <= 3:
                    raise ValueError("приоритет должен быть от 1 до 3")
                if hours < 1:
                    raise ValueError("число часов должно быть положительным")
            except ValueError as error:
                raise ValueError(f"Строка {reader.line_num}: {error}") from error

            tasks.append(Task(title, deadline, priority, hours))

    return tasks


@dataclass(frozen=True)
class PlannedWork:
    day: date
    task: Task
    hours: int


@dataclass
class StudyPlan:
    entries: list[PlannedWork]
    overdue: list[Task]
    unscheduled: list[tuple[Task, int]]


def build_plan(tasks: list[Task], start: date, daily_limit: int) -> StudyPlan:
    """Распределяет часы по дням до дедлайна включительно."""
    if daily_limit < 1:
        raise ValueError("Дневной лимит должен быть не меньше одного часа")

    plan = StudyPlan(entries=[], overdue=[], unscheduled=[])
    day_number = start.toordinal()
    available_hours = daily_limit

    for task in sorted(tasks, key=lambda task: (task.deadline, task.priority)):
        if task.deadline < start:
            plan.overdue.append(task)
            continue

        remaining_hours = task.hours
        deadline_number = task.deadline.toordinal()

        while remaining_hours > 0 and day_number <= deadline_number:
            hours = min(remaining_hours, available_hours)
            plan.entries.append(PlannedWork(date.fromordinal(day_number), task, hours))
            remaining_hours -= hours
            available_hours -= hours

            if available_hours == 0:
                day_number += 1
                available_hours = daily_limit

        if remaining_hours > 0:
            plan.unscheduled.append((task, remaining_hours))

    return plan



