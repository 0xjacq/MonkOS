#!/usr/bin/env python3
"""
monk_bridge.py - Parse TODAY.md and generate iCal file for Apple Calendar

Usage:
    python monk_bridge.py [--today-path PATH] [--output-path PATH]

This script reads the TODAY.md file, extracts time blocks and tasks,
and generates an iCal (.ics) file that can be subscribed to in Apple Calendar.
"""

import argparse
import os
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import NamedTuple
import hashlib


class TimeBlock(NamedTuple):
    """Represents a time block with tasks."""
    name: str
    start: str  # HH:MM format
    end: str    # HH:MM format
    tasks: list[dict]


class CalendarEvent(NamedTuple):
    """Represents a calendar event."""
    summary: str
    description: str
    start: datetime
    end: datetime
    uid: str


def parse_today_md(content: str, date: datetime) -> list[TimeBlock]:
    """Parse TODAY.md content and extract time blocks with tasks."""
    blocks = []

    # Pattern to match block headers like "## Block 1: 08:00 - 12:00"
    block_pattern = re.compile(
        r'^##\s+(Block\s*\d+):\s*(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})',
        re.MULTILINE
    )

    # Find all blocks
    block_matches = list(block_pattern.finditer(content))

    for i, match in enumerate(block_matches):
        block_name = match.group(1)
        start_time = match.group(2)
        end_time = match.group(3)

        # Get content between this block and the next (or end of file)
        start_pos = match.end()
        end_pos = block_matches[i + 1].start() if i + 1 < len(block_matches) else len(content)
        block_content = content[start_pos:end_pos]

        # Parse tasks within this block
        tasks = parse_tasks(block_content)

        blocks.append(TimeBlock(
            name=block_name,
            start=start_time,
            end=end_time,
            tasks=tasks
        ))

    return blocks


def parse_tasks(block_content: str) -> list[dict]:
    """Parse tasks from a block's content."""
    tasks = []

    # Pattern to match task headers like "### [Project] — Task Title"
    task_pattern = re.compile(
        r'^###\s+(.+?)(?:\s*—\s*|\s*-\s*)(.+)$',
        re.MULTILINE
    )

    # Pattern to extract ET (Expected Time)
    et_pattern = re.compile(r'\*\*ET\*\*:\s*(\d+h?\s*\d*m?)', re.IGNORECASE)

    # Pattern to extract Goal
    goal_pattern = re.compile(r'\*\*Goal\*\*:\s*(.+)$', re.MULTILINE)

    task_matches = list(task_pattern.finditer(block_content))

    for i, match in enumerate(task_matches):
        project = match.group(1).strip()
        title = match.group(2).strip()

        # Get task details between this task and the next
        start_pos = match.end()
        end_pos = task_matches[i + 1].start() if i + 1 < len(task_matches) else len(block_content)
        task_details = block_content[start_pos:end_pos]

        # Extract ET
        et_match = et_pattern.search(task_details)
        et = et_match.group(1) if et_match else "1h"

        # Extract Goal
        goal_match = goal_pattern.search(task_details)
        goal = goal_match.group(1) if goal_match else ""

        tasks.append({
            'project': project,
            'title': title,
            'et': et,
            'goal': goal
        })

    return tasks


def parse_et_to_minutes(et: str) -> int:
    """Convert ET string like '1h 30m' or '45m' to minutes."""
    total_minutes = 0

    # Match hours
    hours_match = re.search(r'(\d+)\s*h', et, re.IGNORECASE)
    if hours_match:
        total_minutes += int(hours_match.group(1)) * 60

    # Match minutes
    minutes_match = re.search(r'(\d+)\s*m', et, re.IGNORECASE)
    if minutes_match:
        total_minutes += int(minutes_match.group(1))

    # If only a number, assume hours
    if total_minutes == 0:
        num_match = re.search(r'(\d+)', et)
        if num_match:
            total_minutes = int(num_match.group(1)) * 60

    return total_minutes if total_minutes > 0 else 60  # Default to 1 hour


def generate_events(blocks: list[TimeBlock], date: datetime) -> list[CalendarEvent]:
    """Generate calendar events from time blocks."""
    events = []

    for block in blocks:
        # Parse block start time
        start_parts = block.start.split(':')
        block_start = date.replace(
            hour=int(start_parts[0]),
            minute=int(start_parts[1]),
            second=0,
            microsecond=0
        )

        current_time = block_start

        for task in block.tasks:
            duration_minutes = parse_et_to_minutes(task['et'])
            end_time = current_time + timedelta(minutes=duration_minutes)

            # Create unique ID based on date and task
            uid_source = f"{date.isoformat()}-{task['project']}-{task['title']}"
            uid = hashlib.md5(uid_source.encode()).hexdigest()[:16]

            summary = f"[{task['project']}] {task['title']}"
            description = task['goal'] if task['goal'] else f"Deep work on {task['title']}"

            events.append(CalendarEvent(
                summary=summary,
                description=description,
                start=current_time,
                end=end_time,
                uid=f"{uid}@monkos"
            ))

            current_time = end_time

    # If no tasks were found, create block-level events
    if not events:
        for block in blocks:
            start_parts = block.start.split(':')
            end_parts = block.end.split(':')

            block_start = date.replace(
                hour=int(start_parts[0]),
                minute=int(start_parts[1]),
                second=0,
                microsecond=0
            )
            block_end = date.replace(
                hour=int(end_parts[0]),
                minute=int(end_parts[1]),
                second=0,
                microsecond=0
            )

            uid = hashlib.md5(f"{date.isoformat()}-{block.name}".encode()).hexdigest()[:16]

            events.append(CalendarEvent(
                summary=f"MonkOS: {block.name} - Deep Work",
                description="Deep work block. Use /monkplanner to generate specific tasks.",
                start=block_start,
                end=block_end,
                uid=f"{uid}@monkos"
            ))

    return events


