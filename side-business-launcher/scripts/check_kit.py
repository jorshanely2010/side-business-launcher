#!/usr/bin/env python3
"""Check a finished Side Business Launcher kit for missing files and loose ends.

Checks cover structure, weekly time limits, facts shared across files and local
links. They do not judge copy quality. Exit code 0 means no failures; warnings
do not fail the kit.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from datetime import date, timedelta
from pathlib import Path

REQUIRED_FILES = [
    "README.md",
    "business-fit-brief.md",
    "30-day-plan.md",
    "brand.md",
    "logo/logo-primary.svg",
    "logo/logo-stacked.svg",
    "logo/logo-wordmark.svg",
    "logo/logo-mark.svg",
    "logo/favicon.svg",
    "logo/logo-preview.html",
    "website/index.html",
    "website/styles.css",
    "website/script.js",
    "website/assets/logo-mark.svg",
    "website/assets/logo-primary.svg",
    "website/assets/favicon.svg",
]

TEXT_SUFFIXES = {".md", ".html", ".css", ".js", ".svg", ".txt"}
TOKEN_RE = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")
DAY_ROW_RE = re.compile(r"^\|\s*Day\s+(\d{1,2})\s*\|", re.MULTILINE)
LOCAL_REF_RE = re.compile(r'(?:src|href)=["\']([^"\']+)["\']', re.IGNORECASE)
DATE_RE = re.compile(
    r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}\b"
)
OFFER_UNIT_RE = re.compile(
    r"\bfirst\s+(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+"
    r"(visits?|sessions?|walks?|clients?|customers?|buyers?|spots?|orders?)\b",
    re.IGNORECASE,
)
NUMBER_WORDS = {
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
    "ten": "10",
}
WEEKDAY_NAMES = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MONTH_NUMBERS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
}
FULL_DATE_RE = re.compile(
    r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),\s+(\d{4})\b"
)
MONEY_RE = r"\$\s?([\d][\d,]*(?:\.\d+)?)"
TIME_QUALIFIER_RE = re.compile(
    r"\b(daytime|mornings?|afternoons?|evenings?|nights?|hours?)\b", re.IGNORECASE
)
NEGATION_RE = re.compile(
    r"\b(no|not|cannot|can't|cant|unavailable|off-limits|except|without)\b", re.IGNORECASE
)
HOLIDAY_SAFE_RE = re.compile(
    r"\bholiday\b|\bat[\s-]home\b|\bno visits?\b|\bno (?:official )?errands?\b|\bno calls?\b|\bno bank\b|\brest(?:ing)?\b",
    re.IGNORECASE,
)
HOLIDAY_RISKY_RE = re.compile(
    r"\bvisits?\b|\bvisiting\b|\bin[\s-]person\b|\bcalls?\b|\bflyers?\b|\berrands?\b|"
    r"\bbank\b|\bmeetings?\b|\blaunch\b|\bdeliver(?:s|ed|ing)?\b|\bsuppliers?\b|\boffices?\b",
    re.IGNORECASE,
)
RANGE_AFTER_RE = r"(?!\s*(?:–|—|-|to)\s*\$?\d)"
PLANNED_AFTER_RE = re.compile(MONEY_RE + r"\s+planned\b", re.IGNORECASE)
PLANNED_BEFORE_RE = re.compile(
    r"\bplanned\s+(?:spend\b[^$\n]{0,25}|of\s+)?\$\s?([\d][\d,]*(?:\.\d+)?)" + RANGE_AFTER_RE,
    re.IGNORECASE,
)


class Report:
    def __init__(self):
        self.failures = []
        self.warnings = []
        self.passes = []

    def pass_(self, message):
        self.passes.append(message)

    def fail(self, message):
        self.failures.append(message)

    def warn(self, message):
        self.warnings.append(message)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def text_files(out_dir: Path):
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
            yield path


def check_required(out_dir: Path, report: Report):
    missing = [name for name in REQUIRED_FILES if not (out_dir / name).is_file()]
    if missing:
        report.fail("Missing required files: " + ", ".join(missing))
    else:
        report.pass_("All required kit files exist")


def check_tokens(out_dir: Path, report: Report):
    hits = []
    for path in text_files(out_dir):
        matches = sorted(set(TOKEN_RE.findall(read_text(path))))
        if matches:
            hits.append(f"{path.relative_to(out_dir)}: {', '.join(matches[:5])}" + (" ..." if len(matches) > 5 else ""))
    if hits:
        report.fail("Leftover {{PLACEHOLDER}} tokens: " + "; ".join(hits))
    else:
        report.pass_("No leftover {{PLACEHOLDER}} tokens")


def parse_week_budget(text: str):
    """Read the weekly hour limit and planned total from the plan header."""
    match = re.search(r"^\*\*Time budget:\*\*\s*(.+?)\s*$", text, re.MULTILINE | re.IGNORECASE)
    if not match:
        return None
    line = match.group(1)
    weekly = re.split(r"\bhours?\s+per\s+week\b", line, maxsplit=1, flags=re.IGNORECASE)[0]
    numbers = [float(value) for value in re.findall(r"\d+(?:\.\d+)?", weekly)]
    if not numbers:
        return None
    total_match = re.search(
        r"about\s+(\d+(?:\.\d+)?)\s*hours?\s+over\s+30\s+days", line, re.IGNORECASE
    )
    expected_total = float(total_match.group(1)) if total_match else None
    return min(numbers), max(numbers), expected_total


def parse_minutes(value: str) -> float:
    total = 0.0
    for number, unit in re.findall(
        r"(\d+(?:\.\d+)?)\s*(minutes?|mins?|hours?|hrs?|h)\b", value, re.IGNORECASE
    ):
        amount = float(number)
        total += amount if unit.lower().startswith("min") else amount * 60
    return total


def check_time_budget(text: str, time_cells: dict, malformed: list, report: Report):
    if malformed or len(time_cells) != 30:
        return
    budget = parse_week_budget(text)
    if budget is None:
        report.warn(
            "30-day plan header has no readable '**Time budget:** ... hours per week' line; "
            "weekly time limits were not checked"
        )
        return
    _low, high, expected_total = budget
    week_hours = [
        sum(parse_minutes(time_cells.get(day, "")) for day in range(start, end + 1)) / 60
        for start, end in ((1, 7), (8, 14), (15, 21), (22, 30))
    ]
    over = [
        f"Week {index + 1} ({hours:.2f} h)"
        for index, hours in enumerate(week_hours)
        if hours > high + 0.01
    ]
    if over:
        report.fail(
            f"30-day plan weekly time is over the stated {high:g}-hour limit: " + ", ".join(over)
        )
    else:
        report.pass_(
            f"30-day plan weekly time stays within the stated {high:g}-hour limit "
            f"(weeks: {', '.join(f'{hours:.2f} h' for hours in week_hours)})"
        )
    actual_total = sum(week_hours)
    if expected_total is not None and abs(actual_total - expected_total) > max(1.0, expected_total * 0.1):
        report.warn(
            f"30-day plan time totals {actual_total:.2f} hours, but the header says about {expected_total:g} hours"
        )


def parse_header_field(text: str, label: str):
    match = re.search(rf"^\*\*{re.escape(label)}:\*\*\s*(.+?)\s*$", text, re.MULTILINE | re.IGNORECASE)
    return match.group(1) if match else None


def parse_money(raw: str) -> float:
    return float(raw.replace(",", ""))


def parse_plan_start(text: str):
    line = parse_header_field(text, "Start date")
    if not line:
        return None
    match = FULL_DATE_RE.search(line)
    if not match:
        return None
    try:
        return date(int(match.group(3)), MONTH_NUMBERS[match.group(1).lower()], int(match.group(2)))
    except (ValueError, KeyError):
        return None


def expand_weekday_ranges(text: str) -> str:
    names = "|".join(WEEKDAY_NAMES)
    pattern = re.compile(
        rf"\b({names})\s*(?:–|—|-|to|through|thru)\s*({names})\b", re.IGNORECASE
    )

    def replace(match):
        start = WEEKDAY_NAMES.index(match.group(1).lower())
        end = WEEKDAY_NAMES.index(match.group(2).lower())
        if start > end:
            return match.group(0)
        return " ".join(WEEKDAY_NAMES[start:end + 1])

    return pattern.sub(replace, text)


def unavailable_weekdays(line: str | None):
    """Return weekdays named after 'no'/'not'/'except', unless the ban is only for part of the day."""
    if not line:
        return None
    text = expand_weekday_ranges(line)
    markers = list(NEGATION_RE.finditer(text))
    excluded = set()
    for index, marker in enumerate(markers):
        start = marker.end()
        end = markers[index + 1].start() if index + 1 < len(markers) else len(text)
        segment = text[start:end]
        boundary = re.search(r"[.;\n]", segment)
        if boundary:
            segment = segment[:boundary.start()]
        for item in re.split(r"\bor\b|,", segment, flags=re.IGNORECASE):
            item_text = item.strip()
            if not item_text or TIME_QUALIFIER_RE.search(item_text):
                continue
            lowered = item_text.lower()
            if "weekend" in lowered:
                excluded.update({"saturday", "sunday"})
            if "weekday" in lowered:
                excluded.update(WEEKDAY_NAMES[:5])
            for name in WEEKDAY_NAMES:
                if re.search(rf"\b{name}s?\b", lowered):
                    excluded.add(name)
    return excluded


def nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    first = date(year, month, 1)
    offset = (weekday - first.weekday()) % 7
    return first + timedelta(days=offset + 7 * (n - 1))


def last_weekday(year: int, month: int, weekday: int) -> date:
    if month == 12:
        last = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        last = date(year, month + 1, 1) - timedelta(days=1)
    return last - timedelta(days=(last.weekday() - weekday) % 7)


def observed_date(day: date) -> date:
    if day.weekday() == 5:
        return day - timedelta(days=1)
    if day.weekday() == 6:
        return day + timedelta(days=1)
    return day


def us_federal_holidays(years) -> dict:
    holidays = {}
    for year in years:
        holidays[observed_date(date(year, 1, 1))] = "New Year's Day"
        holidays[nth_weekday(year, 1, 0, 3)] = "Martin Luther King Jr. Day"
        holidays[nth_weekday(year, 2, 0, 3)] = "Presidents' Day"
        holidays[last_weekday(year, 5, 0)] = "Memorial Day"
        holidays[observed_date(date(year, 6, 19))] = "Juneteenth"
        holidays[observed_date(date(year, 7, 4))] = "Independence Day"
        holidays[nth_weekday(year, 9, 0, 1)] = "Labor Day"
        holidays[nth_weekday(year, 10, 0, 2)] = "Columbus Day"
        holidays[observed_date(date(year, 11, 11))] = "Veterans Day"
        holidays[nth_weekday(year, 11, 3, 4)] = "Thanksgiving Day"
        holidays[observed_date(date(year, 12, 25))] = "Christmas Day"
    return holidays


def format_day_date(day_date: date) -> str:
    return f"{day_date.strftime('%A, %B')} {day_date.day}, {day_date.year}"


def check_schedule_rules(text: str, rows: dict, report: Report):
    start = parse_plan_start(text)
    if start is None:
        report.warn(
            "30-day plan has no readable '**Start date:** Month D, YYYY' line; weekday and holiday checks were skipped"
        )
        return

    availability = parse_header_field(text, "Available days and times")
    excluded = unavailable_weekdays(availability)
    if excluded is None:
        report.warn("30-day plan has no '**Available days and times:**' line; weekday check was skipped")
    elif not excluded:
        report.pass_("30-day plan weekday availability: the header states no unavailable days")
    else:
        violations = []
        for day in sorted(rows):
            cells = rows[day][0]
            if parse_minutes(cells[4]) <= 0:
                continue
            day_date = start + timedelta(days=day - 1)
            if WEEKDAY_NAMES[day_date.weekday()] in excluded:
                violations.append(f"Day {day} ({format_day_date(day_date)})")
        if violations:
            report.fail(
                "30-day plan puts work on days marked unavailable in the header ("
                + ", ".join(sorted(excluded))
                + "): "
                + ", ".join(violations)
            )
        else:
            report.pass_(
                "30-day plan puts work only on available days (unavailable: "
                + ", ".join(sorted(excluded))
                + ")"
            )

    if not parse_header_field(text, "Holiday check"):
        report.warn("30-day plan has no '**Holiday check:**' line; check public holidays before sharing")
    holiday_map = us_federal_holidays({start.year, (start + timedelta(days=30)).year})
    violations = []
    for day in sorted(rows):
        cells = rows[day][0]
        if parse_minutes(cells[4]) <= 0:
            continue
        day_date = start + timedelta(days=day - 1)
        name = holiday_map.get(day_date)
        if not name:
            continue
        row_text = " ".join(cells[1:4])
        if HOLIDAY_SAFE_RE.search(row_text) or not HOLIDAY_RISKY_RE.search(row_text):
            continue
        violations.append(f"Day {day} ({format_day_date(day_date)}, {name})")
    if violations:
        report.fail(
            "30-day plan schedules in-person or official work on a U.S. public holiday: "
            + ", ".join(violations)
            + ". Move it to a weekday, use at-home work, or mark the day as rest."
        )
    else:
        report.pass_("30-day plan keeps U.S. public holidays free of in-person and official work")


def budget_rows(text: str):
    section = re.search(r"^##\s+.*Budget\b.*$", text, re.MULTILINE | re.IGNORECASE)
    if not section:
        return []
    body = text[section.end():]
    next_heading = re.search(r"^##\s+", body, re.MULTILINE)
    if next_heading:
        body = body[:next_heading.start()]
    items = []
    for line in body.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        raw = first_amount(cells[1])
        if raw is None:
            continue
        items.append((cells[0], parse_money(raw)))
    return items


def check_budget(out_dir: Path, text: str, report: Report):
    cash_line = parse_header_field(text, "Cash budget")
    if not cash_line:
        report.warn("30-day plan has no '**Cash budget:**' line; budget checks were skipped")
        return
    total_m = re.search(MONEY_RE, cash_line)
    planned_m = re.search(MONEY_RE + r"\s+planned\b", cash_line, re.IGNORECASE)
    buffer_m = re.search(MONEY_RE + r"\s+buffer\b", cash_line, re.IGNORECASE)
    if not (total_m and planned_m and buffer_m):
        report.warn(
            "30-day plan cash budget line needs '$X total; $Y planned; $Z buffer kept back' for budget checks"
        )
        return
    total = parse_money(total_m.group(1))
    planned = parse_money(planned_m.group(1))
    buffer = parse_money(buffer_m.group(1))
    problems = []
    table_total = None
    line_item_sum = 0.0
    for label, cost in budget_rows(text):
        clean = re.sub(r"\*\*", "", label).strip()
        if clean.lower().startswith("total planned spend"):
            table_total = cost
        elif clean.lower() != "buffer":
            line_item_sum += cost
    if table_total is None:
        problems.append("budget table has no '**Total planned spend**' row")
    elif abs(table_total - planned) > 0.01:
        problems.append(
            f"budget table total ${table_total:g} does not match the header planned spend ${planned:g}"
        )
    if line_item_sum and abs(line_item_sum - planned) > 1.0:
        problems.append(
            f"budget line items add up to ${line_item_sum:g} but the header says planned spend ${planned:g}"
        )
    if planned + buffer > total + 0.01:
        problems.append(
            f"planned spend ${planned:g} plus buffer ${buffer:g} is more than the cash budget ${total:g}"
        )

    brief_path = out_dir / "business-fit-brief.md"
    if brief_path.is_file():
        brief_text = read_text(brief_path)
        brief_planned = re.search(r"^\*\*Planned spend:\*\*\s*" + MONEY_RE, brief_text, re.MULTILINE | re.IGNORECASE)
        if brief_planned and abs(parse_money(brief_planned.group(1)) - planned) > 0.01:
            problems.append(
                f"business-fit-brief.md says planned spend ${brief_planned.group(1)} but the plan says ${planned:g}"
            )
        brief_startup = re.search(r"^\*\*Start-up budget:\*\*\s*" + MONEY_RE, brief_text, re.MULTILINE | re.IGNORECASE)
        if brief_startup and planned + buffer > parse_money(brief_startup.group(1)) + 0.01:
            problems.append(
                f"planned spend ${planned:g} plus buffer ${buffer:g} is more than the start-up budget ${brief_startup.group(1)} in business-fit-brief.md"
            )

    for filename in ("business-fit-brief.md", "README.md"):
        path = out_dir / filename
        if not path.is_file():
            continue
        other = read_text(path)
        amounts = {match.group(1) for match in PLANNED_AFTER_RE.finditer(other)}
        amounts.update(match.group(1) for match in PLANNED_BEFORE_RE.finditer(other))
        for raw in sorted(amounts):
            if abs(parse_money(raw) - planned) > 0.01:
                problems.append(f"{filename} says planned spend ${raw} but the plan says ${planned:g}")

    for problem in dict.fromkeys(problems):
        report.fail(problem)
    if not problems:
        report.pass_(
            f"30-day plan budget adds up (${planned:g} planned + ${buffer:g} buffer within ${total:g}) and agrees with the brief and README"
        )


def check_plan(out_dir: Path, report: Report):
    path = out_dir / "30-day-plan.md"
    if not path.is_file():
        return
    text = read_text(path)
    rows = {}
    time_cells = {}
    malformed = []
    for line in text.splitlines():
        match = DAY_ROW_RE.match(line)
        if not match:
            continue
        day = int(match.group(1))
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 5 or any(not cell for cell in cells):
            malformed.append(day)
            continue
        if not re.search(r"\d", cells[4]):
            malformed.append(day)
            continue
        rows.setdefault(day, []).append(cells)
        time_cells[day] = cells[4]
    missing_days = [day for day in range(1, 31) if day not in rows]
    if missing_days:
        report.fail("30-day plan is missing daily rows for: " + ", ".join(map(str, missing_days)))
    if malformed:
        report.fail(
            "30-day plan rows must have 5 filled cells (Day, Focus, Actions, Done when, Time with a number). Check days: "
            + ", ".join(map(str, sorted(set(malformed))))
        )
    if not missing_days and not malformed:
        report.pass_("30-day plan has all 30 daily rows with five filled cells and a time estimate")

    check_time_budget(text, time_cells, malformed, report)
    if rows:
        check_schedule_rules(text, rows, report)
    check_budget(out_dir, text, report)

    for heading in ("Scoreboard", "Budget", "Risk plan", "Outreach scripts"):
        if not re.search(rf"^##\s+.*{re.escape(heading)}", text, re.IGNORECASE | re.MULTILINE):
            report.fail(f"30-day plan is missing a '{heading}' section")
    if not re.search(r"^##\s+.*Week 4", text, re.IGNORECASE | re.MULTILINE):
        report.warn("30-day plan has no 'Week 4 review' section heading")
    if not re.search(r"\$\s?\d", text):
        report.warn("30-day plan has no dollar amounts; check that prices and budget are included")


def check_website(out_dir: Path, report: Report):
    website = out_dir / "website"
    index = website / "index.html"
    if not index.is_file():
        return
    html_text = read_text(index)
    if not re.search(r"<title>[^<]{3,}</title>", html_text, re.IGNORECASE):
        report.fail("website/index.html has no usable <title>")
    if not re.search(r'<html[^>]+lang=["\'][a-z]{2}', html_text, re.IGNORECASE):
        report.fail("website/index.html is missing a lang attribute on <html>")
    if not re.search(r'name=["\']viewport["\']', html_text, re.IGNORECASE):
        report.fail("website/index.html is missing a viewport meta tag")
    if not re.search(r"<main\b", html_text, re.IGNORECASE):
        report.fail("website/index.html is missing a <main> element")
    if not re.search(r"<h1\b", html_text, re.IGNORECASE):
        report.fail("website/index.html is missing an <h1>")
    if not re.search(r'id=["\']contact-form["\']', html_text, re.IGNORECASE):
        report.fail("website/index.html is missing the contact form")
    if not re.search(r'mailto:[^"\']+@[^"\']+', html_text, re.IGNORECASE):
        report.fail("website/index.html has no mailto contact link")
    if not re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'][^"\']{20,}', html_text, re.IGNORECASE):
        report.warn("website/index.html has no useful meta description of at least 20 characters")

    missing_refs = []
    for ref in LOCAL_REF_RE.findall(html_text):
        value = ref.strip()
        if not value or value.startswith(("#", "mailto:", "tel:", "data:", "http://", "https://", "//")):
            continue
        clean = value.split("#", 1)[0].split("?", 1)[0]
        if not clean:
            continue
        target = (website / clean).resolve()
        try:
            target.relative_to(website.resolve())
        except ValueError:
            missing_refs.append(f"{value} (outside website folder)")
            continue
        if not target.exists():
            missing_refs.append(value)
    if missing_refs:
        report.fail("Broken local links in website/index.html: " + ", ".join(sorted(set(missing_refs))))
    else:
        report.pass_("All local website links and assets resolve")

    for label, pattern in (
        ("lorem ipsum", r"lorem ipsum"),
        ("TODO", r"\bTODO\b"),
        ("TBD", r"\bTBD\b"),
        ("[insert ...]", r"\[insert\b"),
        ("coming soon", r"\bcoming soon\b"),
    ):
        if re.search(pattern, html_text, re.IGNORECASE):
            report.fail(f"website/index.html still contains placeholder text: {label}")

    for filename in ("website/styles.css", "website/script.js"):
        path = out_dir / filename
        if path.is_file() and path.stat().st_size < 80:
            report.warn(f"{filename} looks very small; check that the site is complete")

    css_text = read_text(website / "styles.css") if (website / "styles.css").is_file() else ""
    for token in ("--primary:", "--on-primary:", "--accent:", "--paper:", "--ink:"):
        if token not in css_text:
            report.fail(f"website/styles.css is missing the CSS variable {token}")
    if "{{" in css_text or "{{" in html_text:
        # Token check already reports the details; this catches template braces in other forms.
        report.warn("Website still has template-style double braces; check the token report above")


def check_logos(out_dir: Path, report: Report):
    logo_dir = out_dir / "logo"
    problems = []
    for filename in ("logo-primary.svg", "logo-stacked.svg", "logo-wordmark.svg", "logo-mark.svg", "favicon.svg"):
        path = logo_dir / filename
        if not path.is_file():
            continue
        content = read_text(path)
        if "<svg" not in content or "viewBox" not in content:
            problems.append(f"{filename} is not a valid SVG with a viewBox")
        if len(content) < 400:
            problems.append(f"{filename} looks too small to be a complete logo")
        if "{{" in content:
            problems.append(f"{filename} contains an unresolved template token")
    if problems:
        report.fail("Logo problems: " + "; ".join(problems))
    else:
        report.pass_("Logo SVG files are present and look like valid vectors")
    if not list(logo_dir.glob("*.png")):
        report.warn("No PNG logo previews found; SVG files are still usable, but PNGs help with quick sharing")


def check_docs(out_dir: Path, report: Report):
    readme = out_dir / "README.md"
    if readme.is_file():
        text = read_text(readme)
        for needle in ("30-day-plan.md", "brand.md", "business-fit-brief.md", "logo/", "website/"):
            if needle not in text:
                report.warn(f"README.md does not mention {needle}")
        if len(text) < 300:
            report.warn("README.md is short; add a file map and pre-spend checklist")

    brand = out_dir / "brand.md"
    if brand.is_file():
        text = read_text(brand)
        if len(text) < 500:
            report.warn("brand.md is short; check that the brand guide is complete")
        for heading in ("Name", "Tagline", "Color", "Voice"):
            if not re.search(rf"^#+\s+.*{heading}", text, re.IGNORECASE | re.MULTILINE):
                report.warn(f"brand.md has no section heading that mentions '{heading}'")

    brief = out_dir / "business-fit-brief.md"
    if brief.is_file():
        text = read_text(brief)
        if len(text) < 800:
            report.warn("business-fit-brief.md is short; check the scorecard and money picture")
        if not re.search(r"^#+\s+.*Money", text, re.IGNORECASE | re.MULTILINE):
            report.warn("business-fit-brief.md has no money/unit-economics section heading")

    for filename in ("README.md", "brand.md", "business-fit-brief.md"):
        path = out_dir / filename
        if path.is_file():
            text = read_text(path)
            if re.search(r"\[(insert|your|todo)\b", text, re.IGNORECASE):
                report.fail(f"{filename} still has bracketed placeholder text")

    placeholder_email_hits = [
        str(path.relative_to(out_dir))
        for path in text_files(out_dir)
        if "hello@example.com" in read_text(path)
    ]
    if placeholder_email_hits:
        report.warn(
            "Placeholder email hello@example.com remains in: "
            + ", ".join(placeholder_email_hits)
            + ". Replace it before launch if the user gave a real address."
        )


def doc_business_name(text: str, kind: str):
    match = re.search(r"^#\s+(.+?)\s*$", text, re.MULTILINE)
    if not match:
        return None
    title = match.group(1).strip()
    if kind == "readme":
        return re.sub(r"\s+[—–-]\s+Launch Kit$", "", title, flags=re.IGNORECASE).strip()
    return re.sub(
        r"^(?:Brand Guide|Business Fit Brief|30-Day Launch Plan)\s*[—–:-]\s*", "", title, flags=re.IGNORECASE
    ).strip()


def normalize_amount(raw: str) -> str:
    value = raw.replace(",", "")
    if "." in value:
        value = value.rstrip("0").rstrip(".")
    return value


def first_amount(line: str):
    match = re.search(r"\$\s?(\d[\d,]*(?:\.\d+)?)", line)
    return normalize_amount(match.group(1)) if match else None


def dollar_amounts(text: str) -> set:
    return {normalize_amount(raw) for raw in re.findall(r"\$\s?(\d[\d,]*(?:\.\d+)?)", text)}


def first_sale_target(text: str):
    match = re.search(r"^\*\*First-sale target(?: date)?:\*\*\s*(.+?)\s*$", text, re.MULTILINE | re.IGNORECASE)
    if not match:
        return None
    line = match.group(1)
    day_match = re.search(r"\bDay\s+(\d{1,2})\b", line, re.IGNORECASE)
    date_match = DATE_RE.search(line)
    return (
        int(day_match.group(1)) if day_match else None,
        " ".join(date_match.group(0).split()) if date_match else None,
    )


def check_consistency(out_dir: Path, report: Report):
    doc_kinds = {
        "business-fit-brief.md": "brief",
        "30-day-plan.md": "plan",
        "brand.md": "brand",
        "README.md": "readme",
    }
    texts = {}
    for filename in doc_kinds:
        path = out_dir / filename
        if path.is_file():
            texts[filename] = read_text(path)
    html_path = out_dir / "website" / "index.html"
    html_text = read_text(html_path) if html_path.is_file() else ""
    web_text = html.unescape(re.sub(r"<[^>]+>", " ", html_text))
    problems = []
    unchecked = []

    # Business name
    titles = {name: doc_business_name(text, doc_kinds[name]) for name, text in texts.items()}
    canonical = titles.get("brand.md") or titles.get("business-fit-brief.md")
    if canonical:
        for filename, title in titles.items():
            if title and title.lower() != canonical.lower():
                problems.append(f"{filename} heading uses '{title}' instead of '{canonical}'")
        for filename, text in texts.items():
            if canonical.lower() not in text.lower():
                problems.append(f"business name '{canonical}' is missing from {filename}")
        if html_text:
            if canonical.lower() not in web_text.lower():
                problems.append(f"business name '{canonical}' is missing from website/index.html")
            title_match = re.search(r"<title>(.*?)</title>", html_text, re.IGNORECASE | re.DOTALL)
            if title_match and canonical.lower() not in html.unescape(title_match.group(1)).lower():
                problems.append("website <title> does not include the business name")
    else:
        unchecked.append("business name (no template-style heading found)")

    # First-sale target
    if "business-fit-brief.md" in texts and "30-day-plan.md" in texts:
        fit_target = first_sale_target(texts["business-fit-brief.md"])
        plan_target = first_sale_target(texts["30-day-plan.md"])
        checked_target = False
        if fit_target and plan_target:
            if fit_target[0] is not None and plan_target[0] is not None:
                checked_target = True
                if fit_target[0] != plan_target[0]:
                    problems.append(
                        f"first-sale target day differs: fit brief has Day {fit_target[0]} "
                        f"but plan has Day {plan_target[0]}"
                    )
            if fit_target[1] and plan_target[1]:
                checked_target = True
                if fit_target[1].lower() != plan_target[1].lower():
                    problems.append(
                        f"first-sale target date differs: fit brief has {fit_target[1]} "
                        f"but plan has {plan_target[1]}"
                    )
        if not checked_target:
            unchecked.append("first-sale target (header line not found in both files)")
    else:
        unchecked.append("first-sale target (fit brief or plan is missing)")

    # Launch price
    launch_line = re.search(
        r"^\*\*Launch price:\*\*\s*(.+?)\s*$", texts.get("business-fit-brief.md", ""), re.MULTILINE | re.IGNORECASE
    )
    launch_price = first_amount(launch_line.group(1)) if launch_line else None
    if launch_price:
        plan_text = texts.get("30-day-plan.md", "")
        offer_line = re.search(
            r"^\*\*First offer:\*\*\s*(.+?)\s*$", plan_text, re.MULTILINE | re.IGNORECASE
        )
        plan_price = first_amount(offer_line.group(1)) if offer_line else None
        if plan_price and plan_price != launch_price:
            problems.append(
                f"launch price differs: fit brief has ${launch_price} but plan first offer has ${plan_price}"
            )
        for filename, value in (
            ("30-day-plan.md", plan_text),
            ("README.md", texts.get("README.md", "")),
            ("website/index.html", web_text),
        ):
            if value and launch_price not in dollar_amounts(value):
                problems.append(f"launch price ${launch_price} is missing from {filename}")
    else:
        unchecked.append("launch price (no '**Launch price:**' line in business-fit-brief.md)")

    # Contact email on the website
    if html_text:
        site_emails = {
            html.unescape(raw).strip().lower()
            for raw in re.findall(r"mailto:([^\"'<>\s?#]+)", html_text, re.IGNORECASE)
            if "@" in raw
        }
        site_emails.update(
            html.unescape(raw).strip().lower()
            for raw in re.findall(r"data-email=[\"']([^\"']+)[\"']", html_text, re.IGNORECASE)
        )
        if not re.search(r"data-email=[\"'][^\"']+[\"']", html_text, re.IGNORECASE):
            problems.append("website/index.html contact form has no data-email address")
        if len(site_emails) > 1:
            problems.append(
                "website/index.html uses different contact emails: " + ", ".join(sorted(site_emails))
            )
        elif site_emails:
            site_email = next(iter(site_emails))
            if site_email != "hello@example.com":
                missing = [
                    filename
                    for filename in ("README.md", "brand.md")
                    if filename in texts and site_email not in texts[filename].lower()
                ]
                if missing:
                    report.warn(
                        f"Website contact email {site_email} is not mentioned in: " + ", ".join(missing)
                    )
        else:
            unchecked.append("contact email (no email found on the website)")

    # Limited-offer wording, for example "first five visits" and "first five clients"
    units_by_count = {}
    all_texts = dict(texts)
    if web_text:
        all_texts["website/index.html"] = web_text
    for value in all_texts.values():
        for number, unit in OFFER_UNIT_RE.findall(value):
            count = NUMBER_WORDS.get(number.lower(), number)
            units_by_count.setdefault(count, set()).add(unit.lower().rstrip("s"))
    mixed = [(count, units) for count, units in units_by_count.items() if len(units) > 1]
    if mixed:
        detail = "; ".join(
            f"first {count} ({' / '.join(sorted(units))})" for count, units in sorted(mixed)
        )
        problems.append("limited-offer wording uses different units for the same count: " + detail)

    for item in unchecked:
        report.warn(f"Consistency check skipped: {item}")
    for problem in problems:
        report.fail(problem)
    if not problems and not unchecked:
        report.pass_(
            "Business name, first-sale target, launch price, contact email and offer wording agree across the kit"
        )


def run_checks(out_dir: Path) -> Report:
    report = Report()
    check_required(out_dir, report)
    check_tokens(out_dir, report)
    check_plan(out_dir, report)
    check_website(out_dir, report)
    check_logos(out_dir, report)
    check_docs(out_dir, report)
    check_consistency(out_dir, report)
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check a finished side business kit.")
    parser.add_argument("--out", required=True, help="Kit folder to check")
    args = parser.parse_args(argv)
    out_dir = Path(args.out).expanduser()
    if not out_dir.is_absolute():
        out_dir = Path.cwd() / out_dir
    out_dir = out_dir.resolve()
    if not out_dir.is_dir():
        print(f"FAIL: kit folder does not exist: {out_dir}")
        return 1

    report = run_checks(out_dir)
    for message in report.passes:
        print(f"PASS  {message}")
    for message in report.warnings:
        print(f"WARN  {message}")
    for message in report.failures:
        print(f"FAIL  {message}")
    print()
    print(
        f"Summary: {len(report.passes)} passed, {len(report.warnings)} warnings, "
        f"{len(report.failures)} failed"
    )
    return 1 if report.failures else 0


if __name__ == "__main__":
    sys.exit(main())
