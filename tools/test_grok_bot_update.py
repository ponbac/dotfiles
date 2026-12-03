"""Exercise the Grok updater in a temporary home; use real tar/asar readers, no network."""
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'private_dot_local/bin/executable_grok-bot-update'
PACKAGING = ROOT / 'private_dot_local/share/grok-bot-packaging'
API = 'https://api2.cursor.sh/updates/api/download/stable/linux-x64/sand'
VERSION = '1.4.0'
COMMIT = '0123456789abcdef0123456789abcdef01234567'
REAL_CHECK_OUTPUT = subprocess.check_output
MAIN = 'dist/electron-main/main.cjs'


def manifest(version=VERSION, commit=COMMIT):
    url = f'https://downloads.cursor.com/grokbot/stable/{commit}/linux/x64/grok-bot_{version}_amd64.deb'
    return {'version': version, 'commitSha': commit, 'debUrl': url}


def write_asar(archive, version, main=MAIN, include_main=True):
    # Encode the input independently of the rewriter under test.
    packed = {
        'package.json': json.dumps({'productName': 'Grok Bot', 'version': version, 'main': main}).encode(),
        'assets/unrelated.bin': b'\x00\xffuntouched\x00',
        'bin/helper': b'#!/bin/sh\nexit 0\n',
    }
    if include_main:
        packed[MAIN] = b'// original main process\n'
    header = {'files': {}}
    offset = 0
    for name, data in packed.items():
        node = header
        parts = name.split('/')
        for part in parts[:-1]:
            node = node['files'].setdefault(part, {'files': {}})
        node['files'][parts[-1]] = {'offset': str(offset), 'size': len(data)}
        if name == 'bin/helper':
            node['files'][parts[-1]]['executable'] = True
        offset += len(data)
    header['files']['native'] = {'files': {'addon.node': {'size': 6, 'unpacked': True}}}
    payload = json.dumps(header).encode()
    padding = b'\0' * (-len(payload) % 4)
    size = 8 + len(payload) + len(padding)
    archive.write_bytes(struct.pack('<IIII', 4, size, size - 4, len(payload)) +
                        payload + padding + b''.join(packed.values()))
    return packed


def read_asar(archive):
    blob = archive.read_bytes()
    _, header_size, _, json_size = struct.unpack_from('<IIII', blob)
    header = json.loads(blob[16:16 + json_size])
    packed, unpacked = {}, set()

    def walk(node, prefix=''):
        for name, child in node['files'].items():
            path = prefix + name
            if 'files' in child:
                walk(child, path + '/')
            elif child.get('unpacked'):
                unpacked.add(path)
            else:
                start = 8 + header_size + int(child['offset'])
                packed[path] = blob[start:start + child['size']]
    walk(header)
    return packed, unpacked, header


class UpdaterTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.root = self.home / '.local/share/grok-bot'
        self.current = self.root / 'current'
        shutil.copytree(PACKAGING, self.root.parent / PACKAGING.name)
        self.enterContext(patch.dict(os.environ, {'HOME': str(self.home)}))
        loader = importlib.machinery.SourceFileLoader('grok_bot_update', str(SCRIPT))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        self.updater = importlib.util.module_from_spec(spec)
        loader.exec_module(self.updater)
        self.enterContext(patch.object(self.updater.socket, 'gethostname', return_value='omarchy'))
        self.enterContext(patch.object(self.updater.platform, 'machine', return_value='x86_64'))
        self.enterContext(patch.object(self.updater.os, 'geteuid', return_value=1000))
        self.enterContext(patch.object(self.updater.subprocess, 'check_output', side_effect=self.external))
        self.release = manifest()
        self.calls = []
        self.deb = self.home / 'fixture.deb'

    def external(self, command, **kwargs):
        if command[0] != 'curl':
            return REAL_CHECK_OUTPUT(command, **kwargs)
        url = command[command.index('--url') + 1]
        self.calls.append(url)
        if '--output' not in command:
            self.assertEqual(API, url)
            return json.dumps(self.release).encode()
        self.assertEqual(self.release['debUrl'], url)
        shutil.copyfile(self.deb, command[command.index('--output') + 1])
        return b''

    def cli(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = self.updater.main(args)
        return code, output.getvalue()

    def build_deb(self, version):
        with tempfile.TemporaryDirectory(dir=self.home) as directory:
            tree = Path(directory)
            app = tree / 'opt/Grok Bot'
            resources = app / 'resources'
            native = resources / 'app.asar.unpacked/native/addon.node'
            native.parent.mkdir(parents=True)
            native.write_bytes(b'native')
            for name in ('grok-bot', 'chrome-sandbox'):
                executable = app / name
                executable.write_bytes(b'#!/bin/sh\nexit 0\n')
                executable.chmod(0o755)
            (resources / 'icon.png').write_bytes(b'icon')
            original = write_asar(resources / 'app.asar', version)
            payload = tree / 'data.tar.xz'
            with tarfile.open(payload, 'w:xz') as tar:
                tar.add(app, arcname='./opt/Grok Bot')
            self.deb.unlink(missing_ok=True)
            subprocess.run(['ar', 'r', self.deb, payload], check=True, capture_output=True)
            return original

    def test_check_status_and_untrusted_manifests_do_not_download_or_write(self):
        self.assertEqual(self.cli('--status'), (0, 'Selected Grok Bot: not staged\n'))
        self.assertEqual(self.calls, [])
        self.assertEqual(self.cli('--check'), (0, f'Grok Bot {VERSION} is available.\n'))
        url = manifest()['debUrl']
        for change in ({'debUrl': url.replace('downloads.cursor.com', 'other.invalid')},
                       {'debUrl': url.replace('/x64/', '/arm64/')}, {'debUrl': url + '?alt=1'},
                       {'version': '1.4.0-beta.1'}, {'version': '1.4.0\n'}, {'commitSha': 'deadbeef'}):
            with self.subTest(change=change):
                self.release = manifest() | change
                self.calls.clear()
                self.assertEqual(self.cli('--check')[0], 1)
                self.assertEqual(self.calls, [API])
                self.assertFalse(self.root.exists())

    def test_activation_preserves_payload_and_previous_versions_and_does_not_downgrade(self):
        original = self.build_deb(VERSION)
        status, message = self.cli()
        self.assertEqual(status, 0, message)
        old = self.current.resolve()
        self.assertEqual(self.cli('--status')[1], f'Selected Grok Bot: {VERSION}\n')
        packed, unpacked, header = read_asar(old / 'resources/app.asar')
        self.assertEqual(json.loads(packed.pop('package.json'))['main'], 'dist/electron-main/linux-tray.cjs')
        original.pop('package.json')
        self.assertEqual(packed.pop('dist/electron-main/linux-tray.cjs'), (PACKAGING / 'linux-tray.cjs').read_bytes())
        self.assertEqual(packed, original)
        self.assertEqual(unpacked, {'native/addon.node'})
        self.assertEqual((old / 'resources/app.asar.unpacked/native/addon.node').read_bytes(), b'native')
        self.assertTrue(header['files']['bin']['files']['helper']['executable'])
        for version in (VERSION, '1.3.9'):
            self.release = manifest(version)
            self.calls.clear()
            self.assertEqual(self.cli()[0], 0)
            self.assertEqual(self.calls, [API])
            self.assertEqual(self.current.resolve(), old)
        self.release = manifest('1.10.0')
        self.build_deb('1.10.0')
        status, message = self.cli()
        self.assertEqual(status, 0, message)
        self.assertEqual(self.cli('--status')[1], 'Selected Grok Bot: 1.10.0\n')
        self.assertTrue((old / 'grok-bot').is_file())

    def test_wrong_payload_identity_does_not_replace_selected_release(self):
        self.build_deb(VERSION)
        status, message = self.cli()
        self.assertEqual(status, 0, message)
        old = os.readlink(self.current)
        self.release = manifest('1.5.0')
        status, message = self.cli()  # Manifest has advanced; the payload still contains 1.4.0.
        self.assertEqual(status, 1, message)
        self.assertEqual(os.readlink(self.current), old)
        self.assertEqual(list((self.root / 'versions').iterdir()), [self.root / old])

    def test_changed_or_missing_entrypoint_leaves_archive_unchanged(self):
        for main, include_main, diagnostic in (
                ('dist/new-main.cjs', True, 'Upstream entrypoint changed'),
                (MAIN, False, 'Missing upstream main process')):
            with self.subTest(main=main, include_main=include_main):
                archive = self.home / 'app.asar'
                write_asar(archive, VERSION, main, include_main)
                before = archive.read_bytes()
                result = subprocess.run([sys.executable, PACKAGING / 'extract-asar.py', 'inject-tray',
                                         archive, self.home / 'app.asar.unpacked',
                                         PACKAGING / 'linux-tray.cjs', VERSION],
                                        capture_output=True, text=True, timeout=10)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(diagnostic, result.stderr)
                self.assertEqual(archive.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
