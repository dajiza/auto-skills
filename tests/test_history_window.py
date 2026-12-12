from datetime import datetime, timedelta, timezone
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / 'auto-memory-to-skill' / 'scripts'
sys.path.insert(0, str(SCRIPTS))
import history_window as history


class HistoryWindowTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.project = self.home / '项目 one'
        self.project.mkdir()
        home = patch.object(Path, 'home', return_value=self.home)
        home.start()
        self.addCleanup(home.stop)
        self.now = datetime(2026, 12, 1, 8, 30, tzinfo=timezone.utc)
        self.path = history.state_path(self.project, 'codex')

    def test_first_window_and_preview_leave_no_files(self):
        info = history.plan(self.path, self.now)
        self.assertEqual(datetime.fromisoformat(info['start']), self.now - timedelta(days=90))
        self.assertEqual(datetime.fromisoformat(info['end']), self.now)
        self.assertEqual(list(self.home.iterdir()), [self.project])

    def test_incremental_starts_seven_days_before_success_even_after_long_gap(self):
        history.complete(self.path, self.now, self.now + timedelta(hours=2))
        for gap in (9, 150):
            info = history.plan(self.path, self.now + timedelta(days=gap))
            self.assertEqual(info['start'], '2026-11-24T08:30:00+00:00')

    def test_failed_platform_and_other_machines_or_projects_are_independent(self):
        history.complete(self.path, self.now, self.now)
        with patch('platform.node', return_value='other-host'):
            other = history.state_path(self.project, 'codex')
        for key in (other, history.state_path(self.project, 'claude'),
                    history.state_path(self.home / '项目 one-copy', 'codex')):
            self.assertFalse(key.exists())
            self.assertEqual(history.plan(key, self.now)['mode'], 'initial')
        self.assertNotIn('项目', str(self.path.relative_to(self.home)))

    def test_full_review_does_not_move_progress_when_only_planning(self):
        history.complete(self.path, self.now, self.now)
        before = self.path.read_bytes()
        self.assertIsNone(history.plan(self.path, self.now, full=True)['start'])
        self.assertEqual(self.path.read_bytes(), before)

    def test_late_completion_does_not_rewind(self):
        history.complete(self.path, self.now, self.now)
        history.complete(self.path, self.now - timedelta(days=1), self.now)
        self.assertEqual(history.plan(self.path, self.now)['start'], '2026-11-24T08:30:00+00:00')

    def test_invalid_or_future_time_rejected(self):
        for end in (self.now.replace(tzinfo=None), self.now + timedelta(minutes=1)):
            with self.assertRaises(ValueError):
                history.complete(self.path, end, self.now)
        self.assertFalse(self.path.exists())

    def test_corruption_does_not_silently_reset_or_overwrite(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_text('broken')
        with self.assertRaises(ValueError):
            history.plan(self.path, self.now)
        with self.assertRaises(ValueError):
            history.complete(self.path, self.now, self.now)
        self.assertEqual(self.path.read_text(), 'broken')

    def test_concurrent_writer_is_not_overwritten(self):
        history.complete(self.path, self.now, self.now)
        pending = self.path.with_suffix('.pending')
        pending.write_text('busy')
        later = self.now + timedelta(hours=1)
        with self.assertRaises(FileExistsError):
            history.complete(self.path, later, later)
        self.assertEqual(pending.read_text(), 'busy')
        self.assertEqual(history.previous(self.path, later), self.now)

    def test_cli_requires_explicit_platform_and_project(self):
        cmd = [sys.executable, '-B', str(SCRIPTS/'history_window.py')]
        for args in ([], ['--project', str(self.project)],
                     ['--platform', 'codex', '--project', 'relative']):
            self.assertNotEqual(subprocess.run(cmd + args, capture_output=True).returncode, 0)


if __name__ == '__main__':
    unittest.main()
