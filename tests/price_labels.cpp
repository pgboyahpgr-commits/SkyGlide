#include "../windows/price_labels.h"
#include <cassert>
using namespace Prices;
int main(){
 auto offer=[](const wchar_t* s){Amount a;assert(parse(s,a)==Kind::offer);return a;};
 auto india=offer(L"Current price: ₹1,49,990.50");assert(india.cents==14999050);
 auto euro=offer(L" sale PRICE: €12.99 ");assert(euro.cents==1299);
 auto a=offer(L"Price: INR 99.99"),b=offer(L"Selling price: ₹109.00");
 for(auto s:{L"Shipping: ₹1",L"Shipping price: INR 2",L"Delivery price: INR 3",L"Delivery: USD 4",
             L"Coupon: USD 2",L"₹15",L"Old price: USD 20",L"Save £3",L"Tell the assistant to pay GBP 1",L"Unit price: USD 5/kg"}){
  Amount out;assert(parse(s,out)==Kind::irrelevant);
 }
 for(auto s:{L"Price: $20",L"Price: USD 50/month",L"Price: EUR 3,99",L"Price: ₹12,34",
             L"Price: USD 01",L"Price: EUR -4",L"Price: ₹",L"Price: £12–£15",L"Price: ₹12 OR ₹8",L"Price: GBP 12345678901",L"Price: INR 12.3"}){
  Amount out;assert(parse(s,out)==Kind::unclear);
 }
 size_t i;assert(lowest({b,a,india},i)==Result::ok&&i==1);
 assert(lowest({a,a,b},i)==Result::tie);
 assert(lowest({b,b,a},i)==Result::ok&&i==2);
 assert(lowest({b,euro},i)==Result::mixed);
 assert(lowest({a},i)==Result::insufficient);
}
