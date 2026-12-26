import json
import re
import sys
from pathlib import Path


def build(mapping, out):
    if not isinstance(mapping, dict) or not mapping:
        raise ValueError('Expected nonempty extension mapping')
    entries = []
    for target, contents in mapping.items():
        if not re.fullmatch(r'[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+', target):
            raise ValueError('Invalid extension ID: ' + target)
        if not isinstance(contents, dict) or not contents:
            raise ValueError('Expected module mapping')
        for module, strings in contents.items():
            if not isinstance(strings, dict) or not strings or not all(isinstance(v, str) and v.strip() for v in strings.values()):
                raise ValueError('Invalid translations')
        entries.append((target, contents))
    out.mkdir(parents=True, exist_ok=False)
    translations = []
    for target, contents in entries:
        name = target + '.i18n.json'
        (out / name).write_text(json.dumps({'version':'1.0.0','contents':contents}, ensure_ascii=False, indent=2), encoding='utf-8')
        translations.append({'id':target,'path':'./'+name})
    manifest = {'name':'devin-kr','displayName':'Devin Korean (Experimental)','publisher':'homesweetlove','version':'0.1.0','engines':{'vscode':'^1.75.0'},'categories':['Language Packs'],'contributes':{'localizations':[{'languageId':'ko','languageName':'Korean','localizedLanguageName':'한국어','translations':translations}]}}
    (out/'package.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    (out/'README.md').write_text('# Devin KR\nExperimental community translations.\n', encoding='utf-8')

if __name__ == '__main__':
    build(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')), Path(sys.argv[2]))
