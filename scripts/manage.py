"""Read-only checks and explicit, limited document writes. Python 3.10+, stdlib only."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import quote, unquote, urlsplit

ASSETS = Path(__file__).resolve().parents[1]/'assets/templates'
START = '<!-- research-project-management:index:start -->'
END = '<!-- research-project-management:index:end -->'
STAGES = ('design','implementation','approvals','code-archive','results')
INIT_DIRS = ('experiments','wiki/discussion','wiki/experiments','wiki/formal')
INIT_FILES = (
    ('AGENTS.md','project/AGENTS.md'),
    ('experiments/AGENTS.md','project/experiments-AGENTS.md'),
    ('experiments/PROGRESS.md','PROGRESS.md'),
    ('wiki/AGENTS.md','wiki/AGENTS.md'),
    ('wiki/index.md','wiki/index.md'),
    ('wiki/log.md','wiki/log.md'),
    ('wiki/project.md','wiki/project.md'),
)


def extract_link_targets(text):
    cleaned = re.sub(r'(?ms)^([ \t]*)(`{3,}|~{3,})[^\n]*\n.*?^\1\2[^\n]*','',text)
    cleaned = re.sub(r'(`+)[^`\n]+?\1','',cleaned)
    targets = []
    for raw in re.findall(r'\[[^\]]*\]\(([^)]+)\)',cleaned):
        raw = raw.strip()
        if not raw:continue
        if raw.startswith('<') and '>' in raw:
            target = raw[1:raw.index('>')]
        else:
            target = raw.split()[0]
        targets.append(target)
    return targets


def git(root, *args):
    result = subprocess.run(['git','-C',str(root),*args],capture_output=True,text=True)
    if result.returncode:
        raise ValueError(result.stderr.strip() or 'Git command failed')
    return result.stdout.strip()


def local(root, relative):
    """Managed paths must stay within root and never traverse symlinks."""
    p = root/relative
    if p.resolve() != p or not p.is_relative_to(root):
        raise ValueError(f'Unsafe managed path: {relative}')
    return p


def documents(root):
    for filename in ('AGENTS.md','README.md','CLAUDE.md'):
        p=root/filename
        if p.is_file():yield p
    for folder in ('wiki','experiments','docs'):
        base_root=local(root,folder)
        for base, dirs, files in os.walk(base_root,followlinks=False):
            dirs[:] = sorted(d for d in dirs if d not in ('outputs','analysis','__pycache__') and not (Path(base)/d).is_symlink())
            for name in sorted(files):
                p=Path(base)/name
                if p.suffix=='.md' and not p.is_symlink():yield p


def inspect_project(root):
    errors=[];warnings=[]
    required=['AGENTS.md','experiments/AGENTS.md','experiments/PROGRESS.md']
    required += ['wiki/'+x for x in ('AGENTS.md','index.md','log.md','project.md')]
    required += ['wiki/'+x for x in ('discussion','experiments','formal')]
    for name in required:
        if not local(root,name).exists():errors.append(f'Missing: {name}')
    wiki=local(root,'wiki')
    if wiki.exists():
        allowed={'discussion','experiments','formal','AGENTS.md','index.md','log.md','project.md'}
        for p in wiki.iterdir():
            if p.name=='.DS_Store':continue
            if p.name not in allowed:errors.append(f'Unexpected wiki entry: {p.name}')
            if p.is_symlink():errors.append(f'Symlink in wiki structure: {p.name}')
    experiments=local(root,'experiments')
    progress=root/'experiments/PROGRESS.md'
    progress_text=progress.read_text(encoding='utf-8') if progress.is_file() else None
    experiment_dirs=set()
    if experiments.exists():
        for d in sorted(experiments.iterdir()):
            if not d.is_dir() or d.name.startswith('_'):continue
            local(root,str(d.relative_to(root)))
            experiment_dirs.add(d.name)
            try:
                data=json.loads((d/'study.json').read_text(encoding='utf-8'))
                if data.get('schema_version')!=1 or data.get('name')!=d.name or type(data.get('historical_import')) is not bool:
                    raise ValueError('Invalid identity/schema')
                for section,keys in [('base',('branch','commit','worktree')),('development',('branch','worktree'))]:
                    if not isinstance(data.get(section),dict) or not set(keys)<=data[section].keys():raise ValueError(f'Missing {section} fields')
                    if not data['historical_import']:
                        if any(not isinstance(data[section][k],str) or not data[section][k].strip() for k in keys):raise ValueError(f'Incomplete {section}')
                        if not Path(data[section]['worktree']).is_absolute():raise ValueError(f'{section}.worktree must be absolute')
                if not data['historical_import'] and not re.fullmatch(r'[0-9a-fA-F]{40}|[0-9a-fA-F]{64}',data['base']['commit']):raise ValueError('Base commit must be full hash')
            except (OSError,ValueError,TypeError) as exc:errors.append(f'{d.name}/study.json: {exc}')
            for stage in STAGES:
                if not (d/'docs'/f'{stage}.md').is_file():errors.append(f'Missing stage document: {d.name}/{stage}')
            for area in ('configs','outputs'):
                if not (d/area).is_dir():errors.append(f'Missing directory: {d.name}/{area}')
            if not (wiki/'experiments'/f'{d.name}.md').exists():warnings.append(f'No wiki experiment page: {d.name}')
            if progress_text is not None and not re.search(rf'(?<![\w.-]){re.escape(d.name)}(?![\w.-])',progress_text):
                warnings.append(f'No progress entry detected: {d.name}; verify manually')
    if (wiki/'experiments').is_dir():
        for p in sorted((wiki/'experiments').glob('*.md')):
            if p.stem not in experiment_dirs:
                warnings.append(f'Wiki experiment page has no matching experiments/ directory: {p.stem}')
    if (wiki/'discussion').is_dir():
        for p in sorted((wiki/'discussion').glob('*.md')):
            if not re.match(r'^\d{8}-',p.name):
                warnings.append(f'Discussion filename does not start with YYYYMMDD-: {p.name}')
    count=0
    for p in documents(root):
        for target in extract_link_targets(p.read_text(encoding='utf-8')):
            if urlsplit(target).scheme or target.startswith('#'):continue
            count+=1
            path=unquote(target.split('#',1)[0])
            if path and not (p.parent/path).exists():errors.append(f'Broken link {p.relative_to(root)}: {target}')
    try:
        state={'branch':git(root,'branch','--show-current'),'commit':git(root,'rev-parse','HEAD'),'changes':git(root,'status','--short')}
        tracked=git(root,'ls-files').splitlines()
        tracked_outputs=[p for p in tracked if p.startswith('experiments/') and '/outputs/' in p]
        if tracked_outputs:
            sample=', '.join(tracked_outputs[:5])
            extra=f' (+{len(tracked_outputs)-5} more)' if len(tracked_outputs)>5 else ''
            errors.append(f'Experiment outputs are tracked by Git ({len(tracked_outputs)}): {sample}{extra}')
        if state['changes']:warnings.append('Git working tree is dirty; this does not authorize or block ordinary documentation edits')
    except ValueError as exc:state=None;warnings.append(str(exc))
    return {'valid':not errors,'errors':errors,'warnings':warnings,'links_checked':count,'git':state,
            'boundary':'Structural checks do not certify research results, approvals or stage completion.'}


def init_project(root, write):
    created_dirs=[];created_files=[];skipped=[]
    for rel in INIT_DIRS:
        p=local(root,rel)
        if p.exists():skipped.append(rel)
        else:
            created_dirs.append(rel)
            if write:p.mkdir(parents=True,exist_ok=True)
    for rel,template in INIT_FILES:
        p=local(root,rel)
        if p.exists():skipped.append(rel)
        else:
            created_files.append(rel)
            if write:
                p.parent.mkdir(parents=True,exist_ok=True)
                with open(p,'x',encoding='utf-8') as handle:
                    handle.write((ASSETS/template).read_text(encoding='utf-8'))
    return {'valid':True,'written':write,'created_dirs':created_dirs,'created_files':created_files,'skipped':skipped,
            'next':'Agent fills project-specific rules, goals and .gitignore rules; this command never overwrites existing files or modifies Git.'}


def create_experiment(root, args):
    if not re.fullmatch(r'[^\W_][\w.-]*',args.name) or args.name in ('.','..'):
        raise ValueError('Experiment name must start with a letter/digit and contain only letters, digits, _, . or -')
    target=local(root,'experiments/'+args.name)
    if target.exists():raise ValueError('Experiment already exists; no overwrite')
    base=Path(args.base_worktree)
    development=Path(args.development_worktree)
    if not base.is_absolute() or not development.is_absolute():raise ValueError('Worktree paths must be absolute')
    base=base.resolve();development=development.resolve()
    if Path(git(base,'rev-parse','--show-toplevel')).resolve()!=base:raise ValueError('Base must be a Git worktree root')
    if not re.fullmatch(r'[0-9a-fA-F]{40}|[0-9a-fA-F]{64}',args.base_commit):raise ValueError('Supply the full approved base commit')
    actual=git(base,'rev-parse','--verify','refs/heads/'+args.base_branch+'^{commit}')
    if actual!=args.base_commit.lower() or git(base,'rev-parse','HEAD')!=actual or git(base,'branch','--show-current')!=args.base_branch:
        raise ValueError('Base branch, checkout HEAD and approved commit must agree')
    if git(base,'status','--porcelain'):raise ValueError('Base worktree is dirty; resolve and reconfirm the base before creation')
    git(base,'check-ref-format','--branch',args.development_branch)
    if args.development_branch==args.base_branch:raise ValueError('Development must use a new branch name')
    if subprocess.run(['git','-C',str(base),'show-ref','--verify','--quiet','refs/heads/'+args.development_branch]).returncode==0:
        raise ValueError('Development branch already exists; agree on a new branch strategy')
    data={'schema_version':1,'name':args.name,'historical_import':False,
          'base':{'branch':args.base_branch,'commit':actual,'worktree':str(base)},
          'development':{'branch':args.development_branch,'worktree':str(development)}}
    if args.family:data['family']=args.family
    content={'study.json':json.dumps(data,ensure_ascii=False,indent=2)+'\n'}
    for p in sorted((ASSETS/'experiment').rglob('*.md')):
        content[str(p.relative_to(ASSETS/'experiment'))]=p.read_text(encoding='utf-8').replace('{{experiment_name}}',args.name)
    if args.write:
        target.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='.study-',dir=target.parent) as temporary:
            stage=Path(temporary)/args.name;stage.mkdir()
            for name,text in content.items():
                p=stage/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf-8')
            for area in ('runs','evaluations','validation','analysis'):(stage/'outputs'/area).mkdir(parents=True)
            if target.exists() or target.is_symlink():raise ValueError('Destination appeared; refusing overwrite')
            stage.rename(target)
    return {'written':args.write,'target':str(target),'files':sorted(content),'study':data,
            'next':'Agent records actual existing user confirmation, updates PROGRESS and wiki design placeholder; this command creates no approval, Git branch or worktree.'}


def wiki_index(root, write):
    wiki=local(root,'wiki');path=local(root,'wiki/index.md')
    old=path.read_text(encoding='utf-8')
    sections=[START]
    for folder,label in [('discussion','讨论'),('experiments','实验'),('formal','正式总结')]:
        directory=local(root,'wiki/'+folder)
        if not directory.is_dir():raise ValueError(f'Missing wiki/{folder}')
        sections += ['','## '+label,'']
        files=sorted(directory.glob('*.md'),key=lambda p:p.name,reverse=folder=='discussion')
        if not files:sections.append('暂无；formal 仅在明确要求时生成。' if folder=='formal' else '暂无。')
        for p in files:
            local(root,str(p.relative_to(root)))
            text=p.read_text(encoding='utf-8');heading=re.search(r'^#\s+(.+)$',text,re.M)
            title=(heading.group(1) if heading else p.stem).replace('[','\\[').replace(']','\\]')
            status=re.search(r'^状态[：:]\s*(.+)$',text,re.M)
            suffix=' — '+(status.group(1) if status else '状态未注明') if folder=='experiments' else ''
            sections.append(f'- [{title}]({quote(str(p.relative_to(wiki)),safe="/.-_")}){suffix}')
    sections += ['',END];block='\n'.join(sections)
    if START in old or END in old:
        if old.count(START)!=1 or old.count(END)!=1 or old.index(START)>old.index(END):raise ValueError('Malformed managed index markers')
        start=old.index(START);end=old.index(END)+len(END)
        new=old[:start]+block+old[end:]
    else:new=old.rstrip()+'\n\n'+block+'\n'
    changed=new!=old
    if write and changed:
        # Same-directory replace avoids a half-written index; preserve permissions.
        fd,name=tempfile.mkstemp(prefix='.index-',dir=wiki)
        try:
            with os.fdopen(fd,'w',encoding='utf-8') as handle:handle.write(new)
            os.chmod(name,path.stat().st_mode & 0o777)
            os.replace(name,path)
        finally:
            if os.path.exists(name):os.unlink(name)
    return {'valid':not changed or write,'changed':changed,'written':write and changed,'preview':block,
            'next':'Agent updates wiki/log.md with the actual maintenance action. Existing prose outside markers is preserved; review any older hand-maintained lists.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path.cwd())
    commands=parser.add_subparsers(dest='command',required=True)
    commands.add_parser('check')
    init_cmd=commands.add_parser('init');init_mode=init_cmd.add_mutually_exclusive_group();init_mode.add_argument('--write',action='store_true');init_mode.add_argument('--dry-run',action='store_true')
    create=commands.add_parser('new-experiment');create.add_argument('name')
    for field in ('base-branch','base-commit','base-worktree','development-branch','development-worktree'):create.add_argument('--'+field,required=True)
    create.add_argument('--family')
    mode=create.add_mutually_exclusive_group();mode.add_argument('--write',action='store_true');mode.add_argument('--dry-run',action='store_true')
    index=commands.add_parser('wiki-index');mode=index.add_mutually_exclusive_group();mode.add_argument('--write',action='store_true');mode.add_argument('--check',action='store_true')
    args=parser.parse_args();root=args.root.resolve()
    try:
        if not root.is_dir():raise ValueError('Project root must exist')
        if args.command=='check':result=inspect_project(root)
        elif args.command=='init':result=init_project(root,args.write)
        elif args.command=='new-experiment':result=create_experiment(root,args)
        else:result=wiki_index(root,args.write)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0 if result.get('valid',True) else 1
    except (OSError,ValueError,KeyError) as error:
        print(json.dumps({'valid':False,'errors':[str(error)]},ensure_ascii=False),file=__import__('sys').stderr)
        return 2

if __name__=='__main__':raise SystemExit(main())
