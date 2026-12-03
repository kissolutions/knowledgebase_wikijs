"""Observe registered project files, retain decisions and regenerate the dashboard."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET

from render_project_dashboard import NS, charter_table, manifest_charter, render


def observe_file(path):
    """Reject files modified while being read."""
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        before = os.fstat(stream.fileno())
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    after = path.stat()
    if (before.st_size, before.st_mtime_ns, before.st_ino) != (
            after.st_size, after.st_mtime_ns, after.st_ino):
        raise OSError('File changed during observation')
    return digest.hexdigest()


def flag_review(element, reason):
    element.set('review-needed', 'true')
    previous = element.get('review-reason', '')
    if reason not in previous:
        element.set('review-reason', (previous + ' ' + reason).strip())


def reconcile(root, project_root, revisions, checked_at):
    """Refresh file observations. Return findings and charter display inputs."""
    if root.tag != NS + 'project-state' or root.get('schema-version') != '0.1':
        raise ValueError('Expected a KIS v0.1 project-state manifest')
    identifiers = [item.get('id') for item in root.iter() if item.get('id')]
    if len(set(identifiers)) != len(identifiers):
        raise ValueError('Manifest contains duplicate local IDs')
    sources = {source.get('id'): source for source in root.findall(f'{NS}sources/{NS}file')}
    unknown = set(revisions) - sources.keys()
    if unknown:
        raise ValueError('Revision supplied for unregistered sources: ' + ', '.join(sorted(unknown)))
    findings = []
    changed = {}
    for key, source in sources.items():
        location = source.get('location', '')
        if not location or '://' in location:
            source.set('availability', 'unknown')
            findings.append(f'{key}: local file observation unavailable for this location.')
            continue
        try:
            digest = observe_file(project_root / location)
        except OSError as error:
            source.set('availability', 'unavailable')
            findings.append(f'{key}: unavailable ({error}). Last successful observation retained.')
            continue
        old_hash = source.get('sha256')
        old_revision = source.get('revision')
        revision = revisions.get(key)
        content_changed = old_hash is not None and old_hash != digest
        revision_changed = revision is not None and old_revision is not None and old_revision != revision
        if content_changed or revision_changed:
            changed[key] = f'Source {key} changed since its previous observation. Review the affected evidence.'
            findings.append(changed[key])
        if content_changed and revision is None:
            findings.append(f'{key}: content changed. Confirm its official revision.')
        if old_hash is None:
            findings.append(f'{key}: initial content fingerprint recorded. Earlier content comparison is unknown.')
        source.set('sha256', digest)
        source.set('observed-at', checked_at)
        source.set('availability', 'available')
        if revision is not None:
            source.set('revision', revision)
            source.set('revision-sha256', digest)
        if source.get('revision') and source.get('revision-sha256') != digest:
            findings.append(f'{key}: confirm the official revision against the observed content.')

    # Evidence keeps the input revision/fingerprint applicable to its original decision or run.
    acceptances = {item.get('id'): item for item in root.findall(f'{NS}acceptances/{NS}acceptance')}
    for item in root.findall(f'{NS}validations/{NS}validation'):
        for evidence in item.findall(NS + 'evidence'):
            source_id = evidence.get('source-ref')
            source = sources.get(source_id)
            if source is None:
                findings.append(f'{item.get("id")}: unresolved evidence source {source_id}.')
                continue
            reason = changed.get(source_id)
            if source.get('availability') == 'available':
                for field in ('revision', 'sha256'):
                    if evidence.get(field) and source.get(field) and evidence.get(field) != source.get(field):
                        reason = f'Source {source_id} differs from the validation input {field}.'
            if reason:
                flag_review(item, reason)

    for node in root.findall(f'{NS}workflow/{NS}node'):
        for reference in node.findall(NS + 'acceptance-ref'):
            acceptance = acceptances.get(reference.get('ref'))
            if acceptance is None:
                findings.append(f'{node.get("id")}: unresolved acceptance {reference.get("ref")}.')
                continue
            for evidence in acceptance.findall(NS + 'evidence'):
                source_id = evidence.get('source-ref')
                source = sources.get(source_id)
                if source is None:
                    findings.append(f'{node.get("id")}: unresolved acceptance source {source_id}.')
                    continue
                reason = changed.get(source_id)
                if source.get('availability') == 'available':
                    for field in ('revision', 'sha256'):
                        if evidence.get(field) and source.get(field) and evidence.get(field) != source.get(field):
                            reason = f'Source {source_id} differs from the accepted input {field}.'
                if reason:
                    flag_review(reference, reason)

    for item in root.iter():
        if item.get('review-needed') in ('true', '1'):
            findings.append(f'Review pending: {item.get("name") or item.get("ref") or item.get("id")}. '
                            + item.get('review-reason', 'Disposition required.'))

    charter = None
    charter_error = None
    try:
        charter = manifest_charter(root, project_root)
        if charter:
            # Validate that the registered workbook or CSV can actually supply its Charter.
            charter_table(charter)
    except Exception as error:
        charter_error = f'EDR charter unavailable ({error}).'
        findings.append(charter_error)
        charter = None

    if not sources:
        findings.append('No project files registered. Source coverage is unknown.')
    entry = root.find(NS + 'reconciliation')
    if entry is None:
        entry = ET.SubElement(root, NS + 'reconciliation')
    entry.clear()
    entry.set('checked-at', checked_at)
    entry.set('status', 'needs-review' if findings else 'observed')
    ET.SubElement(entry, NS + 'summary').text = (
        f'Observed {sum(s.get("availability") == "available" for s in sources.values())}'
        f' of {len(sources)} registered files. Checked local file content and supplied revisions.'
        ' Domain versions, workbook template versions and register contents require their source adapters.')
    for finding in dict.fromkeys(findings):
        ET.SubElement(entry, NS + 'finding').text = finding
    root.set('generated-at', checked_at)
    return findings, charter, charter_error


def atomic_write(path, content):
    descriptor, temporary = tempfile.mkstemp(prefix=path.name + '.', dir=path.parent)
    try:
        with os.fdopen(descriptor, 'wb') as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--project-root', type=Path, help='Default is the manifest directory')
    parser.add_argument('--dashboard', type=Path, help='Optional regenerated standalone HTML')
    parser.add_argument('--playbooks', type=Path, help='Step summaries keyed by playbook definition')
    parser.add_argument('--revision', action='append', default=[], metavar='SOURCE_ID=REVISION',
                        help='Official revision read from an identified source record')
    args = parser.parse_args()
    revisions = {}
    for value in args.revision:
        key, separator, revision = value.partition('=')
        if not separator or not key or not revision or key in revisions:
            parser.error('Each --revision must specify a unique SOURCE_ID=REVISION')
        revisions[key] = revision
    manifest = args.manifest.resolve()
    if args.dashboard and args.dashboard.resolve() == manifest:
        parser.error('Dashboard and manifest must be different files')
    lock = manifest.with_name(manifest.name + '.reconcile.lock')
    try:
        descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        parser.error('Reconciliation lock exists. Confirm the previous run has finished before retrying.')
    try:
        os.close(descriptor)
        original = manifest.read_bytes()
        root = ET.fromstring(original)
        project_root = args.project_root or manifest.parent
        checked_at = datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')
        findings, charter, charter_error = reconcile(root, project_root, revisions, checked_at)
        steps = json.loads(args.playbooks.read_text(encoding='utf-8')) if args.playbooks else None
        html = render(root, charter, steps, charter_error) if args.dashboard else None
        # Recheck observations before saving; a later edit is picked up by the next run.
        for source in root.findall(f'{NS}sources/{NS}file'):
            if source.get('availability') == 'available':
                if observe_file(project_root / source.get('location')) != source.get('sha256'):
                    raise RuntimeError('A source changed during reconciliation. Retry with the current files.')
        if manifest.read_bytes() != original:
            raise RuntimeError('Manifest changed during reconciliation. Retry with the current manifest.')
        ET.register_namespace('', NS[1:-1])
        ET.indent(root, space='  ')
        atomic_write(manifest, ET.tostring(root, encoding='utf-8', xml_declaration=True))
        if args.dashboard:
            atomic_write(args.dashboard, html.encode('utf-8'))
        print(f'Reconciliation saved. {len(findings)} findings. Manifest {manifest}')
        return 0
    finally:
        lock.unlink()


if __name__ == '__main__':
    raise SystemExit(main())
