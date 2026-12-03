from lib import *
import math
R={}
# ---------- A1
A=np.array([[10,2,-1],[1,8,3],[-2,-1,10.]]); b=np.array([7,-4,9.]); R['a1q1x']=np.linalg.solve(A,b)
xs=[np.zeros(3)]
for k in range(3): xs.append(sweep(A,b,xs[-1],gs=False))
R['a1q1j']=xs; R['a1q1jn']=iters(A,b,np.zeros(3),1e-3,gs=False)
xs=[np.zeros(3)]
for k in range(3): xs.append(sweep(A,b,xs[-1],gs=True))
R['a1q1g']=xs; R['a1q1gn']=iters(A,b,np.zeros(3),1e-3,gs=True); R['a1q1rho']=(rho(Tj(A)),rho(Tg(A)))
A=np.array([[2,-1,0],[-1,2,-1],[0,-1,2.]]); b=np.array([1,0,1.])
R['a1q2rho']=(rho(Tj(A)),rho(Tg(A))); w=2/(1+math.sqrt(1-rho(Tj(A))**2)); R['a1q2w']=w; R['a1q2rw']=rho(Tw(A,w))
xs=[np.zeros(3)]
for k in range(2): xs.append(sweep(A,b,xs[-1],w=w))
R['a1q2s']=xs; R['a1q2n']=(iters(A,b,np.zeros(3),1e-6)[0],iters(A,b,np.zeros(3),1e-6,w=w)[0],iters(A,b,np.zeros(3),1e-6,gs=False)[0])
A=np.array([[4,1,1],[1,4,1],[1,1,4.]]); q=2; al=-math.sqrt(2); r2=al*al-al*1; r=math.sqrt(r2/2); wv=np.array([0,(1-al)/(2*r),1/(2*r)]); P=np.eye(3)-2*np.outer(wv,wv)
R['a1q3']=dict(al=al,tr2=r2,r=r,w=wv,P=P,A2=P@A@P,eig=np.linalg.eigvalsh(A))
A=np.array([[2,1,0],[1,3,1],[0,1,4.]]); x=np.ones(3); p=0; pw=[]
for k in range(6): y=A@x; mu=y[p]; p=int(np.argmax(abs(y))); x=y/y[p]; pw.append((y.copy(),mu,x.copy()))
R['a1q4p']=pw; x=np.ones(3); p=0; ip=[]
for k in range(5): y=np.linalg.solve(A-np.eye(3),x); mu=y[p]; p=int(np.argmax(abs(y))); x=y/y[p]; ip.append((y.copy(),mu,1+1/mu,x.copy()))
R['a1q4i']=ip
n=20; A=2*np.eye(n)-np.eye(n,k=1)-np.eye(n,k=-1); b=A@np.ones(n); rj=math.cos(math.pi/(n+1)); wo=2/(1+math.sin(math.pi/(n+1)))
R['a1code']=dict(rj=rj,wo=wo,counts=[(w_,iters(A,b,np.zeros(n),1e-8,w=w_,maxit=100000)[0]) for w_ in (1.0,1.5,wo)],jac=iters(A,b,np.zeros(n),1e-8,gs=False,maxit=100000)[0])
# ---------- A2
G=lambda v: np.array([(v[1]**2+3)/5,(v[0]**2+2)/5]); g=[np.zeros(2)]
while True:
    g.append(G(g[-1]))
    if np.max(abs(g[-1]-g[-2]))<1e-5: break
R['a2q1']=g
Fn=lambda v: np.array([v.sum()-3, v@v-5, math.exp(v[0])+v[0]*v[1]-v[0]*v[2]-1]); J=lambda v: np.array([[1,1,1],[2*v[0],2*v[1],2*v[2]],[math.exp(v[0])+v[1]-v[2],v[0],-v[0]]])
o=newton(Fn,J,[0.1,1.2,1.7]); R['a2q2']=dict(F0=Fn(np.array([.1,1.2,1.7])),J0=J(np.array([.1,1.2,1.7])),it=o)
Fn=lambda v: np.array([v[0]**2-v[1]-1, v[0]-v[1]**2+1]); J=lambda v: np.array([[2*v[0],-1],[1,-2*v[1]]])
x=np.array([1.5,1.5]); Ai=np.linalg.inv(J(x)); Fx=Fn(x); s=-Ai@Fx; x=x+s; br=[dict(x=x.copy(),s=s.copy(),Ai=Ai.copy(),F=Fx.copy())]
for k in range(12):
    Fnw=Fn(x); yv=Fnw-Fx; Ay=Ai@yv; Ai=Ai+np.outer(s-Ay,s@Ai)/(s@Ay); Fx=Fnw; s=-Ai@Fx; x=x+s; br.append(dict(x=x.copy(),s=s.copy(),Ai=Ai.copy(),F=Fx.copy()))
    if np.max(abs(s))<1e-10: break
