"""The command line: every command loads, and the docs only name commands that exist."""
import importlib
from io import StringIO
import re
from unittest.mock import patch
import unittest

from mastersynth.__main__ import COMMANDS, main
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

    def test_the_docs_name_only_real_commands(self):
        documents = [REPOSITORY / 'README.md', REPOSITORY / 'AGENTS.md', *sorted((REPOSITORY / 'docs').glob('*.md'))]
        for document in documents:
            text = document.read_text(encoding='utf-8')
            for name in re.findall(r'python -m mastersynth ([a-z][a-z-]*)', text):
                with self.subTest(document=document.name, command=name):
                    self.assertIn(name, COMMANDS)


if __name__ == '__main__':
    unittest.main()
