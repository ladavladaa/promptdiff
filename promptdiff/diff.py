'''Helpers for comparing prompt revisions.'''
from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher
import re
from pathlib import Path
from typing import Iterable

CONSTRAINT_WORDS = (
    'must',
    'must not',
    'never',
    'always',
    'should',
    'should not',
    'do not',
    'only',
    'avoid',
    'required',
    'forbidden',
)

CONSTRAINT_RE = re.compile(
    r'(^|[^a-z])(' + '|'.join(re.escape(word) for word in CONSTRAINT_WORDS) + r')([^a-z]|$)',
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Change:
    '''One line-level change between two prompts.'''

    kind: str
    old_line: str | None
    new_line: str | None
    note: str = ''


def read_prompt(path: str | Path) -> list[str]:
    '''Read a prompt file as UTF-8 lines without newline characters.'''

    return Path(path).read_text(encoding='utf-8').splitlines()


def normalize(line: str) -> str:
    '''Normalize whitespace, case, and trailing punctuation for matching.'''

    compact = ' '.join(line.strip().lower().split())
    return compact.rstrip('.;:,!?')


def is_constraint(line: str) -> bool:
    '''Return True when a line contains a constraint keyword.'''

    return bool(CONSTRAINT_RE.search(line))


def _reason_for_change(old_line: str, new_line: str) -> str:
    if is_constraint(old_line) and is_constraint(new_line):
        return 'constraint wording changed'
    if is_constraint(old_line):
        return 'constraint may be weakened'
    return 'line changed'


def line_changes(old_lines: Iterable[str], new_lines: Iterable[str]) -> list[Change]:
    '''Compare two sequences of lines and return added, removed, and changed rows.'''

    old = list(old_lines)
    new = list(new_lines)
    matcher = SequenceMatcher(
        a=[normalize(line) for line in old],
        b=[normalize(line) for line in new],
        autojunk=False,
    )
    changes: list[Change] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            continue
        if tag == 'delete':
            for line in old[i1:i2]:
                note = 'constraint removed' if is_constraint(line) else 'line removed'
                changes.append(Change('removed', line, None, note))
        elif tag == 'insert':
            for line in new[j1:j2]:
                note = 'constraint added' if is_constraint(line) else 'line added'
                changes.append(Change('added', None, line, note))
        elif tag == 'replace':
            paired = min(i2 - i1, j2 - j1)
            for offset in range(paired):
                old_line = old[i1 + offset]
                new_line = new[j1 + offset]
                changes.append(
                    Change('changed', old_line, new_line, _reason_for_change(old_line, new_line))
                )
            for line in old[i1 + paired : i2]:
                note = 'constraint removed' if is_constraint(line) else 'line removed'
                changes.append(Change('removed', line, None, note))
            for line in new[j1 + paired : j2]:
                note = 'constraint added' if is_constraint(line) else 'line added'
                changes.append(Change('added', None, line, note))
    return changes


def removed_constraints(old_lines: Iterable[str], new_lines: Iterable[str]) -> list[str]:
    '''Return old constraint lines whose normalized text is absent from the new prompt.'''

    new_normalized = {normalize(line) for line in new_lines}
    return [
        line
        for line in old_lines
        if is_constraint(line) and normalize(line) not in new_normalized
    ]


def summarize(changes: Iterable[Change]) -> dict[str, int]:
    '''Count changes by kind.'''

    counts = {'added': 0, 'removed': 0, 'changed': 0}
    for change in changes:
        counts[change.kind] = counts.get(change.kind, 0) + 1
    return counts