R['a2q3']=dict(br=br,newton=newton(Fn,J,[1.5,1.5],tol=1e-10),phi=(1+math.sqrt(5))/2)
# steepest descent one iteration for Q3 system from (1,1)
g_=lambda v: Fn(v)@Fn(v); x=np.array([1.0,1.0]); g1=g_(x); z=2*J(x).T@Fn(x); z0=np.linalg.norm(z); zz=z/z0; a3=1; g3=g_(x-a3*zz)
while g3>=g1: a3/=2; g3=g_(x-a3*zz)
a2=a3/2; g2=g_(x-a2*zz); h1=(g2-g1)/a2; h2=(g3-g2)/(a3-a2); h3=(h2-h1)/a3; a0=0.5*(a2-h1/h3); g0=g_(x-a0*zz)
al,gg=(a0,g0) if g0<g3 else (a3,g3)
R['a2q4']=dict(F=Fn(x),g1=g1,grad=z,z0=z0,z=zz,a3=a3,g3=g3,a2=a2,g2=g2,h1=h1,h2=h2,h3=h3,a0=a0,g0=g0,al=al,x1=x-al*zz,gx1=gg)
# ---------- A3
f=lambda t,y: -y+t+1; h=0.1; we=[1.0]; wt=[1.0]
for i in range(5):
    t=i*h; we.append(we[-1]+h*f(t,we[-1])); wt.append(wt[-1]+h*(f(t,wt[-1])+h/2*(wt[-1]-t)))
ex=[math.exp(-i*h)+i*h for i in range(6)]
R['a3q1']=dict(e=we,t=wt,ex=ex,bound=0.1*1/(2*1)*(math.exp(0.5)-1))
f=lambda t,y: y-t*t+1; out=rk4(f,0,[0.5],0.1,2); ks=[]
t=0; y=0.5
for i in range(2):
    k1=0.1*f(t,y);k2=0.1*f(t+.05,y+k1/2);k3=0.1*f(t+.05,y+k2/2);k4=0.1*f(t+.1,y+k3); ks.append((k1,k2,k3,k4)); y=y+(k1+2*k2+2*k3+k4)/6; t+=.1
R['a3q2']=dict(ks=ks,w=[o[1][0] for o in out],ex=[(tt+1)**2-0.5*math.exp(tt) for tt in (0,.1,.2)])
fs=lambda t,u: np.array([u[1],-2*u[1]-2*u[0]]); h=0.1; u=np.array([1.,0.])
k1=h*fs(0,u);k2=h*fs(.05,u+k1/2);k3=h*fs(.05,u+k2/2);k4=h*fs(.1,u+k3); u1=u+(k1+2*k2+2*k3+k4)/6
out=rk4(fs,0,[1,0],0.1,10); exu=lambda t: math.exp(-t)*(math.cos(t)+math.sin(t))
R['a3q3']=dict(k=(k1,k2,k3,k4),u1=u1,ex1=exu(.1),w10=out[-1][1][0],ex10=exu(1.0))
def err(method,h):
    f=lambda t,y: y-t*t+1; n=int(round(2/h)); t=0; y=0.5
    for i in range(n):
        if method=="Euler": y=y+h*f(t,y)
        elif method=="Heun": k1=f(t,y); y=y+h/2*(k1+f(t+h,y+h*k1))
        else: k1=h*f(t,y);k2=h*f(t+h/2,y+k1/2);k3=h*f(t+h/2,y+k2/2);k4=h*f(t+h,y+k3); y=y+(k1+2*k2+2*k3+k4)/6
        t+=h
    return abs(y-(9-0.5*math.exp(2)))
R['a3code']={m:[err(m,h) for h in (0.1,0.05,0.025)] for m in ("Euler","Heun","RK4")}
# ---------- A4
U=rk4(lambda x,u: np.array([u[1],u[0]]),0,[0,0],0.5,2); Vv=rk4(lambda x,u: np.array([u[1],u[0]]),0,[0,1],0.5,2)
c=(1-U[-1][1][0])/Vv[-1][1][0]; R['a4q1']=dict(v=[o[1] for o in Vv],c=c,w=[c*o[1][0] for o in Vv],ex=[math.sinh(x)/math.sinh(1) for x in (0,.5,1)])
h=0.25; xs=np.array([1.25,1.5,1.75]); p=-2/xs; qq=2/xs**2; rr=np.sin(np.log(xs))/xs**2
Am=np.diag(2+h*h*qq)+np.diag(-1+h/2*p[:-1],1)+np.diag(-1-h/2*p[1:],-1); bb=-h*h*rr; bb[0]+=(1+h/2*p[0])*1; bb[2]+=(1-h/2*p[2])*2
c2=(8-12*math.sin(math.log(2))-4*math.cos(math.log(2)))/70; c1=11/10-c2; ye=lambda x: c1*x+c2/x**2-0.3*np.sin(np.log(x))-0.1*np.cos(np.log(x))
R['a4q2']=dict(A=Am,b=bb,w=np.linalg.solve(Am,bb),ex=ye(xs))
h=0.5; xs=np.array([1.5,2,2.5]); w=17+(43/3-17)/2*(xs-1); hist=[]
for it in range(20):
    W=np.r_[17,w,43/3]; Fv=np.zeros(3); Jm=np.zeros((3,3))
    for i in range(1,4):
        t=(W[i+1]-W[i-1])/(2*h); y=W[i]; x=xs[i-1]; fv=(32+2*x**3-y*t)/8; fy=-t/8; fp=-y/8
        Fv[i-1]=-W[i-1]+2*W[i]-W[i+1]+h*h*fv; Jm[i-1,i-1]=2+h*h*fy
        if i>1: Jm[i-1,i-2]=-1-h/2*fp
        if i<3: Jm[i-1,i]=-1+h/2*fp
    v=np.linalg.solve(Jm,-Fv); hist.append(dict(w0=w.copy(),F=Fv,J=Jm,v=v)); w=w+v
    if np.max(abs(v))<1e-10: break
