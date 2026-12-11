'''Tests for promptdiff.cli.'''
import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import tempfile
import unittest

from promptdiff.cli import main


class CliTests(unittest.TestCase):
    def _write(self, directory: str, name: str, text: str) -> Path:
        path = Path(directory) / name
        path.write_text(text, encoding='utf-8')
        return path

    def test_json_output_lists_removed_constraint(self):
        with tempfile.TemporaryDirectory() as directory:
            old = self._write(directory, 'old.md', '''You must include a retry key.
Keep it small.
''')
            new = self._write(directory, 'new.md', '''Include a retry key when possible.
Keep it small.
''')
            output = io.StringIO()
            with redirect_stdout(output):
                code = main([str(old), str(new), '--json'])
        payload = json.loads(output.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(payload['removed_constraints'], ['You must include a retry key.'])
        self.assertEqual(payload['summary']['changed'], 1)

    def test_fail_on_removed_returns_one(self):
        with tempfile.TemporaryDirectory() as directory:
            old = self._write(directory, 'old.md', '''You must retry.
''')
            new = self._write(directory, 'new.md', '''Retry when possible.
''')
            output = io.StringIO()
            with redirect_stdout(output):
                code = main([str(old), str(new), '--fail-on-removed'])
        self.assertEqual(code, 1)
        self.assertIn('removed constraints:', output.getvalue())

    def test_missing_file_returns_two(self):
        errors = io.StringIO()
        with redirect_stderr(errors):
            code = main(['missing-old.md', 'missing-new.md'])
        self.assertEqual(code, 2)
        self.assertIn('promptdiff:', errors.getvalue())


if __name__ == '__main__':
    unittest.main()
