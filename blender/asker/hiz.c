#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
// gcc -O3 -march=native -fopenmp -shared -fPIC
void raster(const float*uv,int n,int R,int32_t*idx,float*bc,float pad){
 for(int i=0;i<n;i++){const float*q=uv+i*6;float ax=q[0]*R,ay=q[1]*R,bx=q[2]*R,by=q[3]*R,cx=q[4]*R,cy=q[5]*R;
  float D=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);if(fabsf(D)<1e-9f)continue;
  int x0=floorf(fminf(ax,fminf(bx,cx))-pad),x1=ceilf(fmaxf(ax,fmaxf(bx,cx))+pad),y0=floorf(fminf(ay,fminf(by,cy))-pad),y1=ceilf(fmaxf(ay,fmaxf(by,cy))+pad);
  if(x0<0)x0=0;if(y0<0)y0=0;if(x1>R)x1=R;if(y1>R)y1=R;
  float e=0;for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){float px=x+.5f,py=y+.5f,u=((by-cy)*(px-cx)+(cx-bx)*(py-cy))/D,v=((cy-ay)*(px-cx)+(ax-cx)*(py-cy))/D,w=1-u-v;
   if(u<-1e-4f||v<-1e-4f||w<-1e-4f)continue;long k=(long)y*R+x;idx[k]=i;bc[k*3]=u;bc[k*3+1]=v;bc[k*3+2]=w;}}
}
// boş pikselleri en yakın dolu piksele bağla (atlama taşması)
void yayil(int32_t*src,int R){int32_t*t=malloc(4L*R*R);for(int s=R/2;s>=1;s>>=1){memcpy(t,src,4L*R*R);
 #pragma omp parallel for
 for(int y=0;y<R;y++)for(int x=0;x<R;x++){long k=(long)y*R+x;float best=1e18;int32_t b=-1;for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){int X=x+dx*s,Y=y+dy*s;if(X<0||Y<0||X>=R||Y>=R)continue;int32_t q=t[(long)Y*R+X];if(q<0)continue;float ex=q%R-x,ey=q/R-y,d=ex*ex+ey*ey;if(d<best){best=d;b=q;}}src[k]=b;}}
 free(t);}
static inline uint32_t h3(int x,int y,int z,uint32_t s){uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u+(uint32_t)z*2147483647u+s*1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2246822519u;return h^(h>>13);}
static inline float vn(float x,float y,float z,uint32_t s){int i=floorf(x),j=floorf(y),k=floorf(z);float a=x-i,b=y-j,c=z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);float r=0;
 for(int q=0;q<8;q++){float w=(q&1?a:1-a)*(q&2?b:1-b)*(q&4?c:1-c);r+=w*(h3(i+(q&1),j+(q>>1&1),k+(q>>2&1),s)>>8)*(1.f/16777216.f);}return r;}
void noise(const float*P,long n,float f,uint32_t seed,int oct,float ax,float ay,float az,float*out){
 #pragma omp parallel for
 for(long i=0;i<n;i++){float s=0,a=1,t=0,g=f;for(int o=0;o<oct;o++){s+=a*vn(P[i*3]*ax*g+o*17.3f,P[i*3+1]*ay*g+o*5.1f,P[i*3+2]*az*g+o*9.7f,seed+o);t+=a;a*=.5f;g*=2;}out[i]=s/t;}}
// hücresel (voronoi) uzaklık: F1,F2
void hucre(const float*P,long n,float f,uint32_t seed,float*out){
 #pragma omp parallel for
 for(long q=0;q<n;q++){float x=P[q*3]*f,y=P[q*3+1]*f,z=P[q*3+2]*f;int i=floorf(x),j=floorf(y),k=floorf(z);float a=9,b=9;for(int d=0;d<27;d++){int X=i+d%3-1,Y=j+d/3%3-1,Z=k+d/9-1;float ex=X+(h3(X,Y,Z,seed)>>8)/16777216.f-x,ey=Y+(h3(X,Y,Z,seed+7)>>8)/16777216.f-y,ez=Z+(h3(X,Y,Z,seed+13)>>8)/16777216.f-z,r=ex*ex+ey*ey+ez*ez;if(r<a){b=a;a=r;}else if(r<b)b=r;}out[q*2]=sqrtf(a);out[q*2+1]=sqrtf(b);}}
// doku örnekle (float HxWxC), uv 0..1 tekrar eder, satır 0 = v 0
void ornek(const float*T,int H,int W,int C,const float*uv,long n,float*out){
 #pragma omp parallel for
 for(long i=0;i<n;i++){float x=(uv[i*2]-floorf(uv[i*2]))*W-.5f,y=(uv[i*2+1]-floorf(uv[i*2+1]))*H-.5f;int a=floorf(x),b=floorf(y);float s=x-a,t=y-b;for(int c=0;c<C;c++){float r=0;for(int q=0;q<4;q++){int X=(a+(q&1)+W)%W,Y=(b+(q>>1)+H)%H;r+=T[((long)Y*W+X)*C+c]*((q&1)?s:1-s)*((q>>1)?t:1-t);}out[i*C+c]=r;}}}
