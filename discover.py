"""Read-only Devin Desktop localization discovery. No network or app writes."""
import argparse
import json
import os
from pathlib import Path
from build import valid_extension_id, unique_object

MAX_JSON_BYTES = 32 * 1024 * 1024


def children(path):
    try:
        return sorted(path.iterdir())
    except OSError:
        return []

def candidates():
    for var in ('LOCALAPPDATA','ProgramFiles','ProgramFiles(x86)'):
        base = os.environ.get(var)
        if not base:
            continue
        for parent in (Path(base), Path(base)/'Programs'):
            if parent.is_dir():
                for child in children(parent):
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
                                    if isinstance(name, str) and 'devin' in name.lower():
                                        location=winreg.QueryValueEx(entry,'InstallLocation')[0]
                                        if isinstance(location, str) and location: yield Path(os.path.expandvars(location))
                            except OSError: continue
                except OSError: continue

def read_json(path):
    with path.open('rb') as stream:
        raw = stream.read(MAX_JSON_BYTES + 1)
    if len(raw) > MAX_JSON_BYTES:
        raise ValueError('Resource too large')
    data = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique_object)
    if not isinstance(data, dict):
        raise ValueError('Expected JSON object')
    return data


def within(path, parent):
    try:
        return path.resolve().is_relative_to(parent.resolve())
    except (OSError, RuntimeError):
        return False

def scan(root):
    app=root/'resources'/'app'
    if not app.is_dir() or not within(app, root): return None
    result={'root':str(root),'extensions':{},'core_resources':[], 'warnings': []}
    warnings = result['warnings']
    for name in ('product.json','package.json'):
        try:
            path = app/name
            if not path.is_file(): continue
            if not within(path, app): raise ValueError('External resource')
            data=read_json(path)
            result[name]={k:data[k] for k in ('name','nameShort','version','commit') if k in data}
        except (OSError,ValueError): warnings.append(f'Skipped {name}')
    ext=app/'extensions'
    if ext.is_dir() and within(ext, app):
        seen = set()
        for folder in children(ext):
            if not folder.is_dir() or not within(folder, ext): continue
            try:
                path = folder/'package.json'
                if not within(path, folder): raise ValueError('External manifest')
                manifest=read_json(path)
                target=manifest['publisher']+'.'+manifest['name']
                if not valid_extension_id(target): raise ValueError('Invalid extension ID')
                if target.casefold() in seen:
                    warnings.append(f'Duplicate extension ID: {target}')
                    continue
                resources={}
                for p in (folder/'package.nls.json',folder/'l10n'/'bundle.l10n.json'):
                    try:
                        if not p.is_file(): continue
                        if not within(p, folder): raise ValueError('External resource')
                        data=read_json(p)
                        strings = {k:v for k,v in data.items() if isinstance(v,str)}
                        if strings: resources[p.relative_to(folder).as_posix()] = strings
                    except (OSError,ValueError):
                        warnings.append(f'Skipped {target}/{p.relative_to(folder).as_posix()}')
                if resources:
                    result['extensions'][target]=resources
                    seen.add(target.casefold())
            except (OSError,ValueError,KeyError,TypeError):
                warnings.append(f'Skipped extension manifest: {folder.name}')
    for name in ('nls.keys.json','nls.messages.json','nls.metadata.json'):
        p=app/'out'/name
        try:
            if p.is_file() and within(p, app):
                result['core_resources'].append({'path':str(p),'bytes':p.stat().st_size})
        except OSError:
            warnings.append(f'Skipped out/{name}')
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path)
    parser.add_argument('--output',type=Path,default=Path('devin-scan.json'))
    args=parser.parse_args()
    roots=[args.root] if args.root else list(candidates())
    reports=[]
    resolved = set()
    for path in roots:
        try:
            resolved.add(path.resolve())
        except (OSError, RuntimeError):
            continue
    for root in sorted(resolved):
        report=scan(root)
        if report: reports.append(report)
    if not reports: parser.error('Devin resources/app not found; use --root')
    try:
        data = json.dumps(reports,ensure_ascii=False,indent=2).encode('utf-8')
        with args.output.open('xb') as f:
            f.write(data)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Could not save report: {exc}\n')
    print('Report:',args.output,'Installations:',len(reports))

if __name__=='__main__': main()
