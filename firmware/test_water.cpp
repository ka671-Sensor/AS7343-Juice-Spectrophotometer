#include <cstdio>
#include "JuiceSpectrophotometer/JuicePrediction.h"
int main(){for(int k=0;k<3;k++){JuiceML::Accumulator a;for(int r=0;r<25;r++){float i[11],v[11];for(int j=0;j<11;j++)if(scanf("%f",&i[j])!=1)return 1;for(int j=0;j<11;j++)if(scanf("%f",&v[j])!=1)return 1;a.add(i,v);}auto p=a.finish();printf("%d\n",p.status);if(p.status!=JuiceML::LOW_SIGNAL)return 2;}return 0;}
