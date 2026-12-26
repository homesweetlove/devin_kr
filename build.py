import argparse
import json
import re
from pathlib import Path

RESERVED = re.compile(r'(?i:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])')


def valid_extension_id(target):
    return (isinstance(target, str)
            and len(target + '.i18n.json') <= 255
            and re.fullmatch(r'[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+', target)
            and not RESERVED.fullmatch(target.split('.')[0]))


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate JSON key: {key!r}')
        result[key] = value
    return result


def nonempty_key(key):
    return isinstance(key, str) and bool(key.strip())


def validate_package_keys(mapping, report):
    """Check package.nls.json translations against exactly one scanned installation."""
    if not isinstance(report, list) or len(report) != 1 or not isinstance(report[0], dict):
        raise ValueError('Scan report must contain exactly one installation; use discover.py --root')
    extensions = report[0].get('extensions')
    if not isinstance(extensions, dict) or not isinstance(mapping, dict):
        raise ValueError('Invalid scan report or mapping')
    known = {key.casefold(): value for key, value in extensions.items()}
    for target, modules in mapping.items():
        if not isinstance(modules, dict):
            raise ValueError(f'Invalid module mapping: {target!r}')
        resources = known.get(target.casefold())
        if not isinstance(resources, dict):
            raise ValueError(f'Extension not in scan report: {target!r}')
        for module, strings in modules.items():
            if module != 'package':
                raise ValueError(f'Module {module!r} cannot be verified from package.nls.json')
            source = resources.get('package.nls.json')
            if not isinstance(source, dict) or not isinstance(strings, dict):
                raise ValueError(f'No package strings found for {target!r}')
            for key, value in strings.items():
                if key not in source:
                    raise ValueError(f'Unknown source key: {target!r}/{key!r}')
                if not isinstance(source[key], str) or not isinstance(value, str):
                    raise ValueError(f'Invalid source or translation: {target!r}/{key!r}')
                # Numeric placeholders are positional; translators may reorder them.
                tokens = lambda message: sorted(re.findall(r'\{\d+\}', message))
                if tokens(source[key]) != tokens(value):
                    raise ValueError(f'Placeholder mismatch: {target!r}/{key!r}')


def build(mapping, out):
    if not isinstance(mapping, dict) or not mapping:
        raise ValueError('Expected nonempty extension mapping')
    entries = []
    seen = set()
    for target, contents in mapping.items():
        if not valid_extension_id(target):
            raise ValueError(f'Invalid extension ID: {target!r}')
        if target.casefold() in seen:
            raise ValueError(f'Duplicate extension ID: {target!r}')
        seen.add(target.casefold())
        if not isinstance(contents, dict) or not contents:
            raise ValueError('Expected module mapping')
        for module, strings in contents.items():
            if (not nonempty_key(module) or not isinstance(strings, dict) or not strings
                    or not all(nonempty_key(k) and isinstance(v, str) and v.strip()
                               for k, v in strings.items())):
                raise ValueError(f'Invalid translations for {target!r}/{module!r}')
        entries.append((target, contents))
    translations = []
    files = {}
    for target, contents in entries:
        name = target + '.i18n.json'
        files[name] = json.dumps({'version':'1.0.0','contents':contents}, ensure_ascii=False, indent=2)
        translations.append({'id':target,'path':'./'+name})
    manifest = {'name':'devin-kr','displayName':'Devin Korean (Experimental)','publisher':'homesweetlove','version':'0.1.0','engines':{'vscode':'^1.75.0'},'categories':['Language Packs'],'contributes':{'localizations':[{'languageId':'ko','languageName':'Korean','localizedLanguageName':'한국어','translations':translations}]}}
    files['package.json'] = json.dumps(manifest, ensure_ascii=False, indent=2)
    files['README.md'] = '# Devin KR\nExperimental community translations.\n'
    # Validate encoding before creating any output; never overwrite an existing build.
    encoded = {name: data.encode('utf-8') for name, data in files.items()}
    out.mkdir(parents=True, exist_ok=False)
    created = []
    try:
        for name, data in encoded.items():
            path = out / name
            with path.open('xb') as stream:
                created.append(path)
                stream.write(data)
    except OSError:
        for path in reversed(created):
            try:
                path.unlink()
            except OSError:
                pass
        try:
            out.rmdir()
        except OSError:
            pass
        raise


def main():
    parser = argparse.ArgumentParser(description='Build a Korean language-pack source directory')
    parser.add_argument('mapping', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--scan-report', type=Path,
                        help='Validate package translations against a single-installation report')
    args = parser.parse_args()
    try:
        mapping = json.loads(args.mapping.read_text(encoding='utf-8-sig'),
                             object_pairs_hook=unique_object)
        if args.scan_report:
            report = json.loads(args.scan_report.read_text(encoding='utf-8-sig'),
                                object_pairs_hook=unique_object)
            validate_package_keys(mapping, report)
        build(mapping, args.output)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Build failed: {exc}\n')
    print('Created:', args.output)

if __name__ == '__main__':
    main()
