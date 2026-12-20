// Resolve a display name against Windows' AppsFolder. Never pass speech to a
// shell, use it as an executable path, or forward arguments to an application.
bool installedApp(const string& name){
 if(name.empty()||name.size()>160||name.find_first_of("/\\:\"<>|\r\n")!=string::npos)return false;
 Com<IShellItem> folder,match;
 Com<IEnumShellItems> items;
 if(FAILED(SHGetKnownFolderItem(FOLDERID_AppsFolder,KF_FLAG_DEFAULT,nullptr,IID_IShellItem,(void**)&folder.p))||
    FAILED(folder->BindToHandler(nullptr,BHID_EnumItems,IID_IEnumShellItems,(void**)&items.p)))return false;
 auto wanted=wide(name);
 for(;;){
  Com<IShellItem> item;
  auto hr=items->Next(1,&item.p,nullptr);
  if(hr==S_FALSE)break;
  if(hr!=S_OK||!item.p)return false;
  PWSTR title=nullptr;
  if(FAILED(item->GetDisplayName(SIGDN_NORMALDISPLAY,&title))||!title)continue;
  bool same=CompareStringOrdinal(title,-1,wanted.c_str(),-1,TRUE)==CSTR_EQUAL;
  CoTaskMemFree(title);
  if(!same)continue;
  if(match.p)return false;
  match.p=item.p;item.p=nullptr;
 }
 PIDLIST_ABSOLUTE pidl=nullptr;
 if(!match.p||FAILED(SHGetIDListFromObject(match.p,&pidl))||!pidl)return false;
 SHELLEXECUTEINFOW info{sizeof info};
 info.fMask=SEE_MASK_IDLIST|SEE_MASK_FLAG_NO_UI;
 info.hwnd=bar;info.lpIDList=pidl;info.nShow=SW_SHOWNORMAL;
 bool launched=ShellExecuteExW(&info);
 CoTaskMemFree(pidl);
 return launched;
}
