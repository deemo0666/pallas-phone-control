#!/usr/bin/env python3
"""Fetch the developer image the runner needs (fork/ddi.rs mounts it), once, with pinned hashes.

The same snapshot of Apple's signed image Pallas's Mac installer uses; iOS verifies its
personalized ticket, and the hashes pin the copy. The plugin carries it (image/) and hands it over on
this device: many networks in mainland China cannot reach GitHub, which is only asked when that fails.
"""
import errno
import hashlib
import http.client
import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.request

BASE = ('https://raw.githubusercontent.com/doronz88/DeveloperDiskImage/e2aaeac89ca8fa56c2fa1f144d182994e07a525b/'
        'PersonalizedImages/Xcode_iOS_DDI_Personalized/')
FILES = {
    'Image.dmg': '05fd807da5e19f030fa4941f24800c965c6c77982ab572dd5d1ef778fb69f9ca',
    'Image.dmg.trustcache': '36af60889ff5a737874a26daeb8e1a0139ebfebec6ec2e4d8f6a3c1bf1dce35c',
    'BuildManifest.plist': '8edd4a2f4f4ef1fbd7bfe49785d8badc673d1395d1d94d85b132ca8ab5ecaf54',
}


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def fetch(url, part, want):
    with urllib.request.urlopen(url, timeout=120) as res, open(part, 'wb') as out:
        while chunk := res.read(1 << 20):
            out.write(chunk)
    return digest(part) == want


def from_plugin(name, part, want):
    """The plugin's own copy. Its server closes for a moment when Pallas was in the background."""
    try:
        port = json.loads(Path(os.environ['PALLASBOOT_CONFIG']).read_text())['port']
    except (KeyError, OSError, ValueError):
        return False
    for attempt in range(4):
        if attempt:
            time.sleep(2)
        try:
            return fetch(f'http://10.0.2.2:{port}/asset/{name}', part, want)
        except urllib.error.HTTPError:
            return False
        except (urllib.error.URLError, ConnectionError, TimeoutError, http.client.HTTPException):
            pass
    return False


def prepare():
    home = Path(os.environ.get('PALLAS_SIGN_HOME', '/root/.pallasboot')) / 'ddi'
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    for name, want in FILES.items():
        path = home / name
        if path.is_file() and digest(path) == want:
            continue
        part = path.with_suffix(path.suffix + '.part')
        try:
            if not from_plugin(name, part, want):
                print('正在下载开发者运行环境', name, flush=True)
                if not fetch(BASE + name, part, want):
                    raise SystemExit('Stopped: 开发者运行环境校验失败')
            os.replace(part, path)
        finally:
            part.unlink(missing_ok=True)


def main():
    # The plugin keeps only the Stopped: line. Don't forward arbitrary HTTP response data.
    try:
        prepare()
    except (OSError, http.client.HTTPException) as error:
        # HTTPError also has a filename (the requested URL), not a local file.
        if isinstance(error, OSError) and not isinstance(error, urllib.error.URLError):
            if error.errno in (errno.ENOSPC, errno.EDQUOT):
                raise SystemExit('Stopped: 设备存储空间不足')
            if error.filename or error.errno in (errno.EROFS, errno.EACCES, errno.EIO):
                raise SystemExit('Stopped: 本机签装目录不可写。')
        # URLError alone says nothing: its reason tells a reset from a timeout or a name that did not resolve.
        cause = error.reason if isinstance(getattr(error, 'reason', None), Exception) else error
        detail = 'HTTP ' + str(error.code) if isinstance(error, urllib.error.HTTPError) else type(cause).__name__
        raise SystemExit(f'Stopped: 开发者运行环境下载失败，连不上 raw.githubusercontent.com（{detail}）')


if __name__ == '__main__':
    main()
