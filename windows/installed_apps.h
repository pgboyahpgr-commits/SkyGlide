// Resolve a display name against Windows' AppsFolder. Never pass speech to a
// shell, use it as an executable path, or forward arguments to an application.
// Shell items stay on the UI apartment. Refresh on a miss or after one
// minute, and re-read the resolved display name before invoking a cached item.
struct AppIndex {
 map<wstring,IShellItem*> entries;
 ULONGLONG expires=0;
 void clear(){
  for(auto &entry:entries)if(entry.second)entry.second->Release();
  entries.clear();expires=0;
 }
};
AppIndex appIndex;
bool installedApp(const string& name){
 if(name.empty()||name.size()>160||name.find_first_of("/\\:\"<>|\r\n")!=string::npos)return false;
 auto wanted=wide(name);CharLowerBuffW(wanted.data(),DWORD(wanted.size()));
 if(GetTickCount64()>=appIndex.expires||!appIndex.entries.count(wanted)){
 appIndex.clear();
 Com<IShellItem> folder;
 Com<IEnumShellItems> items;
 if(FAILED(SHGetKnownFolderItem(FOLDERID_AppsFolder,KF_FLAG_DEFAULT,nullptr,IID_IShellItem,(void**)&folder.p))||
    FAILED(folder->BindToHandler(nullptr,BHID_EnumItems,IID_IEnumShellItems,(void**)&items.p)))return false;
 for(;;){
  Com<IShellItem> item;
  auto hr=items->Next(1,&item.p,nullptr);
  if(hr==S_FALSE)break;
  if(hr!=S_OK||!item.p)return false;
  PWSTR title=nullptr;
  if(FAILED(item->GetDisplayName(SIGDN_NORMALDISPLAY,&title))||!title)continue;
  wstring key(title);CoTaskMemFree(title);
  CharLowerBuffW(key.data(),DWORD(key.size()));
  auto [it,added]=appIndex.entries.emplace(key,item.p);
  if(added)item.p=nullptr;
  else if(it->second){it->second->Release();it->second=nullptr;}
 }
 appIndex.expires=GetTickCount64()+60000;
 }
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
 info.fMask=SEE_MASK_IDLIST|SEE_MASK_FLAG_NO_UI;
 info.hwnd=bar;info.lpIDList=pidl;info.nShow=SW_SHOWNORMAL;
 bool launched=ShellExecuteExW(&info);
 CoTaskMemFree(pidl);
 return launched;
}
