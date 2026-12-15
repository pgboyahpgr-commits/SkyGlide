"""Linux x64, Python 3.10+, JDK 17+ and npm. Build with a local, non-production signing key."""
import hashlib, os, pathlib, subprocess, tempfile, shutil, tarfile, zipfile, re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
src=root/'android'
out=root/'dist'
out.mkdir(exist_ok=True)
def run(*cmd):
 subprocess.run([str(x) for x in cmd],check=True)
def package(name,version,sha):
 f=Path(os.environ.get('NPM_CACHE_DIR','.')).resolve()/f'{name}-{version}.tgz'
 if not f.exists():
  run('npm','pack','--ignore-scripts',name+'@'+version)
  f=Path(f.name)
 if hashlib.sha256(f.read_bytes()).hexdigest()!=sha:raise RuntimeError('Build tool checksum mismatch')
 return tarfile.open(f)
def extract(t,member,dest):Path(dest).write_bytes(t.extractfile('package/'+member).read())
cache=os.environ.get('NPM_CACHE_DIR')
key=out/'development.jks'
if not key.exists():
 run('keytool','-genkeypair','-keystore',key,'-storepass','android','-keypass','android','-alias','androiddebugkey','-keyalg','RSA','-keysize','2048','-validity','3650','-dname','CN=GlideCue Development')
with tempfile.TemporaryDirectory() as work:
 os.chdir(work)
 with package('androidjs-builder','2.3.2','eefc3df781fb19627583b39c0c582be2e3b7b5f5a6bdf90ba51aa420d514e441') as t:
  extract(t,'build_tools/apktool.jar','apktool.jar')
  extract(t,'build_tools/uber-apk-signer.jar','sign.jar')
 with package('aaptjs3','2.0.2','26031bd1acb577edce91675ae92daf63cf85795d4e2399333edeb994dd9197e9') as t:
  extract(t,'bin/x64/linux/aapt2','aapt2')
 Path('aapt2').chmod(0o755)
 with zipfile.ZipFile('apktool.jar') as z:Path('framework.jar').write_bytes(z.read('brut/androlib/android-framework.jar'))
 run('./aapt2','compile','--dir',src/'res','-o','res.zip')
 run('./aapt2','link','-I','framework.jar','-o','GlideCue.apk','--manifest',src/'AndroidManifest.xml','--output-text-symbols','R.txt','res.zip')
 refs={'@'+kind+'/'+name:value for _,kind,name,value in (line.split() for line in Path('R.txt').read_text().splitlines())}
 shutil.copytree(src/'smali','smali')
 for p in Path('smali').rglob('*.smali'):
  p.write_text(re.sub(r'@\w+/\w+',lambda m:refs[m[0]],p.read_text()))
 run('java','-cp','apktool.jar',src/'Assemble.java','smali','classes.dex')
 with zipfile.ZipFile('GlideCue.apk','a') as z:z.write('classes.dex',compress_type=zipfile.ZIP_DEFLATED)
 run('java','-jar','sign.jar','-a','GlideCue.apk','--ksDebug',key,'--overwrite')
 run('./aapt2','dump','badging','GlideCue.apk')
 shutil.copyfile('GlideCue.apk',out/'GlideCue-Android.apk')
