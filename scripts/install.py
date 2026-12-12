"""Install only the global skill directories explicitly listed in skills.txt."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
APPS = ('.claude', '.agents', '.codex')


def linked(path):
    if path.is_symlink():
        return True
    # Directory junctions are reparse points, not ordinary symlinks.
    return os.name == 'nt' and os.path.lexists(path) and bool(
        getattr(path.lstat(), 'st_file_attributes', 0) & 0x400)


def link_dir(source, dest):
    if os.name != 'nt':
        dest.symlink_to(source, target_is_directory=True)
        return
    # Use data variables, not interpolated shell commands. No admin-only symlinks.
    ps = ("$ErrorActionPreference='Stop'; "
          "New-Item -ItemType Junction -Path $env:SKILL_DEST "
          "-Target $env:SKILL_SOURCE | Out-Null")
    subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', ps],
                   env=dict(os.environ, SKILL_SOURCE=str(source), SKILL_DEST=str(dest)),
                   check=True)


def manifest(root):
    names = (root / 'skills.txt').read_text(encoding='utf-8-sig').splitlines()
    if not names or len(names) != len(set(names)):
        raise RuntimeError('技能清单为空或存在重复项')
    for name in names:
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', name) or len(name) > 64:
            raise RuntimeError('无效技能名 ' + name)
        skill = root / name / 'SKILL.md'
        if linked(skill.parent) or linked(skill) or not skill.is_file():
            raise RuntimeError('主版不存在或是外部链接 ' + str(skill))
        head = skill.read_text(encoding='utf-8-sig').split('---', 2)
        if len(head) < 3 or head[0].strip() or ('name: ' + name) not in head[1].splitlines():
            raise RuntimeError('目录与技能名不符 ' + str(skill))
    return names


def matches(source, dest):
    return dest.is_dir() and dest.samefile(source)


def install(root, home, check=False, migrate=False, only=None):
    names = manifest(root)
    if only is not None:
        if only not in names:
            raise RuntimeError('技能未登记在 skills.txt 中')
        names = [only]
    pending = []
    conflicts = []
    for app in APPS:
        base = home / app / 'skills'
        for parent in (base.parent, base):
            if linked(parent) or (parent.exists() and not parent.is_dir()):
                raise RuntimeError('入口父目录异常，请人工核查 ' + str(parent))
        for name in names:
            dest, src = base / name, root / name
            if dest == root or dest in root.parents or src == dest:
                raise RuntimeError('请将仓库存放在技能入口之外')
            if matches(src, dest):
                continue
            exists = os.path.lexists(dest)
            pending.append((src, dest, exists))
            if exists:
                conflicts.append(dest)
    print('技能 {}，入口 {}，待处理 {}，同名冲突 {}'.format(
        len(names), len(APPS) * len(names), len(pending), len(conflicts)))
    if check or (conflicts and not migrate):
        for _, dest, exists in pending:
            print('冲突' if exists else '缺失', dest)
        if check:
            return not pending
        raise RuntimeError('未修改任何入口。先检查差异，确认保留备份后再用 --migrate')
    if not pending:
        return True

    backup = None
    if conflicts:
        parent = home / '.auto-skills-backups'
        if linked(parent):
            raise RuntimeError('备份目录不能是链接')
        parent.mkdir(mode=0o700, exist_ok=True)
        backup = Path(tempfile.mkdtemp(dir=str(parent), prefix='before-'))
        print('旧入口备份', backup, flush=True)

    moved, created = [], []
    try:
        for src, dest, exists in pending:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if exists:
                saved = backup / dest.relative_to(home)
                saved.parent.mkdir(parents=True, exist_ok=True)
                dest.rename(saved)
                moved.append((saved, dest))
            link_dir(src, dest)
            created.append((src, dest))
            if not matches(src, dest):
                raise RuntimeError('未指向主版本 ' + str(dest))
        for name in names:
            for app in APPS:
                dest = home / app / 'skills' / name
                if not matches(root / name, dest):
                    raise RuntimeError('安装后核对失败 ' + str(dest))
    except BaseException:
        # Only remove links made by this invocation, never recurse into a target.
        for src, dest in reversed(created):
            if linked(dest) and matches(src, dest):
                if os.name == 'nt':
                    dest.rmdir()
                else:
                    dest.unlink()
        for saved, dest in reversed(moved):
            if not os.path.lexists(dest):
                saved.rename(dest)
            else:
                print('入口已变化，请从备份检查', saved, file=sys.stderr)
        raise
    print('所有入口均已指向', root)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', help='只安装清单中指定的一个技能')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--check', action='store_true', help='只检查，未同步时返回 1')
    modes.add_argument('--migrate', action='store_true', help='将冲突项移入备份再建链')
    args = parser.parse_args()
    try:
        return 0 if install(ROOT, Path.home().resolve(), **vars(args)) else 1
    except (RuntimeError, OSError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
