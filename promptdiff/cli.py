'''Command-line interface for promptdiff.'''
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .diff import Change, line_changes, read_prompt, removed_constraints, summarize


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='promptdiff',
        description='Compare two prompt revisions and report removed constraints.',
    )
    parser.add_argument('old', type=Path, help='path to the older prompt revision')
    parser.add_argument('new', type=Path, help='path to the newer prompt revision')
    parser.add_argument('--json', action='store_true', help='print JSON instead of text')
    parser.add_argument(
        '--fail-on-removed',
        action='store_true',
        help='exit with status 1 when an old constraint is missing',
    )
    parser.add_argument('--version', action='version', version='promptdiff 0.1.0')
    return parser


def format_change(change: Change) -> str:
    if change.kind == 'changed':
        return f'~ {change.old_line}' + chr(10) + f'  -> {change.new_line}'
    if change.kind == 'removed':
        return f'- {change.old_line}'
    return f'+ {change.new_line}'


def render_text(changes: list[Change], removed: list[str]) -> str:
    lines = [format_change(change) for change in changes]
    if removed:
        lines.append('')
        lines.append('removed constraints:')
        lines.extend(f'  - {line}' for line in removed)
    counts = summarize(changes)
    lines.append('')
    lines.append(
        'summary: '
        + str(counts['added'])
        + ' added, '
        + str(counts['removed'])
        + ' removed, '
        + str(counts['changed'])
        + ' changed'
    )
    return chr(10).join(lines) + chr(10)


def payload_for(changes: list[Change], removed: list[str]) -> dict[str, object]:
    return {
        'summary': summarize(changes),
        'removed_constraints': removed,
        'changes': [
            {
                'kind': change.kind,
                'old': change.old_line,
                'new': change.new_line,
                'note': change.note,
            }
            for change in changes
        ],
    }


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        old_lines = read_prompt(args.old)
        new_lines = read_prompt(args.new)
    except OSError as exc:
        print(f'promptdiff: {exc}', file=sys.stderr)
        return 2

    changes = line_changes(old_lines, new_lines)
    removed = removed_constraints(old_lines, new_lines)
    if args.json:
        print(json.dumps(payload_for(changes, removed), indent=2, ensure_ascii=False))
    else:
        sys.stdout.write(render_text(changes, removed))

    if args.fail_on_removed and removed:
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
