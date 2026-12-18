// Compare explicitly labeled, current prices. Formatted amounts are compared
// as integer minor units, never floating point, currency conversions or prose.
#pragma once
#include <string>
#include <vector>
namespace Prices {
using std::wstring;
struct Amount { wstring currency,display; long long cents=0; };
enum class Kind {irrelevant,unclear,offer};
inline bool digit(wchar_t c){return c>=L'0'&&c<=L'9';}
inline wstring trim(wstring s){
 auto first=s.find_first_not_of(L" \t\r\n\u00a0");if(first==wstring::npos)return {};
 return s.substr(first,s.find_last_not_of(L" \t\r\n\u00a0")-first+1);
}
inline bool decimal(const wstring& token,bool indian,long long& minor){
 if(token.empty()||token.size()>20)return false;
 auto pos=token.find(L'.');auto major=token.substr(0,pos);
 auto fraction=pos==wstring::npos?wstring():token.substr(pos+1);
 if(major.empty()||(pos!=wstring::npos&&(fraction.size()!=2||!digit(fraction[0])||!digit(fraction[1]))))return false;
 std::vector<size_t> groups(1,0);long long n=0;size_t digits=0;
 for(wchar_t c:major){
  if(c==L','){groups.push_back(0);continue;}
  if(!digit(c)||++digits>10)return false;
  groups.back()++;n=n*10+c-L'0';
 }
 if(major[0]==L'0'&&major.size()>1)return false;
 if(groups.size()>1){
  bool western=groups.front()>0&&groups.front()<=3,local=indian&&groups.front()>0&&groups.front()<=2;
  if(groups.back()!=3)return false;
  for(size_t i=1;i+1<groups.size();++i){western=western&&groups[i]==3;local=local&&groups[i]==2;}
  if(!western&&!local)return false;
 }
 minor=n*100+(fraction.empty()?0:(fraction[0]-L'0')*10+fraction[1]-L'0');return true;
}
inline Kind parse(wstring label,Amount& out){
 label=trim(label);
 wstring low=label;for(auto& c:low)if(c>=L'A'&&c<=L'Z')c+=32;
 // Require the page to identify this as a price, in one static text node.
 // Never use an unrelated bare amount, shipping charge, discount or a quote.
 static const wstring prefixes[]={L"price:",L"current price:",L"sale price:",L"selling price:",L"item price:"};
 size_t start=0;
 for(auto& p:prefixes)if(low.rfind(p,0)==0){start=p.size();break;}
 if(!start)return Kind::irrelevant;
 auto raw=trim(label.substr(start));if(raw.empty()||raw.size()>45)return Kind::unclear;
 struct Currency{const wchar_t* prefix;const wchar_t* code;};
 for(auto [token,code]:{Currency{L"INR",L"INR"},{L"₹",L"INR"},{L"USD",L"USD"},{L"US$",L"USD"},
                        {L"GBP",L"GBP"},{L"£",L"GBP"},{L"EUR",L"EUR"},{L"€",L"EUR"}}){
  wstring prefix=token;if(raw.compare(0,prefix.size(),prefix))continue;
  const auto number=trim(raw.substr(prefix.size()));
  long long cents;if(!decimal(number,wstring(code)==L"INR",cents))return Kind::unclear;
  out={code,raw,cents};return Kind::offer;
 }
 return Kind::unclear; // bare dollar signs, unsupported currency or units
}
enum class Result{ok,insufficient,mixed,tie};
inline Result lowest(const std::vector<Amount>& prices,size_t& index){
 index=0;if(prices.size()<2)return Result::insufficient;
 bool tied=false;
 for(size_t i=1;i<prices.size();i++){
  if(prices[i].currency!=prices[0].currency)return Result::mixed;
  if(prices[i].cents<prices[index].cents){index=i;tied=false;}
  else if(prices[i].cents==prices[index].cents)tied=true;
 }
 return tied?Result::tie:Result::ok;
}
}
