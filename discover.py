"""Read-only Devin Desktop localization discovery. No network or app writes."""
import argparse
import json
import os
from pathlib import Path

def candidates():
    for var in ('LOCALAPPDATA','ProgramFiles','ProgramFiles(x86)'):
        base = os.environ.get(var)
        if not base:
            continue
        for parent in (Path(base), Path(base)/'Programs'):
            if parent.is_dir():
                for child in parent.iterdir():
                    if child.is_dir() and 'devin' in child.name.lower():
                        yield child
    if os.name == 'nt':
        import winreg
        for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            for key in (r'Software\Microsoft\Windows\CurrentVersion\Uninstall',r'Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall'):
                try:
                    with winreg.OpenKey(hive,key) as root:
                        for i in range(winreg.QueryInfoKey(root)[0]):
                            try:
                                with winreg.OpenKey(root,winreg.EnumKey(root,i)) as entry:
                                    name=winreg.QueryValueEx(entry,'DisplayName')[0]
                                    if 'devin' in name.lower():
                                        location=winreg.QueryValueEx(entry,'InstallLocation')[0]
                                        if location: yield Path(location)
                            except OSError: continue
                except OSError: continue

def read_json(path):
    if path.stat().st_size > 32*1024*1024:
        raise ValueError('Resource too large')
    return json.loads(path.read_text(encoding='utf-8-sig'))

def scan(root):
    app=root/'resources'/'app'
    if not app.is_dir(): return None
    result={'root':str(root),'extensions':{},'core_resources':[]}
    for name in ('product.json','package.json'):
        try:
            data=read_json(app/name)
            result[name]={k:data[k] for k in ('name','nameShort','version','commit') if k in data}
        except (OSError,ValueError): pass
    ext=app/'extensions'
    if ext.is_dir():
        for folder in sorted(ext.iterdir()):
            try:
                manifest=read_json(folder/'package.json')
                target=manifest['publisher']+'.'+manifest['name']
                resources={}
                for p in (folder/'package.nls.json',folder/'l10n'/'bundle.l10n.json'):
                    if p.is_file():
                        data=read_json(p)
                        if isinstance(data,dict):
                            resources[p.relative_to(folder).as_posix()]={k:v for k,v in data.items() if isinstance(v,str)}
                if resources: result['extensions'][target]=resources
            except (OSError,ValueError,KeyError,TypeError): continue
    for name in ('nls.keys.json','nls.messages.json','nls.metadata.json'):
        p=app/'out'/name
        if p.is_file(): result['core_resources'].append({'path':str(p),'bytes':p.stat().st_size})
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path)
    parser.add_argument('--output',type=Path,default=Path('devin-scan.json'))
    args=parser.parse_args()
    roots=[args.root] if args.root else list(candidates())
    reports=[]
    for root in sorted(set(p.resolve() for p in roots)):
        report=scan(root)
        if report: reports.append(report)
    if not reports: parser.error('Devin resources/app not found; use --root')
    with args.output.open('x',encoding='utf-8') as f:
        json.dump(reports,f,ensure_ascii=False,indent=2)
    print('Report:',args.output,'Installations:',len(reports))

if __name__=='__main__': main()