R['a4q3']=dict(h=hist,w=w,ex=xs**2+16/xs,n=len(hist))
h=0.25; Ar=(1/h)*(2*np.eye(3)-np.eye(3,k=1)-np.eye(3,k=-1)); br=2*h*np.ones(3); R['a4q4']=dict(c=np.linalg.solve(Ar,br))
def shoot_fd(N):
    h=1/N; x=np.linspace(0,1,N+1)
    A=np.diag([2+h*h]*(N-1))-np.eye(N-1,k=1)-np.eye(N-1,k=-1); b=np.zeros(N-1); b[-1]=1; w=np.linalg.solve(A,b)
    fd=np.max(abs(w-np.sinh(x[1:-1])/math.sinh(1)))
    U=rk4(lambda s,u: np.array([u[1],u[0]]),0,[0,1],h,N); ys=np.array([o[1][0] for o in U]); ys=ys/ys[-1]
    return fd,np.max(abs(ys-np.sinh(x)/math.sinh(1)))
R['a4code']=[(N,)+shoot_fd(N) for N in (4,8,16)]
# ---------- A5
R['a5q1']=dict(u=1/9)
# series exact for -lap u = 2 on unit square at (1/3,1/3): u = sum 32/(pi^4 m n (m^2+n^2)) sin.. for odd m,n
s=0
for m in range(1,400,2):
    for n_ in range(1,400,2): s+=32/(math.pi**4*m*n_*(m*m+n_*n_))*math.sin(m*math.pi/3)*math.sin(n_*math.pi/3)
R['a5q1']['ex']=s
x=np.array([0,.25,.5,.75,1]); w0=np.sin(math.pi*x)
w=w0.copy(); ex_=[w.copy()]
for j in range(2): wn=w.copy(); wn[1:-1]=0.5*(w[:-2]+w[2:]); w=wn; ex_.append(w.copy())
lam=1.0; Acn=np.diag([2+2*lam]*3)-lam*np.eye(3,k=1)-lam*np.eye(3,k=-1); rhs=(2-2*lam)*w0[1:4]+lam*(w0[:3]+w0[2:]); wcn=np.linalg.solve(Acn,rhs)
R['a5q2']=dict(expl=ex_,rhs=rhs,cn=wcn,exact=math.exp(-math.pi**2/16)*w0[1:4],xi=(1-2*lam*math.sin(math.pi/8)**2)/(1+2*lam*math.sin(math.pi/8)**2))
alpha=2; h=0.25; k=0.1; lm=alpha*k/h; x=np.linspace(0,1,5); f0=np.sin(math.pi*x); W=[f0.copy()]
w1=f0.copy(); w1[1:-1]=(1-lm**2)*f0[1:-1]+lm**2/2*(f0[2:]+f0[:-2]); W.append(w1)
for j in range(2):
    wn=W[-1].copy(); wn[1:-1]=2*(1-lm**2)*W[-1][1:-1]+lm**2*(W[-1][2:]+W[-1][:-2])-W[-2][1:-1]; W.append(wn)
R['a5q3']=dict(lam=lm,W=W,ex=[math.cos(2*math.pi*j*k)*np.sin(math.pi*x) for j in range(4)])
def heat(lam,steps):
    N=10; h=0.1; k=lam*h*h; x=np.linspace(0,1,N+1); w=np.sin(math.pi*x)
    for j in range(steps): wn=w.copy(); wn[1:-1]=w[1:-1]+lam*(w[2:]-2*w[1:-1]+w[:-2]); w=wn
    return np.max(abs(w-math.exp(-math.pi**2*k*steps)*np.sin(math.pi*x)))
R['a5code']=[(0.4,heat(0.4,250)),(0.5,heat(0.5,200)),(0.6,heat(0.6,167))]
import pickle; pickle.dump(R,open('R.pkl','wb'))
for k_,v in R.items():
    print(k_, v if not isinstance(v,dict) else {kk:(vv if not isinstance(vv,list) else '...') for kk,vv in v.items()})
