"""Exercise the real SAPI worker with a fake COM backend and no audio or devices.

A fake driver can revoke the old microphone generation at precise call
boundaries, so tests do not depend on scheduler delays or physical hardware.
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

FAKE_SAPI = r'''
#include <atomic>
#include <cstdlib>
#include <iostream>
#include <string>
using std::string;
using std::to_string;
using ULONG = unsigned long;
using LPWSTR = wchar_t*;
constexpr int COINIT_MULTITHREADED=0,CLSCTX_INPROC_SERVER=1,CLSCTX_ALL=2,FALSE=0,TRUE=1,
 CLSID_SpInprocRecognizer=1,CLSID_SpObjectTokenCategory=2,CLSID_SpObjectToken=3,
 IID_ISpRecognizer=4,IID_ISpObjectTokenCategory=5,IID_ISpObjectToken=6,SPCAT_AUDIOIN=7,
 SPLO_STATIC=8,SPRS_ACTIVE=9,SPRST_ACTIVE_ALWAYS=10,SPRST_INACTIVE_WITH_PURGE=11,
 SP_GETWHOLEPHRASE=12,S_OK=0,S_FALSE=1,SPEI_FALSE_RECOGNITION=1,SPEI_RECOGNITION=2,
 SPEI_HYPOTHESIS=3,SPEI_SOUND_START=4,SPEI_SOUND_END=5,SPEI_SR_AUDIO_LEVEL=6;
#define SUCCEEDED(value) ((value)>=0)
#define SPFEI(kind) (1 << kind)
struct SPEVENT { int eEventId=0; int wParam=0; size_t lParam=0; };
struct SPPHRASE { struct { int Confidence=0; } Rule; };
int resultReads=0,resultReleases=0;
struct ISpRecoResult {
 int GetText(int,int,int,LPWSTR*,void*) { ++resultReads; return -1; }
 int GetPhrase(SPPHRASE**) { return -1; }
 void Release() { ++resultReleases; }
};
std::atomic<int> micEpoch{41};
enum class Fault { beforeThread, beforeBind, inBind, beforeActivate, inActivate, startFails, revokedStartFailure, beforeDrain, inRead, inDrain, diagnostic };
Fault fault;
struct Record { int init=0, bind=0, activate=0, purged=0, reads=0, ready=0, timeout=0, released=0, level=0, error=0; } record;
void revoke() { ++micEpoch; }
void CoInitializeEx(void*,int) { ++record.init; }
void CoUninitialize() {}
void CoTaskMemFree(void*) {}
void post(string name,string,int) {
 if(name=="micReady") ++record.ready;
 if(name=="timeout") ++record.timeout;
 if(name=="micError") ++record.error;
 if(name=="level"){ ++record.level; if(fault==Fault::inDrain) revoke(); }
}
string utf(LPWSTR) { return ""; }
unsigned long long ticks=0;
unsigned long long GetTickCount64() { ticks+=31000; return ticks; }
template<class T> struct Com { T* p=nullptr; T* operator->(){return p;} ~Com(){if(p)p->Release();} };
struct ISpObjectTokenCategory {
 int SetId(int,int) { return S_OK; }
 int GetDefaultTokenId(LPWSTR* ptr) { static wchar_t fakeId[]=L"synthetic"; *ptr=fakeId; return S_OK; }
 void Release() {}
};
struct ISpObjectToken {
 int SetId(void*,LPWSTR,int) { if(fault==Fault::beforeBind) revoke(); return S_OK; }
 void Release() {}
};
struct ISpRecoGrammar {
 int LoadDictation(void*,int) { return S_OK; }
 int SetDictationState(int) { if(fault==Fault::beforeActivate) revoke(); return S_OK; }
 void Release() {}
};
struct ISpRecoContext {
 int SetNotifyWin32Event() { return S_OK; }
 int SetInterest(int,int) { return S_OK; }
 int CreateGrammar(int,ISpRecoGrammar** ptr) { static ISpRecoGrammar grammar; *ptr=&grammar; return S_OK; }
 int WaitForNotifyEvent(int) { if(fault==Fault::beforeDrain) revoke(); return S_OK; }
 int GetEvents(int,SPEVENT* e,ULONG* count) {
  if(++record.reads>2) { *count=0; revoke(); return S_FALSE; }
  *count=1; e->eEventId=SPEI_SR_AUDIO_LEVEL; e->wParam=5;
  if(fault==Fault::inRead) {
   static ISpRecoResult stale;
   e->eEventId=SPEI_RECOGNITION;
   e->lParam=reinterpret_cast<size_t>(&stale);
   revoke();
  }
  return S_OK;
 }
 void Release() {}
};
struct ISpRecognizer {
 int SetInput(ISpObjectToken*,int) { ++record.bind; if(fault==Fault::inBind) revoke(); return S_OK; }
 int CreateRecoContext(ISpRecoContext** ptr) { static ISpRecoContext ctx; *ptr=&ctx; return S_OK; }
 int SetRecoState(int value) {
  if(value==SPRST_ACTIVE_ALWAYS) {
   ++record.activate;
   if(fault==Fault::inActivate||fault==Fault::revokedStartFailure) revoke();
   if(fault==Fault::startFails||fault==Fault::revokedStartFailure) return -1;
  }
  if(value==SPRST_INACTIVE_WITH_PURGE) ++record.purged;
  return S_OK;
 }
 void SetPropertyNum(const wchar_t*,int) {}
 void Release() { ++record.released; }
};
int CoCreateInstance(int kind,int,int,int,void** out) {
 static ISpRecognizer rec; static ISpObjectTokenCategory cat; static ISpObjectToken input;
 if(kind==CLSID_SpInprocRecognizer) *out=&rec;
 if(kind==CLSID_SpObjectTokenCategory) *out=&cat;
 if(kind==CLSID_SpObjectToken) *out=&input;
 return S_OK;
}
void commandGrammar(ISpRecoContext*,Com<ISpRecoGrammar>&) {}
'''

DRIVER = r'''
bool check(const char* name,Fault scenario,bool diagnostic,int bind,int activation,int purged,int reads,int ready,int timeout,int errors=0) {
 fault=scenario;micEpoch=41;record={};ticks=0;resultReads=resultReleases=0;
 if(scenario==Fault::beforeThread) revoke();
 mic(41,diagnostic);
 const int released=scenario==Fault::beforeThread?0:1;
 const int levels=scenario==Fault::inDrain?1:0;
 const int epochExpected=scenario==Fault::startFails||scenario==Fault::diagnostic?41:42;
 if(record.bind!=bind||record.activate!=activation||record.purged!=purged||record.reads!=reads||
    record.ready!=ready||record.timeout!=timeout||record.released!=released||record.level!=levels||resultReads!=0||
    resultReleases!=(scenario==Fault::inRead?1:0)||record.error!=errors||micEpoch!=epochExpected||
    (scenario==Fault::beforeThread&&record.init!=0)){
  std::cerr<<name<<": observed bind="<<record.bind<<", activation="<<record.activate
   <<", purge="<<record.purged<<", events="<<record.reads<<", ready="<<record.ready
   <<", timeout="<<record.timeout<<", release="<<record.released<<", init="<<record.init<<", levels="<<record.level<<", resultRead="<<resultReads<<", resultRelease="<<resultReleases<<", error="<<record.error<<", epoch="<<micEpoch<<"\n";
  return false;
 }
 std::cout<<"PASS: "<<name<<"\n";return true;
}
int main(){
 bool ok=true;
 ok &= check("revoked before worker starts",Fault::beforeThread,false,0,0,0,0,0,0);
 ok &= check("revoked just before binding the input",Fault::beforeBind,false,0,0,0,0,0,0);
 ok &= check("revoked during input binding",Fault::inBind,false,1,0,1,0,0,0);
 ok &= check("revoked during recognizer configuration",Fault::beforeActivate,false,1,0,1,0,0,0);
 ok &= check("activation already in flight is purged on return",Fault::inActivate,false,1,1,1,0,0,0);
 ok &= check("current activation failure reports one error",Fault::startFails,false,1,1,1,0,0,0,1);
 ok &= check("revoked activation failure keeps the new generation untouched",Fault::revokedStartFailure,false,1,1,1,0,0,0,0);
 ok &= check("revoked while waiting skips pending events",Fault::beforeDrain,false,1,1,1,0,1,0);
 ok &= check("an event returned after revocation is not published",Fault::inRead,false,1,1,1,1,1,0);
 ok &= check("revoked during delivery stops the event backlog",Fault::inDrain,false,1,1,1,1,1,0);
 ok &= check("ordinary diagnostic still reaches ready and timeout",Fault::diagnostic,true,1,1,1,0,1,1);
 return ok?0:1;
}
'''


class SapiRevocationTest(unittest.TestCase):
    def test_actual_worker_rejects_revoked_microphone_sessions(self):
        compiler = shutil.which(os.environ.get("CXX", "c++"))
        if not compiler:
            self.skipTest("C++ compiler required for the fake SAPI backend")
        source = (ROOT / "windows" / "host.cpp").read_text(encoding="utf-8")
        begin = source.index("void mic(int id,bool diagnostic){")
        end = source.index("\nstring b64(", begin)
        with tempfile.TemporaryDirectory(prefix="fake-sapi-") as directory:
            cpp = Path(directory) / "worker.cpp"
            binary = Path(directory) / "worker"
            cpp.write_text(FAKE_SAPI + source[begin:end] + DRIVER, encoding="utf-8")
            subprocess.run([compiler, "-std=c++17", str(cpp), "-o", str(binary)], timeout=60, check=True)
            result = subprocess.run([str(binary)], capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(result.stdout.count("PASS:"), 11, result.stdout)


if __name__ == "__main__":
    unittest.main()
