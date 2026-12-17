"""Sign an Android release on a trusted build host. Never copy a private key into the project."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import secrets
import subprocess
import tempfile


def signer_digest(tool, apk):
    result = subprocess.run([tool, 'verify', '--print-certs', apk], check=True,
                            text=True, capture_output=True)
    signers = re.findall(r'^Signer #\d+ certificate SHA-256 digest: ([0-9a-fA-F]{64})\s*$',
                         result.stdout, re.MULTILINE)
    if len(signers) != 1:
        raise ValueError('Expected one verified signing certificate')
    return signers[0].lower()


def sign(tool, apk, output, store, alias, expected):
    if not re.fullmatch('[a-fA-F0-9]{64}', expected):
        raise ValueError('Supply the independent SHA-256 certificate digest without separators')
    if output.exists() or output.is_symlink():
        raise ValueError('Choose a new output path')
    if not os.getenv('SKY_STORE_PASS') or not os.getenv('SKY_KEY_PASS'):
        raise ValueError('Missing signing credentials')
    # Keep the temporary output on the same filesystem as the verified package.
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        staged = Path(tmp) / 'signed.apk'
        subprocess.run([tool, 'sign', '--ks', store, '--ks-key-alias', alias,
                        '--ks-pass', 'env:SKY_STORE_PASS', '--key-pass', 'env:SKY_KEY_PASS',
                        '--v4-signing-enabled', 'false', '--out', staged, apk], check=True)
        if signer_digest(tool, staged) != expected.lower():
            raise ValueError('Unexpected signer')
        digest = hashlib.sha256(staged.read_bytes()).hexdigest()
        staged.rename(output)
        print(f'{digest}  {output.name}')


def smoke_test(tool, apk):
    # A disposable identity is used only in this temporary directory.
    with tempfile.TemporaryDirectory() as tmp:
        store = Path(tmp) / 'ci.p12'
        output = Path(tmp) / 'check.apk'
        os.environ['SKY_STORE_PASS'] = os.environ['SKY_KEY_PASS'] = secrets.token_hex(24)
        subprocess.run(['keytool', '-genkeypair', '-keyalg', 'RSA', '-keysize', '2048',
                        '-validity', '2', '-dname', 'CN=Disposable CI check', '-alias', 'ci',
                        '-keystore', store, '-storepass:env', 'SKY_STORE_PASS'], check=True)
        cert = subprocess.check_output(['keytool', '-exportcert', '-alias', 'ci',
                                        '-keystore', store, '-storepass:env', 'SKY_STORE_PASS'])
        try:
            sign(tool, apk, output, store, 'ci', '0' * 64)
        except ValueError as exc:
            if str(exc) != 'Unexpected signer' or output.exists():
                raise
        else:
            raise RuntimeError('Accepted the wrong signer')
        sign(tool, apk, output, store, 'ci', hashlib.sha256(cert).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('apk', type=Path)
    parser.add_argument('--tool', default='apksigner')
    parser.add_argument('--smoke-test', action='store_true')
    parser.add_argument('--store', type=Path)
    parser.add_argument('--alias')
    parser.add_argument('--fingerprint')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    if args.smoke_test:
        smoke_test(args.tool, args.apk)
    elif args.store and args.alias and args.fingerprint and args.out:
        sign(args.tool, args.apk, args.out, args.store, args.alias, args.fingerprint)
    else:
        parser.error('Supply --store, --alias, --fingerprint and --out')
