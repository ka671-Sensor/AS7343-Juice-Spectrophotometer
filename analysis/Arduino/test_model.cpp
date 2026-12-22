#include "JuiceSpectrophotometer/JuicePrediction.h"
#include <iostream>
#include <iomanip>
int main(){int n;std::cin>>n;for(int k=0;k<n;k++){JuiceML::Accumulator a;for(int i=0;i<25;i++){float r[11],v[11];for(int j=0;j<11;j++){std::cin>>r[j];}for(int j=0;j<11;j++){std::string s;std::cin>>s;v[j]=std::stof(s);}a.add(r,v);}for(int mode=0;mode<2;mode++){auto v=a.finish(mode);std::cout<<v.status<<' '<<v.juice<<' '<<std::setprecision(8)<<v.concentration<<' ';}std::cout<<'\n';}}
