"""Read-only, content-verified Git provenance for durable KB audit events.

An event's Git HEAD is the observation point, not proof of a future commit.
A matching Git blob proves content presence, not authorship or event causality.
"""
import hashlib
import json
import subprocess
from pathlib import PurePosixPath

class RevisionError(ValueError):
    pass

def git(root, *args, allow_missing=False):
    result = subprocess.run(['git', *args], cwd=root, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, check=False)
    if result.returncode:
        if allow_missing:
            return None
        raise RevisionError('Git inspection failed: ' + result.stderr.decode('utf-8', 'replace').strip())
    return result.stdout

def reconcile(root, events, ref='HEAD'):
    """Return immutable, evidence-qualified mappings; never edit journal or Git."""
    tip = git(root, 'rev-parse', '--verify', ref+'^{commit}').decode().strip()
    results = []
    cache = {}
    for event in events:
        path = event['document']
        p = PurePosixPath(path)
        if (p.is_absolute() or '..' in p.parts or len(p.parts) < 3
                or p.parts[0] != 'knowledge' or p.suffix != '.md'):
            raise RevisionError('Unsafe journal document path: ' + path)
        wanted = event.get('new_sha256')
        if wanted is None:
            results.append({'sequence': event['sequence'], 'event_id': event['event_id'],
                            'document': path, 'status': 'deletion_not_reconciled', 'commit': None})
            continue
        if not isinstance(wanted, str) or len(wanted) != 64 or any(c not in '0123456789abcdef' for c in wanted):
            raise RevisionError('Invalid event SHA256')
        if path not in cache:
            history = git(root, 'rev-list', '--reverse', tip, '--', path).decode().splitlines()
            candidates = []
            for commit in history:
                data = git(root, 'show', commit + ':' + path, allow_missing=True)
                if data is not None:
                    candidates.append((commit, hashlib.sha256(data).hexdigest()))
            cache[path] = candidates
        matches = [commit for commit, digest in cache[path] if digest == wanted]
        results.append({'sequence': event['sequence'], 'event_id': event['event_id'],
                        'document': path, 'sha256': wanted,
                        'status': 'content_found' if matches else 'content_not_found',
                        'commit': matches[0] if matches else None,
                        'matching_history_commits': len(matches),
                        'meaning': 'earliest matching path-changing commit reachable from selected ref; not event attribution'})
    return {'schema': 'CC-GIT-RECONCILE-1', 'git_tip': tip, 'events': results,
            'warning': 'Read-only evidence. No commit attribution is written to the audit journal.'}
