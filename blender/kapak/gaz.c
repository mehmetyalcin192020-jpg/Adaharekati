#include <math.h>
#include <string.h>
#define I(x,y,z) (((long)(z)*ny+(y))*nx+(x))
static inline float sam(const float*f,int nx,int ny,int nz,float x,float y,float z){if(x<0)x=0;if(y<0)y=0;if(z<0)z=0;if(x>nx-1.001f)x=nx-1.001f;if(y>ny-1.001f)y=ny-1.001f;if(z>nz-1.001f)z=nz-1.001f;int i=x,j=y,k=z;float a=x-i,b=y-j,c=z-k;const float*p=f+I(i,j,k);long X=nx,XY=(long)nx*ny;
 return (1-c)*((1-b)*((1-a)*p[0]+a*p[1])+b*((1-a)*p[X]+a*p[X+1]))+c*((1-b)*((1-a)*p[XY]+a*p[XY+1])+b*((1-a)*p[XY+X]+a*p[XY+X+1]));}
void tasi(const float*f,float*o,const float*u,const float*v,const float*w,int nx,int ny,int nz,float dt){
#pragma omp parallel for schedule(static)
 for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){long q=I(i,j,k);float x=i-.5f*dt*u[q],y=j-.5f*dt*v[q],z=k-.5f*dt*w[q];float a=sam(u,nx,ny,nz,x,y,z),b=sam(v,nx,ny,nz,x,y,z),c=sam(w,nx,ny,nz,x,y,z);o[q]=sam(f,nx,ny,nz,i-dt*a,j-dt*b,k-dt*c);}}
/* MacCormack düzeltmesi, komşu sınırına kırpılmış */
void duzelt(const float*f,const float*f1,const float*f0,float*o,const float*u,const float*v,const float*w,int nx,int ny,int nz,float dt){
#pragma omp parallel for schedule(static)
 for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){long q=I(i,j,k);float r=f1[q]+.5f*(f[q]-f0[q]);float x=i-dt*u[q],y=j-dt*v[q],z=k-dt*w[q];int a=x,b=y,c=z;if(a<0)a=0;if(b<0)b=0;if(c<0)c=0;if(a>nx-2)a=nx-2;if(b>ny-2)b=ny-2;if(c>nz-2)c=nz-2;float mn=1e9,mx=-1e9;for(int d=0;d<8;d++){float t=f[I(a+(d&1),b+((d>>1)&1),c+(d>>2))];if(t<mn)mn=t;if(t>mx)mx=t;}o[q]=r<mn||r>mx?f1[q]:r;}}