def format_ical_datetime(dt: datetime) -> str:
    """Format datetime for iCal (YYYYMMDDTHHMMSS)."""
    return dt.strftime('%Y%m%dT%H%M%S')


def generate_ical(events: list[CalendarEvent]) -> str:
    """Generate iCal file content from events."""
    now = datetime.now()
    dtstamp = format_ical_datetime(now)

    lines = [
        'BEGIN:VCALENDAR',
        'VERSION:2.0',
        'PRODID:-//MonkOS//monk_bridge//EN',
        'CALSCALE:GREGORIAN',
        'METHOD:PUBLISH',
        'X-WR-CALNAME:MonkOS Daily Plan',
        'X-WR-TIMEZONE:' + os.environ.get('MONKOS_TIMEZONE', 'UTC'),
    ]

    for event in events:
        # Escape special characters in text fields
        summary = event.summary.replace(',', '\\,').replace(';', '\\;')
        description = event.description.replace(',', '\\,').replace(';', '\\;').replace('\n', '\\n')

        lines.extend([
            'BEGIN:VEVENT',
            f'UID:{event.uid}',
            f'DTSTAMP:{dtstamp}',
            f'DTSTART:{format_ical_datetime(event.start)}',
            f'DTEND:{format_ical_datetime(event.end)}',
            f'SUMMARY:{summary}',
            f'DESCRIPTION:{description}',
            'STATUS:CONFIRMED',
            'END:VEVENT',
        ])

    lines.append('END:VCALENDAR')

    return '\r\n'.join(lines)


def extract_date_from_frontmatter(content: str) -> datetime | None:
    """Extract date from YAML frontmatter."""
    date_pattern = re.compile(r'^date:\s*(\d{4}-\d{2}-\d{2})', re.MULTILINE)
    match = date_pattern.search(content)
    if match:
        return datetime.strptime(match.group(1), '%Y-%m-%d')
    return None


def get_project_root() -> Path:
    """Get the MonkOS project root directory."""
    # Start from script location and go up to find MANIFESTO.md
    current = Path(__file__).resolve().parent
    while current != current.parent:
        if (current / 'MANIFESTO.md').exists():
            return current
        current = current.parent
    # Fallback to current working directory
    return Path.cwd()


def main():
    project_root = get_project_root()

    parser = argparse.ArgumentParser(
        description='Generate iCal from TODAY.md'
    )
    parser.add_argument(
        '--today-path',
        type=Path,
        default=project_root / 'TODAY.md',
        help='Path to TODAY.md file'
    )
    parser.add_argument(
        '--output-path',
        type=Path,
        default=project_root / '06-calendar' / 'today.ics',
        help='Path to output .ics file'
    )
    parser.add_argument(
        '--date',
        type=str,
        default=None,
        help='Override date (YYYY-MM-DD format)'
    )

    args = parser.parse_args()

    # Check if TODAY.md exists
    if not args.today_path.exists():
        print(f"Error: {args.today_path} not found", file=sys.stderr)
        print("Run /monkplanner first to generate TODAY.md", file=sys.stderr)
        sys.exit(1)

    # Read TODAY.md
    content = args.today_path.read_text()

    # Determine date
    if args.date:
        date = datetime.strptime(args.date, '%Y-%m-%d')
    else:
        date = extract_date_from_frontmatter(content)
        if not date:
            date = datetime.now()

    # Parse content
    blocks = parse_today_md(content, date)

    if not blocks:
        print("Warning: No time blocks found in TODAY.md", file=sys.stderr)
        print("Expected format: '## Block 1: 08:00 - 12:00'", file=sys.stderr)

    # Generate events
    events = generate_events(blocks, date)

    # Generate iCal
    ical_content = generate_ical(events)

    # Ensure output directory exists
    args.output_path.parent.mkdir(parents=True, exist_ok=True)

    # Write output
    args.output_path.write_text(ical_content)

    print(f"Generated {args.output_path}")
    print(f"  Date: {date.strftime('%Y-%m-%d')}")
    print(f"  Blocks: {len(blocks)}")
    print(f"  Events: {len(events)}")

    # Print event summary
    for event in events:
        print(f"    - {event.start.strftime('%H:%M')}-{event.end.strftime('%H:%M')}: {event.summary}")


if __name__ == '__main__':
    main()
