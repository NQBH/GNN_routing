// One vehicle, integer directed durations, service-start windows, earliest return.
// An optional file specifies a hard candidate graph distinct from physical arcs.
#include "subset_layout.hpp"
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>
using Time = std::int64_t;
using routing::Mask;
using Layout = routing::SubsetLayout<16>;
static std::int64_t integer(std::istream& s, int lo, int hi) {
    std::string v;
    if (!(s >> v) || v.empty() || v.size()>12) throw std::runtime_error("missing or invalid integer");
    size_t i=(v[0]=='-' ? 1U : 0U);
    if (i==v.size() || v.find_first_not_of("0123456789",i)!=std::string::npos)
        throw std::runtime_error("invalid integer");
    auto x=std::stoll(v);
    if(x<lo || x>hi) throw std::runtime_error("integer outside format bounds");
    return x;
}
static void end(std::istream& s) {
    std::string extra; if(s>>extra) throw std::runtime_error("trailing input");
    if(s.bad()) throw std::runtime_error("input read error");
}
int main(int argc,char** argv) {
    try {
        if(argc!=2 && argc!=3) throw std::runtime_error("usage: earliest INSTANCE [SUPPORT]");
        std::ifstream input(argv[1]); if(!input) throw std::runtime_error("cannot open instance");
        int n=static_cast<int>(integer(input,1,Layout::limit)), m=n+1;
        std::vector<Time> open(m), close(m), service(m), duration(m*m);
        for(int j=0;j<m;++j) {
            open[j]=integer(input,0,1000000); close[j]=integer(input,0,1000000);
            service[j]=integer(input,0,1000000);
            if(open[j]>close[j] || (j==0 && (open[j]!=0 || service[j]!=0)))
                throw std::runtime_error("invalid window/depot");
        }
        for(int i=0;i<m;++i) for(int j=0;j<m;++j) {
            auto& d=duration[i*m+j]; d=integer(input,-1,1000000);
            if(i==j && d!=0) throw std::runtime_error("diagonal must be zero");
        }
        end(input);
        std::vector<int> keep(m*m,1);
        if(argc==3) {
            std::ifstream mask(argv[2]); if(!mask) throw std::runtime_error("cannot open support");
            for(int& k:keep) k=static_cast<int>(integer(mask,0,1));
            end(mask);
        }
        auto admissible=[&](int i,int j){return duration[i*m+j]>=0 && keep[i*m+j];};
        const Time inf=std::numeric_limits<Time>::max();
        const Mask count=Layout::count(n), full=count-1;
        const auto size=static_cast<std::size_t>(count)*m;
        const auto index=[m](Mask set, unsigned i){return Layout::index(set,i,m);};
        std::vector<Time> earliest(size,inf); // end of service, not arrival
        std::vector<int> parent(size,-1);
        earliest[0]=0;
        for(Mask set=0;set<count;++set) for(int i=0;i<m;++i) {
            auto ti=earliest[index(set,i)]; if(ti==inf) continue;
            for(int j=1;j<m;++j) {
                const Mask bit=Layout::bit(j);
                if((set&bit) || !admissible(i,j)) continue;
                Time start=std::max(open[j],ti+duration[i*m+j]);
                if(start>close[j]) continue;
                const auto cell=index(set|bit,j);
                if(start+service[j]<earliest[cell]) {
                    earliest[cell]=start+service[j]; parent[cell]=i;
                }
            }
        }
        Time best=inf;int last=-1;
        for(int j=1;j<m;++j) {
            Time t=earliest[index(full,j)];
            if(t==inf || !admissible(j,0)) continue; // including the closing edge
            t+=duration[j*m]; if(t<=close[0] && t<best) {best=t; last=j;}
        }
        if(last<0) {std::cout<<"NO_TOUR\n";return 0;}
        std::vector<int> reversed;
        for(Mask set=full;set!=0;) {
            reversed.push_back(last);int old=last;last=parent[index(set,old)];
            set^=Layout::bit(old);
        }
        std::reverse(reversed.begin(),reversed.end());std::cout<<"ROUTE "<<best<<" 0";
        for(int j:reversed) std::cout<<' '<<j;
        std::cout<<" 0\n"; return 0;
    } catch(const std::exception& e) {std::cerr<<"ERROR: "<<e.what()<<'\n';return 2;}
}
