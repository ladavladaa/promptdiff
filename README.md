# promptdiff

`promptdiff` compares two prompt revisions line by line. It is meant for prompts that control webhook payload handling, where a small wording change can silently remove a hard constraint.

It uses only the Python standard library and reads files with `pathlib`.

## Quick start

```sh
python -m promptdiff.cli v1.md v2.md
```

Show machine-readable output:

```sh
python -m promptdiff.cli v1.md v2.md --json
```

## Flags

| Flag | Default | What it does |
| --- | --- | --- |
| `--json` | off | Print a JSON object with changes, removed constraints, and counts. |
| `--fail-on-removed` | off | Exit with status `1` when an old constraint is missing from the new prompt. |
| `--version` | off | Print the package version. |

Positional arguments are the old prompt and the new prompt. Missing files exit with status `2`.

## Sample input

`v1.md`:

```text
You must include a retry key in every webhook payload.
Keep the response under 200 ms.
```

`v2.md`:

```text
Include a retry key when possible.
Keep the response under 200 ms.
```

## Sample output

```text
~ You must include a retry key in every webhook payload.
  -> Include a retry key when possible.
summary: 0 added, 0 removed, 1 changed

removed constraints:
  - You must include a retry key in every webhook payload.
```

The removed constraint list is intentionally simple: it checks old constraint lines against the normalized text of every new line. A changed constraint can appear both as a change and as a removed constraint.

## Tests

```sh
python -m unittest discover -s tests -v
```

The tests cover normalization, constraint detection, text output, JSON output, and the `--fail-on-removed` exit code.
