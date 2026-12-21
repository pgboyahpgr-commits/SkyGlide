// Resolve a display name against Windows' AppsFolder. Never pass speech to a
// shell, use it as an executable path, or forward arguments to an application.
// Shell items stay on the UI apartment. Refresh on settings changes or after one
// minute, and re-read the resolved display name before invoking a cached item.
struct AppIndex {
 map<wstring,IShellItem*> entries;
 map<wstring,string> titles;
 ULONGLONG expires=0;
 void clear(){
  for(auto &entry:entries)if(entry.second)entry.second->Release();
  entries.clear();titles.clear();expires=0;
 }
};
AppIndex appIndex;
bool refreshApps(){
 if(GetTickCount64()<appIndex.expires)return true;
 appIndex.clear();
 // Build a complete snapshot. Never make a uniqueness decision from a
 // partially enumerated folder or a failed enumeration.
 struct Rollback{~Rollback(){if(!appIndex.expires)appIndex.clear();}} rollback;
 Com<IShellItem> folder;
 Com<IEnumShellItems> items;
 if(FAILED(SHGetKnownFolderItem(FOLDERID_AppsFolder,KF_FLAG_DEFAULT,nullptr,IID_IShellItem,(void**)&folder.p))||
    FAILED(folder->BindToHandler(nullptr,BHID_EnumItems,IID_IEnumShellItems,(void**)&items.p)))return false;
 for(;;){
  Com<IShellItem> item;
  ULONG fetched=0;auto hr=items->Next(1,&item.p,&fetched);
  if(hr==S_FALSE)break;
  if(hr!=S_OK||fetched!=1||!item.p)return false;
  PWSTR title=nullptr;
  if(FAILED(item->GetDisplayName(SIGDN_NORMALDISPLAY,&title))||!title)continue;
  wstring key(title);CoTaskMemFree(title);
  auto display=utf(key);
  CharLowerBuffW(key.data(),DWORD(key.size()));
  auto [it,added]=appIndex.entries.emplace(key,item.p);
  if(added){item.p=nullptr;appIndex.titles[key]=display;}
  else if(it->second){it->second->Release();it->second=nullptr;}
 }
 appIndex.expires=GetTickCount64()+60000;
 return true;
}
string appNames(){
 if(!refreshApps())return "null";
 string result="[";
 for(auto& entry:appIndex.entries){
  if(!entry.second)continue;
  auto& name=appIndex.titles[entry.first];
  if(name.empty()||name.size()>160)continue;
  if(result.size()>1)result+=",";
  result+=quote(name);
 }
 return result+"]";
}
struct LaunchIdentity {
 HANDLE process=nullptr;
 string name;
 void clear(){if(process)CloseHandle(process);process=nullptr;name.clear();}
 bool matches(HWND window,const string& label)const{
  if(!process||name!=label||WaitForSingleObject(process,0)!=WAIT_TIMEOUT)return false;
  DWORD pid=0;GetWindowThreadProcessId(window,&pid);
  return pid&&pid==GetProcessId(process);
 }
 ~LaunchIdentity(){clear();}
} installedLaunch;
bool installedApp(const string& name){
 installedLaunch.clear();
 if(name.empty()||name.size()>160||name.find_first_of("/\\:\"<>|\r\n")!=string::npos)return false;
 auto wanted=wide(name);CharLowerBuffW(wanted.data(),DWORD(wanted.size()));
 if(!refreshApps())return false;
 auto found=appIndex.entries.find(wanted);
 if(found==appIndex.entries.end()||!found->second)return false;
 auto match=found->second;
 PWSTR actual=nullptr;
 if(FAILED(match->GetDisplayName(SIGDN_NORMALDISPLAY,&actual))||!actual)return false;
 bool exact=CompareStringOrdinal(actual,-1,wanted.c_str(),-1,TRUE)==CSTR_EQUAL;
 CoTaskMemFree(actual);
 if(!exact){appIndex.clear();return false;}
 PIDLIST_ABSOLUTE pidl=nullptr;
 if(FAILED(SHGetIDListFromObject(match,&pidl))||!pidl)return false;
 SHELLEXECUTEINFOW info{sizeof info};
 info.fMask=SEE_MASK_IDLIST|SEE_MASK_FLAG_NO_UI|SEE_MASK_NOCLOSEPROCESS;
 info.hwnd=bar;info.lpIDList=pidl;info.nShow=SW_SHOWNORMAL;
 bool launched=ShellExecuteExW(&info);
 if(launched&&info.hProcess){installedLaunch.process=info.hProcess;installedLaunch.name=name;}
 CoTaskMemFree(pidl);
 return launched;
}
