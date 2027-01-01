"""Update the public README and Windows guide together from the latest stable release."""
import argparse
import base64
import hashlib
import json
import re
import subprocess

REPO = 'coderjackzhangwg/MailClientManager-Downloads'
START = '<!-- latest-release:start -->'
END = '<!-- latest-release:end -->'
GUIDE = 'docs/USER_GUIDE.md'


def guide_steps(body):
    """Publish the short how-to, or the existing numbered upgrade instructions."""
    for heading in ('本版操作', 'Windows 覆盖升级'):
        section = re.search(rf'(?m)^## {heading}[ \t]*\n', body)
        if not section:
            continue
        steps = []
        for line in body[section.end():].strip().splitlines():
            step = re.fullmatch(r'\d+\.\s+(.{1,400})', line.strip())
            if not step:
                break
            # Preserve inline filenames and commands, but do not embed links or HTML.
            text = re.sub(r'([\[\]<>])', r'\\\1', step[1])
            steps.append(f'{len(steps) + 1}. {text}')
        if steps:
            return f'\n\n**{heading}**\n\n' + '\n'.join(steps)
    return ''


def release_block(release, *, guide=False):
    tag = release['tag_name']
    if release['draft'] or release['prerelease'] or not re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+', tag):
        raise ValueError('Expected a published stable release with a numeric version.')
    exe = f'MailClientManager-Setup-{tag[1:]}.exe'
    assets = {a['name']: a.get('digest') for a in release['assets'] if a['state'] == 'uploaded'}
    digest = assets.get(exe) or ''
    if not re.fullmatch('sha256:[0-9a-f]{64}', digest):
        raise ValueError(f'Missing complete installer or SHA-256 for {tag}.')
    # The publisher writes a single checksum line, with either Windows or Unix line endings.
    line = f'{digest[7:]}  {exe}'
    if assets.get('SHA256SUMS.txt') not in {
        'sha256:' + hashlib.sha256((line + eol).encode()).hexdigest() for eol in ('\n', '\r\n')
    }:
        raise ValueError(f'Missing or mismatched SHA256SUMS.txt for {tag}.')

    base = f'https://github.com/{REPO}/releases'
    download = f'{base}/download/{tag}'
    links = (f'**[下载 Windows 安装包 {tag}]({download}/{exe})** · '
             f'[{tag} 更新与升级说明]({base}/tag/{tag}) · '
             f'[SHA256SUMS.txt]({download}/SHA256SUMS.txt)')
    # Only the introductory paragraph belongs on the front page.
    body = (release.get('body') or '').replace('\r\n', '\n').strip()
    intro = re.sub(r'^# [^\n]*\n+', '', body).split('\n\n', 1)[0].strip()
    if intro and not intro.startswith(('#', '-', '`', '下载文件')) and len(intro) <= 240:
        intro = re.sub(r'([\\`*_\[\]<>!|~])', r'\\\1', ' '.join(intro.splitlines()))
        links += f'\n\n{intro}'
    return links + (guide_steps(body) if guide else '')


def render(readme, release, *, guide=False):
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(START) > readme.index(END):
        raise ValueError(f'Expected exactly one latest-release block in {GUIDE if guide else "README.md"}.')
    before, _, rest = readme.partition(START)
    after = rest.partition(END)[2]
    newline = '\r\n' if '\r\n' in readme else '\n'
    block = release_block(release, guide=guide).replace('\n', newline)
    return f'{before}{START}{newline * 2}{block}{newline * 2}{END}{after}'


def graphql(query, **variables):
    payload = json.dumps({'query': query, 'variables': variables}).encode()
    result = json.loads(subprocess.check_output(['gh', 'api', 'graphql', '--input', '-'], input=payload))
    if result.get('errors'):
        raise RuntimeError(result['errors'])
    return result['data']


def snapshot():
    # Both files must be from the same revision, even during a concurrent edit.
    owner, name = REPO.split('/')
    data = graphql("""
        query($owner: String!, $name: String!) {
          repository(owner: $owner, name: $name) {
            ref(qualifiedName: "refs/heads/main") {
              target { ... on Commit {
                oid
                readme: file(path: "README.md") { object { ... on Blob { text isTruncated } } }
                guide: file(path: "docs/USER_GUIDE.md") { object { ... on Blob { text isTruncated } } }
              } }
            }
          }
        }""", owner=owner, name=name)
    head = data['repository']['ref']['target']
    documents = {}
    for key, path in [('readme', 'README.md'), ('guide', GUIDE)]:
        blob = (head[key] or {}).get('object') or {}
        if not blob.get('text') or blob['isTruncated']:
            raise ValueError(f'Missing or incomplete {path}.')
        documents[path] = blob['text']
    return head['oid'], documents


def latest_release():
    return json.loads(subprocess.check_output(['gh', 'api', f'repos/{REPO}/releases/latest']))


def sync(check=False):
    head, current = snapshot()
    latest = latest_release()
    tag = latest['tag_name']
    updated = {path: render(text, latest, guide=path == GUIDE) for path, text in current.items()}
    if current == updated:
        print(f'README and Windows guide are current ({tag}).')
        return
    changes = [{'path': path, 'contents': base64.b64encode(text.encode()).decode('ascii')}
               for path, text in updated.items() if current[path] != text]
    if check:
        raise SystemExit(f'Out of date for {tag}: ' + ', '.join(c['path'] for c in changes))
    try:
        graphql("""
            mutation($input: CreateCommitOnBranchInput!) {
              createCommitOnBranch(input: $input) { commit { oid } }
            }""", input={
            'branch': {'repositoryNameWithOwner': REPO, 'branchName': 'main'},
            'expectedHeadOid': head,
            'message': {'headline': f'Docs: sync Windows download and user guide for {tag}'},
            'fileChanges': {'additions': changes},
        })
    except (subprocess.CalledProcessError, RuntimeError):
        # A local publisher and the release workflow can race. Never overwrite an unrelated edit.
        if snapshot()[1] != updated:
            raise
    print(f'Synced README and Windows guide for {tag}.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check without writing')
    sync(parser.parse_args().check)
