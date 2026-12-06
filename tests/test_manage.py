import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1]/'scripts/manage.py'

class ManagementCLI(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/'project';self.root.mkdir()
        for d in ['wiki/discussion','wiki/experiments','wiki/formal','experiments']:(self.root/d).mkdir(parents=True,exist_ok=True)
        for p in ['AGENTS.md','wiki/AGENTS.md','wiki/log.md','wiki/project.md','experiments/AGENTS.md','experiments/PROGRESS.md']:
            (self.root/p).write_text('# Rules or record\n',encoding='utf-8')
        (self.root/'wiki/index.md').write_text('# Wiki\n\nHuman introduction.\n',encoding='utf-8')
        (self.root/'wiki/discussion/20261204-排序.md').write_text('# 排序讨论\n',encoding='utf-8')
        (self.root/'.gitignore').write_text('/experiments/*/outputs/\n',encoding='utf-8')
        self.git('init','-q','-b','main');self.git('add','.')
        self.git('-c','user.name=Test','-c','user.email=test@localhost','commit','-qm','fixture')
        self.commit=self.git('rev-parse','HEAD').strip()
    def git(self,*args):
        return subprocess.check_output(['git','-C',str(self.root),*args],text=True,stderr=subprocess.DEVNULL)
    def call(self,*args):
        return subprocess.run([sys.executable,str(CLI),'--root',str(self.root),*args],capture_output=True,text=True)
    def args(self,name='Trial'):
        return ['new-experiment',name,'--base-branch','main','--base-commit',self.commit,'--base-worktree',str(self.root),'--development-branch','exp/trial','--development-worktree',str(self.root.parent/'trial')]
    def snapshot(self):
        return {str(p.relative_to(self.root)):p.read_bytes() for p in self.root.rglob('*') if p.is_file() and '.git' not in p.parts}
    def test_default_creation_is_preview(self):
        before=self.snapshot();p=self.call(*self.args());self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(before,self.snapshot());self.assertFalse((self.root/'experiments/Trial').exists())
    def test_write_does_not_approve_or_change_git(self):
        before=(self.root/'experiments/PROGRESS.md').read_bytes()
        p=self.call(*self.args(),'--write');self.assertEqual(p.returncode,0,p.stderr)
        d=json.loads((self.root/'experiments/Trial/study.json').read_text())
        self.assertEqual(d['base']['commit'],self.commit);self.assertFalse(d['historical_import'])
        self.assertEqual(self.git('branch','--list').strip(),'* main')
        self.assertEqual(before,(self.root/'experiments/PROGRESS.md').read_bytes())
        self.assertNotIn('已批准',(self.root/'experiments/Trial/docs/approvals.md').read_text())
        self.assertFalse((self.root.parent/'trial').exists())
    def test_existing_target_never_overwritten(self):
        self.assertEqual(self.call(*self.args(),'--write').returncode,0)
        before=self.snapshot();self.assertNotEqual(self.call(*self.args(),'--write').returncode,0)
        self.assertEqual(before,self.snapshot())
    def test_base_mismatch_and_dirty_base(self):
        args=self.args();args[args.index('--base-commit')+1]='0'*40
        self.assertNotEqual(self.call(*args,'--write').returncode,0)
        (self.root/'dirty.txt').write_text('user work')
        self.assertNotEqual(self.call(*self.args(),'--write').returncode,0)
        self.assertFalse((self.root/'experiments/Trial').exists())
    def test_traversal_name(self):
        self.assertNotEqual(self.call(*self.args('../escape'),'--write').returncode,0)
        self.assertFalse((self.root/'escape').exists())
    def test_symlink_destination(self):
        (self.root/'experiments/Trial').symlink_to(self.root.parent,target_is_directory=True)
        self.assertNotEqual(self.call(*self.args(),'--write').returncode,0)
        self.assertFalse((self.root.parent/'Trial').exists())
    def test_index_preserves_human_text_and_formal(self):
        p=self.call('wiki-index','--check');self.assertNotEqual(p.returncode,0)
        self.assertEqual(self.call('wiki-index','--write').returncode,0)
        index=(self.root/'wiki/index.md').read_text();self.assertIn('Human introduction.',index);self.assertIn('20261204-',index)
        self.assertEqual(list((self.root/'wiki/formal').iterdir()),[])
        self.assertEqual(self.call('wiki-index','--check').returncode,0)
        self.assertEqual(self.call('wiki-index','--write').returncode,0)
        self.assertEqual(index,(self.root/'wiki/index.md').read_text())
    def test_check_reports_broken_link_without_writes(self):
        (self.root/'wiki/discussion/20261204-排序.md').write_text('# 排序\n[missing](missing.md)\n')
        before=self.snapshot();p=self.call('check');self.assertNotEqual(p.returncode,0)
        self.assertIn('missing.md',p.stdout);self.assertEqual(before,self.snapshot())
    def test_cli_cannot_advance_or_train(self):
        for command in ['approve','advance','train','merge']:
            self.assertNotEqual(self.call(command).returncode,0)
    def test_inline_code_and_titled_links(self):
        doc=self.root/'wiki/discussion/20261204-排序.md'
        doc.write_text('# 排序\n示例 `[假链接](does-not-exist.md)` 与合法 [索引](../index.md "Wiki 索引")\n',encoding='utf-8')
        p=self.call('check');self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        data=json.loads(p.stdout);self.assertTrue(data['valid']);self.assertEqual(data['errors'],[])
    def test_progress_substring_collision_and_ds_store(self):
        self.assertEqual(self.call(*self.args('exp1'),'--write').returncode,0)
        (self.root/'experiments/PROGRESS.md').write_text('# 进度\n| exp10 | ... |\n',encoding='utf-8')
        (self.root/'wiki/.DS_Store').write_bytes(b'\x00\x01')
        p=self.call('check');self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        data=json.loads(p.stdout)
        self.assertEqual(data['errors'],[])
        self.assertTrue(any('No progress entry detected: exp1' in w for w in data['warnings']))
    def test_tracked_outputs_reports_paths_and_orphan_warnings(self):
        self.assertEqual(self.call(*self.args('Trial'),'--write').returncode,0)
        out=self.root/'experiments/Trial/outputs/runs/r1.txt';out.write_text('x',encoding='utf-8')
        self.git('add','-f',str(out.relative_to(self.root)))
        (self.root/'wiki/experiments/orphan.md').write_text('# orphan\n',encoding='utf-8')
        (self.root/'wiki/discussion/no-date.md').write_text('# no date\n',encoding='utf-8')
        p=self.call('check');self.assertNotEqual(p.returncode,0)
        data=json.loads(p.stdout)
        self.assertTrue(any('experiments/Trial/outputs/runs/r1.txt' in e for e in data['errors']))
        self.assertTrue(any('orphan' in w for w in data['warnings']))
        self.assertTrue(any('no-date.md' in w for w in data['warnings']))
    def test_init_preview_and_non_overwrite(self):
        fresh=Path(self.tmp.name)/'fresh';fresh.mkdir()
        (fresh/'AGENTS.md').write_text('# Existing custom rules\n',encoding='utf-8')
        p=subprocess.run([sys.executable,str(CLI),'--root',str(fresh),'init'],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertFalse((fresh/'wiki').exists())
        p=subprocess.run([sys.executable,str(CLI),'--root',str(fresh),'init','--write'],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        data=json.loads(p.stdout)
        self.assertIn('AGENTS.md',data['skipped'])
        self.assertEqual((fresh/'AGENTS.md').read_text(encoding='utf-8'),'# Existing custom rules\n')
        check=subprocess.run([sys.executable,str(CLI),'--root',str(fresh),'check'],capture_output=True,text=True)
        self.assertEqual(check.returncode,0,check.stdout+check.stderr)
        idx=subprocess.run([sys.executable,str(CLI),'--root',str(fresh),'wiki-index','--check'],capture_output=True,text=True)
        self.assertEqual(idx.returncode,0,idx.stdout+idx.stderr)

if __name__=='__main__':unittest.main()
