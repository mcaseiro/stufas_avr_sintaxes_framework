"""Deterministic doctrine layering and explicit override validation (CC-02).

No semantic inference: a rule is recognized only as '- RULE_ID: text'.
Legacy prose remains mandatory reading material but cannot be overridden by ID.
"""
from __future__ import annotations
import hashlib
import json
import pathlib
import re

LAYERS = ('doctrine/core', 'doctrine/global', 'doctrine/development',
          'doctrine/project', 'doctrine/project/extensions')
RULE = re.compile(r'^\s*-\s+([A-Z][A-Z0-9_]{2,63}):\s+(.+?)\s*$')
KEY = re.compile(r'^([a-z_]+):\s*(.*?)\s*$')

class DoctrineError(ValueError):
    pass

def metadata(content):
    if not content.startswith('---\n'):
        return {}, content
    end = content.find('\n---\n', 4)
    if end < 0:
        raise DoctrineError('Unterminated doctrine metadata')
    meta = {}
    for line in content[4:end].splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        match = KEY.fullmatch(line)
        if not match or match.group(1) in meta:
            raise DoctrineError('Invalid or duplicate doctrine metadata: ' + line)
        meta[match.group(1)] = match.group(2)
    return meta, content[end+5:]

def resolve(root):
    root = pathlib.Path(root)
    files, effective = [], {}
    for layer_index, layer in enumerate(LAYERS):
        directory = root / layer
        if not directory.is_dir():
            if layer_index < 4:
                raise DoctrineError('Required doctrine directory missing: ' + layer)
            continue
        # A doctrine file must not escape resolution by being nested, linked, or
        # disguised as a sample. Every Markdown document in the doctrine tree
        # is either included in the effective set or explicitly rejected.
        for candidate in directory.rglob('*.md'):
            if candidate.parent != directory and not (layer == 'doctrine/project' and candidate.parent == directory / 'extensions'):
                raise DoctrineError('Nested doctrine Markdown not supported: ' + str(candidate.relative_to(root)))
        for path in sorted(directory.glob('*.md')):
            if path.is_symlink():
                raise DoctrineError('Symlink doctrine forbidden: ' + str(path.relative_to(root)))
            if path.stat().st_size > 1_000_000:
                raise DoctrineError('Doctrine file exceeds 1 MB: ' + str(path.relative_to(root)))
            raw = path.read_bytes()
            try:
                meta, body = metadata(raw.decode('utf-8'))
            except UnicodeDecodeError as exc:
                raise DoctrineError('Non-UTF8 doctrine: ' + str(path)) from exc
            rel = path.relative_to(root).as_posix()
            declared = [x.strip() for x in meta.get('supersedes','').split(',') if x.strip()]
            if len(declared) != len(set(declared)):
                raise DoctrineError('Duplicate supersedes declaration: ' + rel)
            rules = {}
            in_fence = False
            fence_char = None
            fence_len = 0
            for line in body.splitlines():
                stripped = line.lstrip()
                fence = re.match(r'^(`{3,}|~{3,})', stripped)
                if fence:
                    marker = fence.group(1)
                    if not in_fence:
                        in_fence, fence_char, fence_len = True, marker[0], len(marker)
                    elif marker[0] == fence_char and len(marker) >= fence_len:
                        in_fence, fence_char, fence_len = False, None, 0
                    continue
                if in_fence:
                    continue
                match = RULE.match(line)
                if match:
                    rule_id, value = match.groups()
                    if rule_id in rules:
                        raise DoctrineError('Duplicate rule ID in ' + rel + ': ' + rule_id)
                    rules[rule_id] = value
            if in_fence:
                raise DoctrineError('Unterminated Markdown code fence: ' + rel)
            if in_fence:
                raise DoctrineError('Unterminated Markdown code fence: ' + rel)
            if in_fence:
                raise DoctrineError('Unterminated Markdown code fence: ' + rel)
            if in_fence:
                raise DoctrineError('Unterminated Markdown code fence: ' + rel)
            if declared and not rules:
                raise DoctrineError('Overrides declared without structured rules: ' + rel)
            for rule_id in declared:
                if rule_id not in rules or rule_id not in effective:
                    raise DoctrineError('Invalid supersedes rule in ' + rel + ': ' + rule_id)
                if effective[rule_id]['immutable']:
                    raise DoctrineError('Cannot override immutable rule: ' + rule_id)
            for rule_id, value in rules.items():
                prior = effective.get(rule_id)
                if prior and rule_id not in declared:
                    raise DoctrineError('Implicit override prohibited: ' + rule_id + ' in ' + rel)
                effective[rule_id] = {'value':value,'source':rel,'immutable':layer_index == 0,
                                      'supersedes':prior['source'] if prior else None}
            files.append({'path':rel,'sha256':hashlib.sha256(raw).hexdigest(),
                          'layer':layer,'rule_ids':list(rules),'supersedes':declared})
    if not any(f['layer']=='doctrine/core' for f in files):
        raise DoctrineError('No immutable core doctrine found')
    return {'files':files,'effective_rules':effective,
            'legacy_prose_policy':'All doctrine documents remain mandatory; unstructured prose is not automatically superseded.'}

def fingerprint(result):
    payload = json.dumps(result,sort_keys=True,separators=(',',':')).encode()
    return hashlib.sha256(payload).hexdigest()


def verify_sources(root, resolved):
    """Fail closed if any resolved doctrine source changed after resolution."""
    root = pathlib.Path(root)
    for entry in resolved['files']:
        path = root / entry['path']
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
            raise DoctrineError('Doctrine source changed or missing: ' + entry['path'])
    fresh = resolve(root)
    if fingerprint(fresh) != fingerprint(resolved):
        raise DoctrineError('Doctrine set changed since resolution')
    return True
