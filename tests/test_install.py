import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import install


class Installation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve() / '测试 home'
        self.repo = self.home / 'my skills'
        self.repo.mkdir(parents=True)
        (self.repo / 'skills.txt').write_text('example\n', encoding='utf8')
        self.src = self.repo / 'example'
        self.src.mkdir()
        (self.src / 'SKILL.md').write_text('---\nname: example\ndescription: Demo\n---\n')
        self.links = [self.home / app / 'skills/example' for app in ('.claude', '.agents', '.codex')]

    def run_install(self, **kwargs):
        return install.install(self.repo, self.home, **kwargs)

    def test_check_then_repeat(self):
        self.assertFalse(self.run_install(check=True))
        self.assertFalse(self.links[0].parent.exists())
        self.assertTrue(self.run_install())
        self.assertTrue(self.run_install(check=True))
        self.assertTrue(self.run_install())
        self.assertFalse((self.home / '.auto-skills-backups').exists())
        (self.src / 'sample').write_text('test')
        for link in self.links:
            self.assertTrue((link / 'sample').samefile(self.src / 'sample'))

    def test_conflict_and_backup(self):
        target = self.links[-1]
        target.mkdir(parents=True)
        (target / 'note').write_text('previous')
        (target.parent / 'unrelated').write_text('untouched')
        with self.assertRaises(RuntimeError):
            self.run_install()
        self.assertFalse(self.links[0].exists())
        self.assertTrue(self.run_install(migrate=True))
        note, = (self.home / '.auto-skills-backups').rglob('note')
        self.assertEqual(note.read_text(), 'previous')
        self.assertEqual((target.parent / 'unrelated').read_text(), 'untouched')

    def test_rollback(self):
        target = self.links[0]
        target.mkdir(parents=True)
        (target / 'note').write_text('previous')
        make = install.link_dir

        def fail_second(source, dest):
            if dest == self.links[1]:
                raise OSError('simulated failure')
            make(source, dest)

        with patch.object(install, 'link_dir', fail_second), self.assertRaises(OSError):
            self.run_install(migrate=True)
        self.assertEqual((target / 'note').read_text(), 'previous')
        self.assertFalse(self.links[1].exists())

    def test_single_selection(self):
        (self.repo / 'other').mkdir()
        (self.repo / 'other/SKILL.md').write_text('---\nname: other\ndescription: Test\n---\n')
        (self.repo / 'skills.txt').write_text('example\nother\n')
        self.assertTrue(self.run_install(only='example'))
        self.assertTrue(self.run_install(check=True, only='example'))
        self.assertFalse(self.run_install(check=True))
        with self.assertRaises(RuntimeError):
            self.run_install(only='missing')
        self.assertTrue(self.run_install())

    def test_bad_manifest(self):
        for value in ('../escape', 'example\nexample', 'missing'):
            (self.repo / 'skills.txt').write_text(value)
            with self.assertRaises(RuntimeError):
                self.run_install()
        self.assertFalse(self.links[0].exists())

    @unittest.skipIf(os.name == 'nt', 'symlink permissions vary on Windows')
    def test_broken_link_and_parent(self):
        target = self.links[0]
        target.parent.mkdir(parents=True)
        target.symlink_to(self.home / 'missing')
        with self.assertRaises(RuntimeError):
            self.run_install()
        (self.home / '.agents').symlink_to(self.repo)
        with self.assertRaises(RuntimeError):
            self.run_install(migrate=True)
        self.assertTrue(target.is_symlink())
        self.assertFalse((self.repo / 'skills').exists())


if __name__ == '__main__':
    unittest.main()
