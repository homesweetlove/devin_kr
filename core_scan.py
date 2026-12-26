"""Export selected core localization strings, without modifying Devin Desktop."""
import argparse
from datetime import datetime
import json
from pathlib import Path

from discover import MAX_JSON_BYTES, candidates, within
from build import unique_object


def read_array(path, root):
    if not within(path, root):
        raise ValueError('Resource points outside installation')
    with path.open('rb') as stream:
        data = stream.read(MAX_JSON_BYTES + 1)
    if len(data) > MAX_JSON_BYTES:
        raise ValueError('Resource too large')
    value = json.loads(data.decode('utf-8-sig'), object_pairs_hook=unique_object)
    if not isinstance(value, list):
        raise ValueError(f'Expected JSON array: {path.name}')
    return value


def extract(keys, messages, keywords):
    """Pair module keys and flat messages using their original positional order."""
    if not isinstance(keys, list) or not isinstance(messages, list):
        raise ValueError('Expected key and message arrays')
    if not keywords or not all(isinstance(word, str) and word.strip() for word in keywords):
        raise ValueError('At least one nonempty search term is required')
    terms = tuple(word.casefold() for word in keywords)
    if not all(isinstance(message, str) for message in messages):
        raise ValueError('Expected string messages')

    def matches(value):
        return any(term in value.casefold() for term in terms)

    index = 0
    modules = {}
    module_index = []
    for row in keys:
        if (not isinstance(row, list) or len(row) != 2 or not isinstance(row[0], str)
                or not isinstance(row[1], list)
                or not all(isinstance(key, str) for key in row[1])):
            raise ValueError('Unexpected NLS key structure')
        module, module_keys = row
        module_index.append({'module': module, 'count': len(module_keys)})
        whole_module = matches(module)
        for key in module_keys:
            if index >= len(messages):
                raise ValueError('NLS key/message count mismatch')
            message = messages[index]
            index += 1
            if whole_module or matches(key) or matches(message):
                modules.setdefault(module, []).append({'key': key, 'message': message})
    if index != len(messages):
        raise ValueError('NLS key/message count mismatch')
    return {
        'keywords': keywords,
        'total_modules': len(keys),
        'total_messages': len(messages),
        'selected_modules': len(modules),
        'selected_messages': sum(len(entries) for entries in modules.values()),
        'modules': modules,
        'module_index': module_index,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, help='Devin installation folder')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--match', action='append', help='Search term; repeat to include more terms')
    args = parser.parse_args()
    roots = [args.root] if args.root else list(candidates())
    valid = set()
    for root in roots:
        try:
            root = root.resolve()
            folder = root / 'resources' / 'app' / 'out'
            if within(folder, root) and all((folder / name).is_file() for name in
                                           ('nls.keys.json', 'nls.messages.json')):
                valid.add(root)
        except (OSError, RuntimeError):
            continue
    if len(valid) != 1:
        parser.error('Expected one Devin core installation; specify --root')
    root = valid.pop()
    folder = root / 'resources' / 'app' / 'out'
    output = args.output or Path('devin-core-scan-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f') + '.json')
    try:
        keys = read_array(folder / 'nls.keys.json', root)
        messages = read_array(folder / 'nls.messages.json', root)
        result = extract(keys, messages, args.match or ['devin', 'cognition', 'windsurf'])
        data = json.dumps(result, ensure_ascii=False, indent=2).encode('utf-8')
        with output.open('xb') as stream:
            stream.write(data)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Core scan failed: {exc}\n')
    print('Report:', output)
    print('Core messages:', result['total_messages'], 'Selected:', result['selected_messages'])


if __name__ == '__main__':
    main()
