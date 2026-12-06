'''Prompt loading and normalization helpers.'''
from __future__ import annotations

import re
from pathlib import Path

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
