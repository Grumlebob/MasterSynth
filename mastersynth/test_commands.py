"""The command line: every command loads, and the docs only name commands that exist."""
import importlib
from io import StringIO
import re
from unittest.mock import patch
import unittest

from mastersynth.__main__ import COMMANDS, main
from mastersynth.gates import dance_metrics
from mastersynth.moves import dance_moves
from mastersynth.shared.fixtures import REPOSITORY


class CommandTests(unittest.TestCase):
    def test_every_command_loads_a_main(self):
        for name, (module, _) in COMMANDS.items():
            with self.subTest(command=name):
                self.assertTrue(callable(importlib.import_module(module).main))

    def test_help_lists_every_command_and_an_unknown_one_fails(self):
        with patch('sys.stdout', new_callable=StringIO) as out:
            self.assertEqual(main([]), 0)
        for name in COMMANDS:
            self.assertIn(f'  {name} ', out.getvalue())
        with patch('sys.stderr', new_callable=StringIO):
            self.assertEqual(main(['nonsense']), 2)

    def test_the_docs_name_only_real_commands_moves_and_gates(self):
        known = {*dance_moves.MOVES, *dance_moves.REMOVED, *dance_metrics.TARGETS, *dance_metrics.WAIVABLE,
                 *(path.stem for path in (REPOSITORY / 'mastersynth').rglob('*.py'))}
        for document in [REPOSITORY / 'README.md', REPOSITORY / 'AGENTS.md', *sorted((REPOSITORY / 'docs').glob('*.md'))]:
            text = document.read_text(encoding='utf-8')
            for name in re.findall(r'python -m mastersynth ([a-z][a-z-]*)', text):
                with self.subTest(document=document.name, command=name):
                    self.assertIn(name, COMMANDS)
            for name in re.findall(r'`([a-z]+(?:_[a-z0-9]+)+)`', text):  # moves, gates and modules
                with self.subTest(document=document.name, name=name):
                    self.assertIn(name, known)


if __name__ == '__main__':
    unittest.main()
