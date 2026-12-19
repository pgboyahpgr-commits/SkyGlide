#include "../windows/live_contract.h"
#include <iostream>
#include <iterator>
int main(int argc,char** argv){
 if(argc!=3)return 2;
 std::string s((std::istreambuf_iterator<char>(std::cin)),{});bool share=std::string(argv[2])=="window";
 auto v=std::string(argv[1])=="offer"?LiveContract::request(s,share):LiveContract::answer(s,share);
 if(v.empty())return 1;std::cout<<v;
}
