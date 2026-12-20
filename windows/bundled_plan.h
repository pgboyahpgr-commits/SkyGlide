// Isolated, installed CPU classifier. Only the limited navigation enum leaves
// the worker; the review pane rechecks every returned step against the request.
namespace BundledPlan {
constexpr ULONGLONG modelSize=491400032;
constexpr wchar_t modelFile[]=L"qwen2.5-0.5b-instruct-q4_k_m.gguf";
struct Handle {
 HANDLE h=nullptr;
 ~Handle(){reset();}
 void reset(){if(h&&h!=INVALID_HANDLE_VALUE)CloseHandle(h);h=nullptr;}
};
struct ChildAttributes {
 LPPROC_THREAD_ATTRIBUTE_LIST list=nullptr;
 vector<unsigned char> storage;
 ~ChildAttributes(){if(list)DeleteProcThreadAttributeList(list);}
 bool allow(HANDLE* handles,size_t bytes){
  SIZE_T size=0;
  InitializeProcThreadAttributeList(nullptr,1,0,&size);
  if(!size)return false;
  storage.resize(size);
  auto attr=reinterpret_cast<LPPROC_THREAD_ATTRIBUTE_LIST>(storage.data());
  if(!InitializeProcThreadAttributeList(attr,1,0,&size))return false;
  list=attr;
  return UpdateProcThreadAttribute(list,0,PROC_THREAD_ATTRIBUTE_HANDLE_LIST,handles,bytes,nullptr,nullptr);
 }
};
bool installed(){
 if(!IsProcessorFeaturePresent(PF_AVX2_INSTRUCTIONS_AVAILABLE))return false;
 WIN32_FILE_ATTRIBUTE_DATA a{},m{};
 return GetFileAttributesExW(LocalVoice::path(L"SkyPlan.exe").c_str(),GetFileExInfoStandard,&a)&&
   !(a.dwFileAttributes&FILE_ATTRIBUTE_DIRECTORY)&&
   GetFileAttributesExW(LocalVoice::path(modelFile).c_str(),GetFileExInfoStandard,&m)&&
   !(m.dwFileAttributes&FILE_ATTRIBUTE_DIRECTORY)&&!m.nFileSizeHigh&&m.nFileSizeLow==modelSize;
}
mutex flight;
// Run an installed helper in a kill-on-close job with only two inherited pipes.
string exchangeWithWorker(const wstring& exe,wstring args,const string& request,int gen,
                          size_t cap,ULONGLONG timeout){
 SECURITY_ATTRIBUTES security{sizeof(security),nullptr,TRUE};
 Handle childIn,parentIn,parentOut,childOut,job,process,primary;
 if(!CreatePipe(&childIn.h,&parentIn.h,&security,0)||
    !CreatePipe(&parentOut.h,&childOut.h,&security,0)||
    !SetHandleInformation(parentIn.h,HANDLE_FLAG_INHERIT,0)||
    !SetHandleInformation(parentOut.h,HANDLE_FLAG_INHERIT,0))return {};
 ChildAttributes attributes;
 HANDLE pass[]={childIn.h,childOut.h};
 if(!attributes.allow(pass,sizeof pass))return {};
 job.h=CreateJobObjectW(nullptr,nullptr);
 if(!job.h)return {};
 JOBOBJECT_EXTENDED_LIMIT_INFORMATION limits{};
 limits.BasicLimitInformation.LimitFlags=JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
 if(!SetInformationJobObject(job.h,JobObjectExtendedLimitInformation,&limits,sizeof limits))return {};
 STARTUPINFOEXW startup{};
 startup.StartupInfo.cb=sizeof(startup);
 startup.StartupInfo.dwFlags=STARTF_USESTDHANDLES;
 startup.StartupInfo.hStdInput=childIn.h;
 startup.StartupInfo.hStdOutput=startup.StartupInfo.hStdError=childOut.h;
 startup.lpAttributeList=attributes.list;
 PROCESS_INFORMATION child{};
 if(!CreateProcessW(exe.c_str(),args.data(),nullptr,nullptr,TRUE,
   CREATE_NO_WINDOW|CREATE_SUSPENDED|EXTENDED_STARTUPINFO_PRESENT,nullptr,nullptr,&startup.StartupInfo,&child))return {};
 process.h=child.hProcess;primary.h=child.hThread;
 if(!AssignProcessToJobObject(job.h,process.h)){
  TerminateProcess(process.h,1);return {};
 }
 if(ResumeThread(primary.h)==DWORD(-1))return {};
 childIn.reset();childOut.reset();
 DWORD count=0;
 auto line=request+"\n";
 if(!WriteFile(parentIn.h,line.data(),DWORD(line.size()),&count,nullptr)||count!=line.size())return {};
 parentIn.reset();
 string output;
 const auto until=GetTickCount64()+timeout;
 // Only fixed public maintenance requests outlive a command cancellation.
 while((gen==-1||gen==epoch)&&GetTickCount64()<until){
  DWORD available=0;
  if(PeekNamedPipe(parentOut.h,nullptr,0,nullptr,&available,nullptr)&&available){
   if(output.size()+available>cap)return {};
   char chunk[4096];
   if(!ReadFile(parentOut.h,chunk,min<DWORD>(available,4096),&count,nullptr))return {};
   output.append(chunk,count);
   continue;
  }
  const DWORD wait=WaitForSingleObject(process.h,25);
  if(wait==WAIT_OBJECT_0){
   // The child might have written between the peek and the exit.
   if(PeekNamedPipe(parentOut.h,nullptr,0,nullptr,&available,nullptr)&&available)continue;
   DWORD code=1;
   if((gen!=-1&&gen!=epoch)||!GetExitCodeProcess(process.h,&code)||code||output.empty()||
      output.front()!='{'||output.back()!='}')return {};
   return output;
  }
  if(wait!=WAIT_TIMEOUT)return {};
 }
 return {};
}
string classify(const string& request,int clauses,int gen){
 unique_lock<mutex> one(flight,try_to_lock);
 if(!one.owns_lock()||gen!=epoch||clauses<1||clauses>4||!LocalPlan::valid(request)||!installed())return {};
 auto exe=LocalVoice::path(L"SkyPlan.exe"),model=LocalVoice::path(modelFile);
 // Send the user's utterance through stdin, never as an argument or on disk.
 wstring args=L"\""+exe+L"\" \""+model+L"\" "+to_wstring(clauses);
 auto output=exchangeWithWorker(exe,args,request,gen,128,18000);
 if(output.empty())return {};
   return "{\"done\":true,\"message\":{\"content\":"+quote(output)+"}}";
}
mutex accountLock;
string account(const string& request,int gen){
 unique_lock<mutex> one(accountLock,try_to_lock);
 if(!one.owns_lock()||gen!=epoch||request.empty()||request.size()>32000)return {};
 auto exe=LocalVoice::path(L"SkyAccount.exe");
 return exchangeWithWorker(exe,L"\""+exe+L"\"",request,gen,524288,270000);
}
}
