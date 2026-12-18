// Text-only localhost feature. The caller chooses a preset, never a URL, tag, key, tool
// schema, image, history, or executable command. No download API is called.
namespace LocalPlan {
bool valid(const string& s){
 return !s.empty()&&s.size()<=280&&all_of(s.begin(),s.end(),[](unsigned char c){
   return (c>='A'&&c<='Z')||(c>='a'&&c<='z')||c==' '||c==','||c=='.'||c=='\''||c=='?'||c=='!'||c=='-';});
}
const char* tag(const string& preset){
 if(preset=="compact")return "qwen2.5:1.5b";
 if(preset=="expanded")return "qwen3.5:4b-q4_K_M";
 return nullptr;
}
string body(const string& request,const string& preset){
 const char* model=tag(preset);
 if(!model||!valid(request))return {};
 static const string task="Classify each requested Windows navigation step, in order. Output one intent ID per requested clause. Supported IDs: notepad, calculator, pictures, downloads, documents, left, right, center, maximize, restore, scrollup, scrolldown, zoomin, zoomout, resetzoom. If any goal is unsupported or ambiguous return an empty steps array. Do not write commands or invent actions.";
 static const string options=R"JSON(,"format":{"type":"object","additionalProperties":false,"properties":{"steps":{"type":"array","maxItems":4,"items":{"type":"string","enum":["notepad","calculator","pictures","downloads","documents","left","right","center","maximize","restore","scrollup","scrolldown","zoomin","zoomout","resetzoom"]}}},"required":["steps"]},"options":{"temperature":0,"num_ctx":1024,"num_predict":72},"keep_alive":"2m"})JSON";
 const string thinking=preset=="expanded"?",\"think\":false":"";
 return "{\"model\":"+quote(model)+thinking+",\"stream\":false,\"messages\":[{\"role\":\"system\",\"content\":"+quote(task)+"},{\"role\":\"user\",\"content\":"+quote(request)+"}]"+options;
}
}
