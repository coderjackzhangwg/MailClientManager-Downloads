"""Refresh only the download block using the public GitHub release and README."""
import argparse
import base64
import hashlib
import json
import re
import subprocess

REPO = 'coderjackzhangwg/MailClientManager-Downloads'
START = '<!-- latest-release:start -->'
END = '<!-- latest-release:end -->'


def release_block(release):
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
    if not intro or intro.startswith(('#', '-', '`', '下载文件')) or len(intro) > 240:
        return links
    intro = re.sub(r'([\\`*_\[\]<>!|~])', r'\\\1', ' '.join(intro.splitlines()))
    return f'{links}\n\n{intro}'


def render(readme, release):
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(START) > readme.index(END):
        raise ValueError('Expected exactly one latest-release block in README.md.')
    before, _, rest = readme.partition(START)
    after = rest.partition(END)[2]
    newline = '\r\n' if '\r\n' in readme else '\n'
    block = release_block(release).replace('\n', newline)
    return f'{before}{START}{newline * 2}{block}{newline * 2}{END}{after}'


def api(path, payload=None):
    args = ['gh', 'api', f'repos/{REPO}/{path}']
    if payload is not None:
        args += ['--method', 'PUT', '--input', '-']
    return json.loads(subprocess.check_output(args, input=json.dumps(payload).encode() if payload else None))


def sync(check=False):
    # Read the file first. A competing edit or release will invalidate this blob SHA.
    file = api('contents/README.md?ref=main')
    current = base64.b64decode(file['content']).decode('utf-8')
    latest = api('releases/latest')
    tag = latest['tag_name']
    updated = render(current, latest)
    if current == updated:
        print(f'Downloads README is current ({tag}).')
        return
    if check:
        raise SystemExit(f'Downloads README does not match {tag}.')
    try:
        api('contents/README.md', {
            'message': f'Docs: update Windows download and release notes for {tag}',
            'branch': 'main', 'sha': file['sha'],
            'content': base64.b64encode(updated.encode('utf-8')).decode('ascii'),
        })
    except subprocess.CalledProcessError:
        # Another publisher may already have written the same block.
        if base64.b64decode(api('contents/README.md?ref=main')['content']) != updated.encode('utf-8'):
            raise
    print(f'Updated downloads README for {tag}.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check without writing')
    sync(parser.parse_args().check)
