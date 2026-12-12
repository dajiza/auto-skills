"""Plan a history interval or explicitly mark a completed interval. No chat access."""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import sys


def state_path(project, source):
    key = platform.node() + '\0' + os.path.normcase(str(project.resolve()))
    digest = hashlib.sha256(key.encode('utf-8')).hexdigest()
    return Path.home() / '.auto-skills-state' / 'history' / digest / (source + '.txt')


def validate_time(value, now):
    if value.tzinfo is None or value > now:
        raise ValueError('进度时间必须含时区且不能晚于当前时间')
    return value.astimezone(timezone.utc)


def previous(path, now):
    try:
        text = path.read_text(encoding='ascii').strip()
    except FileNotFoundError:
        return None
    return validate_time(datetime.fromisoformat(text), now)


def plan(path, now, full=False):
    last = previous(path, now)
    if full:
        mode, start = 'full', None
    elif last is None:
        mode, start = 'initial', now - timedelta(days=90)
    else:
        mode, start = 'incremental', last - timedelta(days=7)
    return {'mode': mode, 'start': start.isoformat() if start else None,
            'end': now.isoformat()}


def complete(path, end, now):
    end = validate_time(end, now)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    # An exclusive pending file serializes writers. Never replace a newer checkpoint.
    pending = path.with_suffix('.pending')
    out = pending.open('x', encoding='ascii')
    replaced = False
    try:
        with out:
            last = previous(path, now)
            if last and last >= end:
                return last
            out.write(end.isoformat() + '\n')
            out.flush()
            os.fsync(out.fileno())
        os.replace(pending, path)
        replaced = True
        return end
    finally:
        if not replaced:
            pending.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--platform', choices=['claude', 'codex'], required=True)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--full', action='store_true', help='读取计划时不设起始时间')
    action.add_argument('--complete', metavar='END', help='成功处理后保存对应计划的 end')
    args = parser.parse_args()
    root = args.project
    if not root.is_absolute() or not root.is_dir():
        parser.error('请选择已存在的项目绝对路径')
    root = root.resolve()
    if root.parent == root or root == Path.home().resolve():
        parser.error('请指定项目，不要使用磁盘根或用户主目录')
    path = state_path(root, args.platform)
    now = datetime.now(timezone.utc)
    try:
        if args.complete is not None:
            result = {'processed_until': complete(path, datetime.fromisoformat(args.complete), now).isoformat()}
        else:
            result = plan(path, now, args.full)
    except (OSError, ValueError, OverflowError) as exc:
        print('无法处理本机历史进度，未推进。请核对时间、权限及正在运行的任务。', type(exc).__name__, file=sys.stderr)
        return 1
    print(json.dumps(dict(platform=args.platform, **result)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
