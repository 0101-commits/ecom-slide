# 입체 모형 만들기 : sculta(모델) → clay.mjs(그림, 배경 없음) → library/models/<이름>.webp 와 표시점(pts)
# 실행 : PLAYWRIGHT_FROM=file:///<playwright 가 깔린 폴더>/package.json python -X utf8 tools/model3d/models.py <이름 ...>
# 색은 COL 의 ECOM 색만. 견주는 모형은 az=-90(정면), 같은 바닥. 새 모형은 함수 하나를 더하고 F 에 넣음
import hashlib,json,math,shutil,subprocess,sys,tempfile,threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
COL=dict(main=(0,.17,.08),dark=(0,.08,.04),g65=(.08,.33,.23),g40=(.32,.57,.48),g18=(.63,.81,.74),g08=(.83,.92,.88),white=(.92,.93,.92),gray=(.55,.58,.57),mid=(.28,.31,.3),ink=(.05,.065,.06),warn=(.45,.06,.012),tan=(.68,.45,.3))
COL={k:tuple(round(x**(1/2.2),3) for x in v) for k,v in COL.items()}
class S:
    def __init__(s): s.L=[]; s.n=0
    def add(s,e,c):
        s.n+=1; s.L.append(f'p{s.n} = {e} | mat("{c}",color={COL[c]},roughness=0.8)')
    def box(s,w,d,h,at,c,bev=0):   # at = 바닥 가운데
        at=at if isinstance(at,list) else [at]
        for i in range(0,len(at),200):
            P=",".join(f"({x:.3f},{y:.3f},{z+h/2:.3f})" for x,y,z in at[i:i+200])
            if bev: 
                for q in P.replace("),(",")|(").split("|"): s.add(f"box({w},{d},{h},at={q}) | bevel(vertical,{bev},3)",c)
            else: s.add(f"box({w},{d},{h},at=[{P}])",c)
    def cyl(s,r,h,at,c,axis='z',seg=40):
        at=at if isinstance(at,list) else [at]; o={'z':(0,0,h/2),'x':(h/2,0,0),'y':(0,h/2,0)}[axis]
        s.add(f"cyl({r},{h},segs={seg},axis={axis},at=[{','.join(f'({x+o[0]:.3f},{y+o[1]:.3f},{z+o[2]:.3f})' for x,y,z in at)}])",c)
    def tube(s,pts,r,c): s.add(f"tube([{','.join(f'({x:.3f},{y:.3f},{z:.3f})' for x,y,z in pts)}],r={r})",c)
    def raw(s,e,c): s.add(e,c)
def racks():
    s=S(); cam={}; x0=0
    for i,(n,v) in enumerate([("아마존",110),("구글",100),("마이크로소프트",85),("메타",70)]):
        X=i*9.2; rows=math.ceil(v/10); D=rows*1.75+1.6
        s.box(8,D,.3,(X,D/2,-.3),'g18',.15); s.box(8,.18,2.9,(X,D-.09,0),'g08'); s.box(.18,D,2.9,(X+3.91,D/2,0),'g08')
        P=[(X-3.15+.68*(k%10),1.0+1.75*(k//10),0) for k in range(v)]
        s.box(.6,1.0,2.0,P,'main'); s.box(.46,.03,.07,[(a,b-.51,z) for a,b,_ in P for z in(.35,.75,1.15,1.55)],'g40')
        s.box(.6,.9,.06,[(a,b,2.0) for a,b,_ in P],'g65')
        s.tube([(X-3.5,1+1.75*r,2.45) for r in(0,rows-1)],.09,'gray'); s.tube([(X+3.3,1+1.75*r,2.45) for r in(0,rows-1)],.09,'gray')
        s.box(1.5,1.5,1.3,[(X-2.6+2.6*k,-1.6,-.3) for k in range(3)],'white',.12); s.cyl(.52,.14,[(X-2.6+2.6*k,-1.6,1.0) for k in range(3)],'gray'); s.cyl(.36,.18,[(X-2.6+2.6*k,-1.6,1.0) for k in range(3)],'ink')
        cam[f"h{i}"]=[X,D,2.9]; cam[f"f{i}"]=[X,-2.6,-.3]
    return s,dict(az=-76,el=44,h=21.5,w=1900,hpx=800,target=[14.2,8.4,.6],pts=cam)
def chip():
    s=S(); z=0; M=[(-4.4,-1.9),(-4.4,1.9),(4.4,-1.9),(4.4,1.9)]
    s.cyl(.17,.22,[(x*.82,y*.82,-.24) for x in range(-8,9) for y in range(-5,6)],'gray',seg=14)
    s.box(15,10.4,.55,(0,0,0),'g40',.5); s.box(.5,.3,.22,[(x*.9,y,.55) for x in range(-7,8) for y in(-4.75,4.75)],'tan')
    a=2.5; s.box(12.6,8.4,.28,(0,0,a),'g08'); s.box(.05,8,.03,[(x*.4,0,a+.28) for x in range(-5,6)],'g40'); s.box(12.2,.05,.03,[(0,y*.45,a+.28) for y in range(-8,9)],'g40')
    b=4.9; s.box(5.2,6.8,.6,(0,0,b),'mid'); s.box(1.05,1.05,.05,[(-1.8+1.2*i,-2.55+1.27*j,b+.6) for i in range(4) for j in range(5)],'gray')
    for x,y in M: s.box(2.7,3.1,.25,(x,y,b),'ink')
    for x,y in M[1:]: s.box(2.45,2.85,.13,[(x,y,b+.32+.2*k) for k in range(12)],'main')
    x,y=M[0]; s.box(2.45,2.85,.13,[(x,y,b+.5+.43*k) for k in range(12)],'main'); s.cyl(.05,5.2,[(x-.6+.4*i,y-.3+.6*j,b+.25) for i in range(4) for j in range(2)],'tan',seg=10)
    return s,dict(az=-56,el=24,h=13.6,w=1500,hpx=1160,target=[-.1,0,4.55],pts=dict(sub=[-7.5,-3.5,.3],inter=[-6.3,2.5,a+.2],gpu=[1.6,-3.4,b+.35],hbm=[-5.6,-2.6,b+3.4],hbm2=[4.9,3.3,b+2],ball=[5.7,-4.1,-.12],inter2=[6.3,1.0,a+.2],top=[-4.4,-1.9,b+5.4]))
def wafer():
    s=S(); G=[("main",145,.3),("mid",12,1.1),("warn",11,1.1),("g40",8,.3),("g65",6,.3),("tan",5,.3),("white",13,.3)]
    st=1.2; cand=[]
    for i in range(-9,10):
        for j in range(-9,10): cand.append(((i+.5)*st,(j)*st))
    cand.sort(key=lambda p:p[0]**2+p[1]**2); C=sorted(cand[:200],key=lambda p:(round(p[0],3),p[1])); R=max(math.hypot(abs(x)+.6,abs(y)+.6) for x,y in C)+.12
    s.cyl(R+1.5,.35,(0,0,-.75),'g18',seg=96); s.cyl(R+.05,.4,(0,0,-.4),'g08',seg=96); s.cyl(R,.12,(0,0,0),'g18',seg=96)
    k=0; cen={}
    for c,n,h in G:
        P=C[k:k+n]; k+=n; s.box(1.06,1.06,h,[(x,y,.12) for x,y in P],c)
        s.box(.4,.4,.04,[(x+dx,y+dy,.12+h) for x,y in P for dx in(-.24,.24) for dy in(-.24,.24)],{'main':'g65','tan':'g08','warn':'tan','g40':'g18','g65':'g40','white':'gray','mid':'gray'}[c])
        cen[c]=[sum(p[0] for p in P)/n,sum(p[1] for p in P)/n,.12+h]; q=min(P,key=lambda p:p[1]); cen[c+"_f"]=[q[0],q[1]-.5,.12+h]; q=max(P,key=lambda p:p[1]); cen[c+"_b"]=[q[0],q[1]+.4,.12+h]
    print("R",R,cen); return s,dict(az=-86,el=46,h=17.5,w=1500,hpx=1000,target=[0,0,0],pts=cen)
def euv():
    s=S(); 
    s.box(24,9,.5,(0,0,-.5),'g18',.2); s.box(24,.25,10,(0,4.4,0),'g08'); s.box(.25,9,10,(11.9,0,0),'g08')
    s.box(22,.12,.12,[(0,4.2,z) for z in(2.2,8.6)],'g40'); s.box(.12,.12,10,[(x,4.2,0) for x in(-9,-4.2,1,6)],'g40')
    # 광원 용기
    s.raw("cyl(2.3,3.4,segs=48,axis=x,at=(-8.6,0.6,3.0)) | cut(cyl(2.0,4,segs=48,axis=x,at=(-8.6,0.6,3.0))) | cut(box(5,3,6,at=(-8.6,-1.2,4.2)))",'gray')
    s.raw("sphere(1.75,segs=40) | cut(sphere(1.6,segs=40)) | cut(box(4,4,4,at=(1.4,0,0))) | move(-8.2,0.6,3.0)",'tan')
    s.box(5,2.4,.4,(-8.6,.6,0),'mid'); s.box(.5,2,1,[(-10,.6,.3),(-7.2,.6,.3)],'mid'); s.cyl(.35,2.2,(-8.0,.6,5.0),'ink'); s.cyl(.6,.5,(-8.0,.6,7.1),'mid'); s.raw("sphere(0.16,segs=14,at=[(-8.0,0.6,4.7),(-8.0,0.6,4.25),(-8.0,0.6,3.8),(-8.0,0.6,3.35)])",'white'); s.raw("sphere(0.3,segs=20,at=(-8.0,0.6,3.0))",'warn')
    s.box(5.2,2.2,1.7,(-8.6,-3.0,0),'white',.15); s.box(.05,.02,1.0,[(-10.6+.3*k,-4.11,.35) for k in range(9)],'gray'); s.tube([(-10.8,-2.2,1.2),(-11.4,-1,1.8),(-11.4,.6,3.0),(-10.2,.6,3.0)],.17,'warn')
    # 거울
    mir=[(-3.4,.6,1.6,20,1.05),(-1.6,.6,6.4,195,1.05),(1.0,.6,2.3,10,.95),(3.2,.6,5.6,190,1.0),(5.2,.6,2.9,-12,.9),(7.2,.6,5.3,170,1.1)]
    for x,y,z,r,q in mir:
        s.raw(f"cyl({q},0.3,segs=44) | rot(0,{r},0) | move({x},{y},{z})",'g40'); s.raw(f"cyl({q+.18},0.22,segs=44,at=(0,0,-0.25)) | rot(0,{r},0) | move({x},{y},{z})",'mid')
        s.box(.22,3.2,.22,(x,2.7,z-.1),'mid')
    # 마스크대(위), 웨이퍼대(아래)
    s.box(4.4,2.6,.35,(1.0,.8,8.6),'mid'); s.box(1.7,1.7,.14,(1.0,.6,8.44),'ink'); s.box(5.4,.25,.25,[(1.0,-.5,9.0),(1.0,2.1,9.0)],'gray')
    s.box(5.4,4.4,.5,(8.1,.2,0),'mid'); s.box(3.6,3.4,.45,(8.2,.4,.5),'white',.1); s.cyl(1.45,.1,(8.2,.4,.95),'main',seg=64); s.box(.3,.3,.03,[(8.2+i*.38,.4+j*.38,1.05) for i in range(-3,4) for j in range(-3,4) if i*i+j*j<11],'g18')
    B=[(-8,.6,3),(-5.6,.6,3.0),(-3.4,.6,1.8),(-1.6,.6,6.2),(1.0,.6,8.4),(1.0,.6,2.5),(3.2,.6,5.4),(5.2,.6,3.1),(7.2,.6,5.1),(8.2,.4,1.05)]
    for p,q in zip(B,B[1:]): s.tube([p,q],.085,'warn')
    s.box(2.6,1.2,2.6,(3.6,-3.4,0),'white',.1); s.box(1.7,.05,1.0,(3.6,-4.01,1.2),'dark')
    return s,dict(az=-75,el=20,h=13.4,w=1800,hpx=980,target=[0,.2,4.35],pts=dict(src=[-8,.6,3],drop=[-8,.6,6.4],laser=[-8.6,-4.1,1.3],mir=[-1.6,.2,6.5],mir2=[3.2,.2,5.8],mask=[1.0,-.6,8.8],waf=[8.4,-.6,1.05],stage=[8.2,-1.9,.3]))
def power():
    s=S(); s.box(40,11,.4,(0,0,-.4),'g18',.2)
    # 송전탑
    for x,y in[(-17.5,1.5)]:
        for a,b in[(-1,-1),(1,-1),(1,1),(-1,1)]: s.tube([(x+a*1.3,y+b*1.3,0),(x+a*.35,y+b*.35,6.5),(x+a*.12,y+b*.12,9.6)],.09,'mid')
        for z,q in[(1.6,1.08),(3.2,.84),(4.8,.6),(6.4,.37)]: s.tube([(x-q,y-q,z),(x+q,y-q,z),(x+q,y+q,z),(x-q,y+q,z),(x-q,y-q,z)],.05,'mid')
        for z in(6.6,8.0): s.box(.16,5.4,.16,(x,y,z),'mid'); s.cyl(.1,.6,[(x,y+b,z-.6) for b in(-2.5,2.5)],'tan',seg=12)
        for b in(-2.5,2.5): s.tube([(x,y+b,6.0),(x+2.4,y+b*.8,4.9),(-12.4,y+b*.4,3.75)],.045,'ink')
    # 변압기
    for y in(-1.4,2.4):
        s.box(2.8,2.0,2.2,(-12.2,y,.3),'gray',.1); s.box(3.2,2.4,.3,(-12.2,y,0),'mid'); s.box(.08,.5,1.7,[(-13.4+.27*k,y-1.2,.5) for k in range(10)],'mid'); s.cyl(.14,1.1,[(-13+.8*k,y,2.5) for k in range(3)],'tan',seg=16); s.cyl(.35,1.8,(-13.1,y+.6,2.9),'gray',axis='x',seg=24)
    # 건물 : 뒤벽, 바닥
    s.box(26,9.6,.12,(6,0,0),'white'); s.box(26,.2,5.2,(6,4.8,0),'g08'); s.box(.2,9.6,5.2,(18.9,0,0),'g08'); s.box(.16,.3,5.2,[(x,4.6,0) for x in range(-6,19,4)],'g40')
    # 배터리실
    for k in range(4): s.box(.95,1.3,2.5,[(-5.6+1.05*k,y,.12) for y in(-2.6,.2,3.0)],'g40'); s.box(.7,.04,.28,[(-5.6+1.05*k,y-.67,z) for y in(-2.6,.2,3.0) for z in(.4,.85,1.3,1.75,2.2)],'g08')
    # 랙 : 1.7/4.6 만 켜짐(46칸 중 17)
    k=0
    for r,y in enumerate((-2.9,3.1)):
        for c in range(23):
            on=k<17; k+=1; x=.4+.63*c; s.box(.57,1.3,2.7,(x,y,.12),'main' if on else 'white'); s.box(.42,.04,.1,[(x,y-.67,z) for z in(.5,.95,1.4,1.85,2.3)],'g18' if on else 'gray')
    s.box(15,.5,.14,[(7.3,-2.9,3.5),(7.3,3.1,3.5)],'warn'); s.box(3.4,.4,.14,(-1.7,-2.9,3.5),'warn'); s.box(4.4,.4,.14,(-1.2,3.1,3.5),'warn'); s.box(.05,.05,.7,[(.7+1.9*k,y,2.8) for k in range(8) for y in(-2.9,3.1)],'ink')
    s.tube([(-10.8,-1.4,1.2),(-8.6,-1.4,1.2),(-7.4,-1.4,3.57),(-3.4,-2.9,3.57)],.14,'warn'); s.tube([(-10.8,2.4,1.2),(-8.6,2.4,1.2),(-7.4,2.4,3.57),(-3.4,3.1,3.57)],.14,'warn')
    # 냉각
    for y in(-2.4,.4,3.2): s.box(2.1,2.0,2.3,(16.9,y,.12),'g65',.1); s.cyl(.75,.2,(16.9,y,2.42),'mid'); s.cyl(.58,.24,(16.9,y,2.42),'ink')
    s.tube([(15.8,-.6,.5),(.4,-.6,.5)],.17,'g65'); s.tube([(15.8,.6,.5),(.4,.6,.5)],.17,'g40')
    return s,dict(az=-80,el=30,h=17.6,w=1900,hpx=800,target=[.6,.2,2.7],pts=dict(tower=[-17.5,1.5,9.6],trans=[-12.2,-1.4,3.4],batt=[-4,-2.6,2.7],on=[3.4,-3.4,2.9],off=[12,-3.4,2.9],cool=[16.9,-2.4,2.7],bus=[7.3,-2.9,3.65]))
def coins():
    s=S(); pts={}
    for g,(X,A) in enumerate([(0,(10,10)),(15,(2,18))]):
        s.box(12.4,6.4,.5,(X,0,-.5),'g18',.4)
        for i,n in enumerate(A):
            x=X-2.9+5.8*i; c='main' if i==0 else 'gray'; s.cyl(2.2,.16,(x,0,0),'g08',seg=56); P=[(x,0,.16+.44*k) for k in range(n)]; s.cyl(1.75,.36,P,c,seg=56); s.cyl(1.79,.1,[(a,b,z+.13) for a,b,z in P],'g65' if i==0 else 'white',seg=56); s.cyl(1.25,.03,(x,0,.16+.44*(n-1)+.36),'g40' if i==0 else 'white',seg=48)
            pts[f't{g}{i}']=[x,0,.2+.44*n]; pts[f'f{g}{i}']=[x,-2.3,0]
        pts[f'p{g}']=[X,-3.2,-.5]
    s.box(.9,.25,.1,(7.5,0,-.35),'main') if 0 else None
    return s,dict(az=-90,el=22,w=1700,pts=pts)
def ships():
    s=S(); pts={}; s.box(31,28,.3,(1.0,-1.6,-1.5),'g08',.4)
    s.box(3.2,.1,.03,[(-10+7*i+(j%2)*3,-14.6+j*2.9,-1.2) for i in range(4) for j in range(9)],'g18')
    for i,(n,v) in enumerate([("1월",20.5),("10월",56.4)]):
        X=1.6*i; Y=[6.4,-8.0][i]; L=17; W=6.0; cc=['g65','main'][i]
        s.box(L+3.4,W,1.5,(X-1.2,Y+1.95,-1.2),'mid'); s.raw(f"box({W/2**.5:.3f},{W/2**.5:.3f},1.5,at=({X+9.0},{Y+1.95},-0.45)) | rot(0,0,0)",'mid') if 0 else None
        s.raw(f"box({W/2**.5:.3f},{W/2**.5:.3f},1.5) | rot(0,0,45) | move({X+9.0},{Y+1.95},-0.45)",'mid')
        s.box(L+3.4,W+.08,.3,(X-1.2,Y+1.95,-1.2),'warn'); s.raw(f"box({(W+.08)/2**.5:.3f},{(W+.08)/2**.5:.3f},.3) | rot(0,0,45) | move({X+9.0},{Y+1.95},-1.05)",'warn')
        s.box(L+3,W-.4,.08,(X-1.2,Y+1.95,.3),'g18')
        s.box(1.9,5.0,4.6,(X-9.6,Y+1.95,.3),'white',.15); s.box(1.2,6.2,.9,(X-9.6,Y+1.95,4.9),'white'); s.box(.05,5.4,.45,(X-8.98,Y+1.95,5.1),'ink'); s.box(1.3,.05,.45,(X-9.6,Y-1.16,5.1),'ink'); s.box(.4,.04,.3,[(X-10.1+.5*a,Y-.56,.9+.9*b) for a in range(3) for b in range(4)],'dark'); s.cyl(.5,2.0,(X-11.2,Y+1.95,1.6),'main'); s.cyl(.52,.4,(X-11.2,Y+1.95,3.0),'white'); s.box(.9,2,1.4,(X-11.2,Y+1.95,.3),'white')
        full=int(v); P=[]
        def at(k): t,r=divmod(k,20); return (X-6.4+(r//4)*3.05,Y+(r%4)*1.3,.38+t*1.2)
        P=[at(k) for k in range(full)]; s.box(2.9,1.2,1.15,P,cc); s.box(.05,1.26,.99,[(x+d,y,z+.08) for x,y,z in P for d in(-1.2,-.8,-.4,0,.4,.8,1.2)],'g40' if i==0 else 'g65')
        f=v-full; x,y,z=at(full); s.box(2.9*f,1.2,1.15,(x-1.45+1.45*f,y,z),'tan')
        s.cyl(.09,3.4,(X+10.6,Y+1.95,.3),'mid'); pts[f'n{i}']=[X+12.6,Y+1.95,.3]; pts[f's{i}']=[X-.4,Y+2,[1.6,4.0][i]]; pts[f'b{i}']=[X-1,Y-1.2,-1.2]
    return s,dict(az=-66,el=27,w=1700,pts=pts)
def tanks():
    s=S(); pts={}; V=[.006,2.79,1.39,4.28,3.0]; K=2.0
    s.box(37,8,.5,(14.8,0,-.5),'g18',.4)
    for i,v in enumerate(V):
        X=7.4*i; s.raw(f"cyl(2.75,9.6,segs=64,at=({X},0,4.8)) | cut(cyl(2.55,9.7,segs=64,at=({X},0,5.0))) | cut(box(8,4,12,at=({X},-2.35,6.2)))",'white'); s.cyl(2.75,.2,(X,0,0),'gray',seg=64)
        if v>.1: s.cyl(2.5,v*K,(X,0,.2),'warn' if i==2 else 'main' if i==4 else 'g65',seg=64); s.cyl(2.5,.05,(X,0,.2+v*K),'tan' if i==2 else 'g40',seg=64)
        else: s.cyl(2.5,.05,(X,0,.2),'g40',seg=64)
        s.box(.7,.06,.06,[(X+2.2,-.36,.2+K*t) for t in(1,2,3,4)],'mid')
        s.tube([(X-3.3,1.6,0),(X-3.3,1.6,10.3),(X-1.2,.8,10.3),(X-1.2,.8,9.4)],.18,'gray'); s.cyl(.42,.14,(X-3.3,1.05,5.5),'mid',axis='y')
        pts[f't{i}']=[X,0,9.7]; pts[f'w{i}']=[X,-1,.2+max(v,.05)*K]; pts[f'f{i}']=[X,-3,-.3]
    return s,dict(az=-90,el=20,w=1900,pts=pts)
def stack():
    s=S(); pts={}; s.box(27,8,.4,(6.5,0,-.4),'g18',.3)
    for i,n in enumerate((24,30)):
        X=13*i; s.box(10.4,6,.35,(X,0,0),'mid')
        for a,b,c in((0,24,'g40'),(24,30,'main')):
            P=[(X,0,.35+.34*k) for k in range(a,min(b,n))]
            if P: s.box(9.6,5.2,.25,P,c)
        H=.35+.34*n; s.cyl(.2,H-.2,[(X-4.2+1.2*a,-2.6,.35) for a in range(8)],'white',seg=20); s.cyl(.2,.22,[(X-4.2+1.2*a,b,H-.09) for a in range(8) for b in(-1.4,-.2,1,2.2)],'white',seg=18)
        pts[f'l{i}']=[X-4.8,-2.6,.35+.34*24-.05]; pts[f'r{i}']=[X+4.8,-2.6,.35+.34*24-.05]; pts[f't{i}']=[X,2.6,H]; pts[f'h{i}']=[X+4.8,-2.6,H-.09]; pts[f'b{i}']=[X,-4,-.4]
    return s,dict(az=-90,el=5,w=1700,pts=pts)
def columns():
    s=S(); pts={}; V=[23,22,20,20,15]; s.box(27.5,5,.4,(11,0,-.4),'g18',.3)
    for i,v in enumerate(V):
        X=5.5*i
        for a,b,c,l in((0,10,'g40','g08'),(10,v,'warn' if i==1 else 'main','tan' if i==1 else 'g18')):
            P=[(X,0,.05+.5*k) for k in range(a,b)]; s.box(3.6,2.8,.42,P,c); s.box(1.9,.04,.1,[(x-.6,y-1.42,z+.16) for x,y,z in P],l); s.box(.18,.04,.16,[(x+d,y-1.42,z+.13) for x,y,z in P for d in(1.0,1.35)],l)
        pts[f't{i}']=[X,1.4,.05+.5*v]; pts[f'b{i}']=[X,-2.5,-.4]
    for k in(1,2): pts[f'k{k}']=[-1.8,-1.4,.05+5*k-.04]; pts[f'm{k}']=[[23.8,18.6][k-1],-1.4,.05+5*k-.04]
    return s,dict(az=-90,el=9,w=1700,pts=pts)
def office():
    s=S(); s.box(9,6,.3,(0,0,-.3),'g18',.3); s.box(4.4,3.2,6,(-.8,.4,0),'white',.1); s.box(3.9,.05,.4,[(-.8,-1.22,.7+.75*k) for k in range(7)],'main'); s.box(.05,2.7,.4,[(1.42,.4,.7+.75*k) for k in range(7)],'g65'); s.box(1.6,1.2,.6,(-.8,.6,6),'g40'); s.box(2.6,2.4,2.4,(2.9,-.2,0),'g40',.1); s.box(2.1,.05,.35,[(2.9,-1.42,.6+.75*k) for k in range(2)],'white')
    return s,dict(az=-62,el=22,w=900,pts={})
def cloudco():
    s=S(); s.box(9,6,.3,(0,0,-.3),'g18',.3); s.box(6.4,3.4,3.2,(0,.2,0),'main',.1); s.box(5.8,.05,.14,[(0,-1.52,.6+.55*k) for k in range(5)],'g18'); s.box(1.1,1.5,.5,[(-2.3+1.5*k,.2,3.2) for k in range(4)],'white'); s.cyl(.36,.12,[(-2.3+1.5*k,.2,3.7) for k in range(4)],'ink',seg=20); s.box(1.0,.1,1.3,(2.2,-1.55,0),'g08')
    return s,dict(az=-62,el=22,w=900,pts={})
def bank():
    s=S(); s.box(9,6.4,.3,(0,0,-.3),'g18',.3); s.box(7.4,5,.3,(0,0,0),'gray'); s.box(6.8,4.4,.3,(0,0,.3),'gray'); s.box(5.6,3,3.2,(0,.4,.6),'white'); s.cyl(.3,3.2,[(-2.7+1.08*k,-1.7,.6) for k in range(6)],'white',seg=28); s.box(6.6,4.4,.45,(0,0,3.8),'gray')
    for k in range(6): s.box(6.4-1.05*k,4.2,.24,(0,0,4.25+.24*k),'white')
    s.box(1.0,.08,2.0,(0,-1.12,.6),'mid'); return s,dict(az=-66,el=18,w=900,pts={})
def site():
    s=S(); s.box(13,8,.3,(0,0,-.3),'g18',.3)
    for x in range(5):
        for y in range(3): s.box(.22,.22,3.6 if x<3 else 1.8,(-5+1.9*x,-2+1.9*y,0),'gray')
    s.box(8,4.2,.16,(-1.2,-.1,1.7),'white'); s.box(4.2,4.2,.16,(-3.1,-.1,3.5),'white'); s.box(3.4,3.6,1.5,(-3.2,0,.05),'g08')
    X,Y=4.6,1.2; s.box(1.5,1.5,.3,(X,Y,0),'mid')
    for a in(-.3,.3):
        for b in(-.3,.3): s.box(.13,.13,7.4,(X+a,Y+b,.3),'warn')
    s.box(.72,.72,.08,[(X,Y,1+.8*k) for k in range(8)],'warn'); s.box(10.4,.36,.32,(X-3.4,Y,7.7),'warn'); s.box(1.1,.8,.8,(X+1.4,Y,7.0),'ink'); s.tube([(X-7,Y,7.7),(X-7,Y,5.6)],.05,'ink'); s.box(1.1,.9,.7,(X-7,Y,4.9),'g40')
    return s,dict(az=-66,el=20,w=1000,pts={})
def gaswell():
    s=S(); s.box(15,7,.4,(0,0,-.4),'g18'); s.box(15,7,1.6,(0,0,-2.0),'gray'); s.box(15,7,1.0,(0,0,-3.0),'mid'); s.box(15,7,.5,(0,0,-3.5),'gray')
    X=-4.4; Y=-1.6
    for a,b in[(-1,-1),(1,-1),(1,1),(-1,1)]: s.tube([(X+a*1.1,Y+b*1.1,0),(X+a*.25,Y+b*.25,6.4)],.12,'dark')
    for z,q in[(1.3,.93),(2.7,.75),(4.1,.55),(5.4,.38)]: s.tube([(X-q,Y-q,z),(X+q,Y-q,z),(X+q,Y+q,z),(X-q,Y+q,z),(X-q,Y-q,z)],.07,'dark')
    s.box(.9,.9,.4,(X,Y,6.4),'ink'); s.tube([(X,-3.55,0),(X,-3.55,-1.7),(X+.3,-3.55,-2.3),(X+1,-3.55,-2.5),(6.4,-3.55,-2.5)],.17,'warn'); s.box(.1,.1,.7,[(-2.6+1.2*k,-3.55,-2.85) for k in range(8)],'tan')
    s.cyl(1.2,2.6,[(1.6,.6,0),(4.8,.6,0)],'white'); s.cyl(1.22,.3,[(1.6,.6,1.9),(4.8,.6,1.9)],'g65'); s.tube([(X,Y,.35),(1.6,Y,.35),(1.6,.6,.35)],.18,'warn'); return s,dict(az=-74,el=20,w=1000,pts={})
def plant():
    s=S(); s.box(13.5,9,.4,(0,0,-.4),'g18',.3)
    for y in(-2.4,1.4): s.box(6.4,2.8,2.6,(-2.4,y,0),'white',.1); s.box(6.0,.05,.35,(-2.4,y-1.42,1.7),'g65'); s.box(2.0,2.3,3.8,(2.2,y,0),'g65'); s.cyl(.62,7.4,(4.3,y,0),'gray'); s.cyl(.65,.6,(4.3,y,6.4),'warn'); s.box(1.4,1.6,.8,(-3.6,y,2.6),'g40')
    return s,dict(az=-66,el=22,w=1000,pts={})
def datacenter():
    s=S(); s.box(14,10,.4,(0,0,-.4),'g18',.3)
    for y in(-2.4,1.9): s.box(12,3.3,2.8,(0,y,0),'main',.1); s.box(11.4,.05,.14,[(0,y-1.67,z) for z in(.7,1.25,1.8)],'g18'); s.box(1.1,1.8,.6,[(-5+1.65*k,y,2.8) for k in range(7)],'white'); s.cyl(.4,.14,[(-5+1.65*k,y,3.4) for k in range(7)],'ink',seg=20)
    return s,dict(az=-66,el=24,w=1000,pts={})
def _layers(s,W,D=7,cx=0,gaps=()):
    """머리 단면 : 피질, 경막, 두개골, 두피. gaps = 두개골과 두피를 비울 (가운데 x, 반지름)"""
    s.box(W,D,4,(cx,D/2,0),'g18',.15); s.box(W,D,.28,(cx,D/2,4),'g65')
    e=[cx-W/2]+[v for g,r in sorted(gaps) for v in(g-r,g+r)]+[cx+W/2]
    for a,b in zip(e[::2],e[1::2]): s.box(b-a,D,2,((a+b)/2,D/2,4.28),'white'); s.box(b-a,D,.7,((a+b)/2,D/2,6.28),'g40')
    for g,r in gaps:
        s.box(2*r,D-r-.2,2,(g,r+.2+(D-r-.2)/2,4.28),'white'); s.box(2*r,D-r-.2,.7,(g,r+.2+(D-r-.2)/2,6.28),'g40')
def implant():
    s=S(); s.box(17.5,9,.35,(0,3,-.35),'g08',.2); _layers(s,16,7,0,[(0,2.7)])
    s.cyl(2.5,1.9,(0,0,4.4),'main',seg=64); s.cyl(2.2,.12,(0,0,6.3),'dark',seg=64); s.box(5.4,.1,.7,(0,1.4,6.28),'g40')
    for k in range(10):
        x=-2.1+4.2*k/9; X=x*1.45; z=1.0+.35*(k%3)
        s.tube([(x*.8,-.12,4.5),(x,-.12,4.0),(X,-.12,3.1),(X,-.12,z)],.045,'ink'); s.cyl(.1,.12,[(X,-.12,z+.28*q) for q in range(6)],'warn',seg=12)
    return s,dict(az=-72,el=14,w=1200,pts=dict(chip=[-2.5,-.5,5.4],scalp=[-7,0,6.6],skull=[7,0,5.3],dura=[7,0,4.14],cortex=[7,0,2],thread=[3.05,-.12,1.9],tip=[-3.05,-.12,1.3]))
def depths():
    s=S(); s.box(37,9,.35,(14,3,-.35),'g08',.2); _layers(s,36,7,14,[(14,1.5),(28,1.7)])
    s.cyl(1.1,.35,(0,.9,6.98),'main',seg=48); s.cyl(.45,.5,(0,.9,7.33),'ink',seg=32); s.tube([(0,.9,7.8),(0,.9,8.6),(-1.6,.9,9.1)],.09,'ink')
    s.cyl(.62,4.6,(4.7,-.1,3.0),'warn',axis='x',seg=36)
    for k in range(9): s.cyl(.72,.12,(5.2+.42*k,-.1,3.0),'main',axis='x',seg=36)
    s.cyl(1.4,1.5,(14,0,4.9),'main',seg=48); s.box(3,.1,.7,(14,.7,6.28),'g40'); s.cyl(.24,.32,[(13.0+.66*k,-.1,4.3) for k in range(4)],'ink',seg=20)
    s.box(4.4,1.4,.16,(21,-.2,3.86),'main'); s.cyl(.1,.1,[(19.1+.42*k,-.75,3.78) for k in range(10)],'ink',seg=12); s.box(.7,.5,2.9,(23.0,-.05,4.0),'main')
    s.cyl(1.55,1.9,(28,0,4.4),'main',seg=48); s.box(3.4,.1,.7,(28,.8,6.28),'g40')
    for k in range(8):
        x=-1.3+2.6*k/7; s.tube([(28+x,-.12,4.5),(28+x*1.4,-.12,3.4),(28+x*1.4,-.12,1.5+.3*(k%3))],.045,'ink'); s.cyl(.09,.12,[(28+x*1.4,-.12,1.5+.3*(k%3)+.27*q) for q in range(5)],'warn',seg=12)
    return s,dict(az=-90,el=9,w=1800,pts={f'd{i}':[7*i,0,h] for i,h in enumerate((8.0,3.0,5.6,3.9,2.4))}|{f't{i}':[7*i,0,7] for i in range(5)}|dict(scalp=[-4,0,6.6],skull=[-4,0,5.3],dura=[-4,0,4.14],cortex=[-4,0,2]))
def _bars(V,C,unit,labels=None,gap=5.5,n=1700,lines=()):
    """정면 기둥 : 한 단 = unit, 마지막 단은 남은 만큼만"""
    s=S(); pts={}; W=gap*(len(V)-1); s.box(W+5.5,5,.4,(W/2,0,-.4),'g18',.3)
    for i,(v,c) in enumerate(zip(V,C)):
        X=gap*i; q=v/unit; k=int(q+1e-9); P=[(X,0,.05+.5*j) for j in range(k)]
        if P: s.box(3.6,2.8,.42,P,c)
        if q-k>.04: s.box(3.6,2.8,round(.42*(q-k),3),(X,0,.05+.5*k),c)
        pts[f't{i}']=[X,-1.4,.05+.5*q]; pts[f'b{i}']=[X,-2.5,-.4]
    for j,v in enumerate(lines): pts[f'k{j}']=[-2.6,-1.4,.05+.5*v/unit-.04]; pts[f'm{j}']=[W+2.6,-1.4,.05+.5*v/unit-.04]
    return s,dict(az=-90,el=9,w=n,pts=pts)
def speech(): return _bars([62,78,160],['main','main','gray'],10,gap=7,lines=(160,))
def bits(): return _bars([4.6,8,10,11.32],['g40','g40','main','main'],1,lines=(8,10))
def channels(): return _bars([1,3,10,25],['main','main','g40','g40'],1,n=1500)
def people():
    s=S(); pts={}; x=0
    for i,n in enumerate((1,3,7,20,30)):
        c=1 if n<4 else 3 if n<8 else 5; r=math.ceil(n/c); w=c*1.5+1.1; X=x+w/2; s.box(w,r*2.5+.1,.3,(X,(r-1)*1.25,-.3),'g18',.25)
        P=[(X+(k%c-(c-1)/2)*1.5,(k//c)*2.5,0) for k in range(n)]; m='main' if i==4 else 'g65'
        s.cyl(.46,1.25,P,m,seg=28); s.cyl(.3,.25,[(a,b,1.25) for a,b,_ in P],m,seg=28)
        for a,b,_ in P: s.raw(f"sphere(.42,at=({a:.3f},{b:.3f},1.85))",'tan')
        pts[f't{i}']=[X,(r-1)*2.5,2.4]; pts[f'f{i}']=[X,-1.3,-.3]; x+=w+1.5
    return s,dict(az=-90,el=42,w=1800,pts=pts)
def _brain(s,x=0,y=0,z=0,k=1):
    for sd in(-1,1):
        s.raw(f"sphere(1,segs=72) | scale({3.5*k},{1.5*k},{2.3*k}) | move({x},{y+sd*1.28*k},{z+2.7*k})",'g18')
        for j in range(9):
            t=-1.02+2.04*j/8; P=[]
            for q in range(15):
                f=-.35+q*(math.pi-.1)/14; a=t+.09*math.sin(q*.75+j*1.3); P.append((x+3.53*k*math.sin(a),y+sd*1.28*k+sd*1.53*k*math.cos(a)*math.cos(f),z+2.7*k+2.33*k*math.cos(a)*math.sin(f)))
            s.tube(P,.13*k,'g40')
    s.raw(f"sphere(1,segs=48) | scale({1.25*k},{1.5*k},{.85*k}) | move({x+2.3*k},{y},{z+.95*k})",'g65'); s.cyl(.55*k,1.9*k,(x+1.25*k,y,z-.7*k),'tan')
def brain():
    s=S(); _brain(s); return s,dict(az=-62,el=20,w=1100,pts=dict(motor=[0,-1.4,4.9],stem=[1.25,-.3,-.7],front=[-3.5,-1.3,2.7]))
def robothand():
    s=S(); s.cyl(1.9,.5,(0,0,-6.4),'g18',seg=48); s.cyl(.85,3.6,(0,0,-5.9),'gray',seg=40); s.cyl(1.15,.7,(0,0,-2.4),'dark',seg=40); s.box(3.6,1.3,3.2,(0,0,-1.7),'main',.35)
    for i,h in enumerate((1.0,1.25,1.15,.85)):
        x=-1.35+.9*i; s.cyl(.36,h+.5,(x,0,1.5),'g18',seg=28); s.raw(f"sphere(.4,at=({x},0,{2.1+h:.2f}))",'dark'); s.cyl(.33,h,(x,0,2.2+h),'g18',seg=28); s.raw(f"sphere(.36,at=({x},0,{2.25+2*h:.2f}))",'warn')
    s.tube([(1.7,0,-.7),(2.7,0,.1),(3.0,0,1.5)],.38,'g18'); s.raw("sphere(.42,at=(2.7,0,.1))",'dark'); s.raw("sphere(.4,at=(3.0,0,1.55))",'warn')
    return s,dict(az=-66,el=14,w=900,pts=dict(tip=[-.45,0,5],base=[0,-1.9,-6.4]))
def monitor():
    s=S(); s.box(4.4,2.6,.25,(0,0,-1.6),'g18',.4); s.box(.8,.5,1.8,(0,.3,-1.4),'gray'); s.box(9.4,.45,5.8,(0,0,0),'dark',.1); s.box(8.8,.06,5.2,(0,-.25,.3),'g08')
    s.box(5.0,.05,.3,[(-1.4,-.3,4.6),(-1.4,-.3,3.9)],'g40'); s.box(2.0,.05,1.3,[(-2.9,-.3,1.0),(-.5,-.3,1.0)],'g18'); s.box(2.0,.06,1.3,(1.9,-.3,1.0),'main')
    s.raw("prism([(0,0),(0,1.5),(.38,1.15),(.95,1.1)],.1) | rot(90,0,0) | move(2.2,-.35,.6)",'warn') if 0 else s.tube([(2.1,-.42,1.9),(2.1,-.42,.9),(2.45,-.42,1.2),(2.8,-.42,1.2),(2.1,-.42,1.9)],.1,'warn')
    return s,dict(az=-70,el=14,w=1000,pts=dict(cur=[2.1,-.4,1.9]))
def pins():
    s=S(); pts={}; x=0
    for i,(n,c) in enumerate(((8,4),(96,10),(421,20),(1024,32))):
        g=.62; r=math.ceil(n/c); w=c*g+.8; X=x+w/2; s.box(w,r*g+.8,.35,(X,(r-1)*g/2,-.35),'g18',.2)
        P=[(X+(k%c-(c-1)/2)*g,(k//c)*g,0) for k in range(n)]; s.box(.26,.26,.9,P,'main' if i==3 else 'g65'); s.box(.26,.26,.16,[(a,b,.9) for a,b,_ in P],'tan')
        pts[f't{i}']=[X,(r-1)*g,1.1]; pts[f'f{i}']=[X,-.8,-.35]; x+=w+1.9
    return s,dict(az=-90,el=40,w=1900,pts=pts)
def threads():
    s=S(); s.box(35,5,3,(0,2.5,0),'g18',.15); s.box(35,5,.28,(0,2.5,3),'g65'); s.box(34,1.6,.7,(0,1.2,6.6),'main',.2)
    for k in range(64):
        x=-16.4+32.8*k/63; out=k<54; c='warn' if out else 'main'
        if out: s.tube([(x,-.12,6.7),(x+.12,-.3,5.6),(x-.1,-.35,4.6),(x+.05,-.3,3.7)],.075,c)
        else: s.tube([(x,-.12,6.7),(x,-.12,.9)],.075,c); s.cyl(.14,.14,[(x,-.12,.9+.3*q) for q in range(6)],'dark',seg=12)
    return s,dict(az=-90,el=9,w=1800,pts=dict(out=[-3,-.3,4.6],inn=[14.2,-.12,2],outl=[-16.4,-.3,3.5],outr=[11.2,-.3,3.5],inl=[11.7,0,.6],inr=[16.4,0,.6],dura=[-17.5,0,3.14],cortex=[-17.5,0,1.5],dev=[-17,.4,6.95]))
def duracut():
    s=S(); pts={}
    for i,X in enumerate((0,19)):
        s.box(16,7,3.6,(X,3.5,0),'g18',.15)
        if i==0:
            s.box(5,7,.4,[(X-5.5,3.5,3.6),(X+5.5,3.5,3.6)],'g65'); s.box(6,2.2,.4,(X,5.9,3.6),'g65')
            for d in(-1,1): s.tube([(X+d*3,1.2,3.95),(X+d*3.7,1.2,4.7),(X+d*4.7,1.2,4.9)],.26,'warn'); s.tube([(X+d*3,2.8,3.95),(X+d*3.7,2.8,4.7),(X+d*4.7,2.8,4.9)],.26,'warn')
        else: s.box(16,7,.4,(X,3.5,3.6),'g65')
        for k in range(7):
            x=X-2.1+.7*k; s.tube([(x,-.12,7.6),(x,-.12,1.4+.3*(k%3))],.08,'ink'); s.cyl(.14,.16,[(x,-.12,1.4+.3*(k%3)+.32*q) for q in range(4)],'warn',seg=12)
        s.box(5.6,1.4,.5,(X,.6,7.5),'main',.15); pts[f't{i}']=[X,0,8.1]; pts[f'b{i}']=[X,0,0]; pts[f'd{i}']=[X+(5.5 if i==0 else 6),0,3.8]; pts[f'h{i}']=[X,.8,3.7]
    return s,dict(az=-90,el=15,w=1700,pts=pts)
def twodev():
    s=S(); s.box(33,9,.35,(9,3,-.35),'g08',.2); _layers(s,32,7,9,[(0,2.7),(18,2.7)])
    s.cyl(2.5,1.5,(0,0,4.9),'main',seg=56); s.cyl(2.2,.12,(0,0,6.4),'dark',seg=56); s.box(5.4,.1,.7,(0,1.4,6.28),'g40'); s.cyl(.3,.4,[(-1.95+1.3*k,-.1,4.3) for k in range(4)],'warn',seg=24)
    s.cyl(2.5,1.9,(18,0,4.4),'main',seg=56); s.cyl(2.2,.12,(18,0,6.3),'dark',seg=56); s.box(5.4,.1,.7,(18,1.4,6.28),'g40')
    for k in range(12):
        x=18-2.1+4.2*k/11; X=18+(x-18)*1.35; z=1+.35*(k%3); s.tube([(x,-.12,4.5),(X,-.12,3.4),(X,-.12,z)],.05,'ink'); s.cyl(.11,.12,[(X,-.12,z+.28*q) for q in range(6)],'warn',seg=12)
    return s,dict(az=-90,el=10,w=1700,pts=dict(a=[0,0,6.6],b=[18,0,6.5],ea=[1.95,-.1,4.4],eb=[20.8,-.1,1.6],scalp=[-7,0,6.6],skull=[-7,0,5.3],dura=[-7,0,4.14],cortex=[-7,0,2]))
def price():
    s=S(); pts={}
    for i,n in enumerate((7,5)):
        x=9*i; s.box(7,6,.5,(x,0,-.5),'g18',.4); P=[(x,0,.05+.6*k) for k in range(n)]; s.cyl(2.2,.5,P,'main' if i==0 else 'gray',seg=56); s.cyl(2.24,.12,[(a,b,z+.2) for a,b,z in P],'g65' if i==0 else 'white',seg=56)
        s.cyl(1.6,.03,(x,0,.05+.6*(n-1)+.5),'g40' if i==0 else 'white',seg=48); pts[f't{i}']=[x,0,.6*n]; pts[f'f{i}']=[x,-3,-.5]
    return s,dict(az=-90,el=20,w=1300,pts=pts)
def note():
    s=S(); s.box(6.4,8,.3,(0,0,-.3),'g18',.3); s.box(5.4,7,.12,(0,0,0),'white',.1); s.box(4.2,.12,.05,[(0,2.6-.9*k,.12) for k in range(3)],'g40')
    s.tube([(-2.0,-.5,.2),(-1.6,.1,.2),(-1.2,-.5,.2),(-.8,.1,.2),(-.4,-.5,.2),(0,.1,.2),(.4,-.5,.2)],.09,'main')
    s.tube([(.4,-.5,.35),(.75,-.8,1.0)],.12,'ink'); s.tube([(.75,-.8,1.0),(3.0,-2.7,5.2)],.33,'warn'); return s,dict(az=-66,el=32,w=900,pts=dict(tip=[.4,-.5,.3]))
def voice():
    s=S(); s.box(6.2,1.0,4.2,(0,0,1.4),'main',.4); s.raw("box(1.1,.9,1.1) | rot(0,45,0) | move(-1.6,0,1.4)",'main')
    s.box(.42,.12,1,[(-2.1,-.5,3.0)],'g08'); [s.box(.42,.12,h,(-2.1+.7*i,-.5,3.5-h/2),'g08') for i,h in enumerate((1.0,1.9,2.8,1.5,2.4,1.1,.6)) if i]
    s.cyl(1.5,.3,(0,0,-1.3),'g18',seg=48); s.cyl(.25,2.6,(0,0,-1.0),'gray',seg=28); return s,dict(az=-68,el=14,w=1000,pts=dict(m=[0,-.5,3.5]))
F={f.__name__:f for f in(racks,chip,wafer,euv,power,coins,ships,tanks,stack,columns,office,cloudco,bank,site,gaswell,plant,datacenter,implant,depths,speech,bits,channels,people,brain,robothand,monitor,pins,threads,duracut,twodev,price,note,voice)}
OUT=Path(__file__).resolve().parents[2]/'library'/'models'; TMP=Path(tempfile.gettempdir())/'ecom_model3d'; LOCK=threading.Lock()
def go(n):
    s,c=F[n](); TMP.mkdir(exist_ok=True); c.setdefault('hpx',800); (TMP/(n+'.sculta')).write_text("\n".join(s.L),'utf-8'); (TMP/(n+'.cam.json')).write_text(json.dumps(c),'utf-8')
    r=subprocess.run(['sculta','eval','--scene','--no-strict','--out',n+'.glb',n+'.sculta'],cwd=TMP,capture_output=True,text=True,encoding='utf-8',errors='replace'); e=[l for l in (r.stdout+r.stderr).splitlines() if 'ERR' in l]
    if e: return n+' '+e[0][:300]
    r=subprocess.run(['node',str(Path(__file__).with_name('clay.mjs')),n+'.glb',n+'.webp',n+'.cam.json'],cwd=TMP,capture_output=True,text=True,encoding='utf-8')
    if r.returncode: return n+' '+r.stderr[-300:]
    shutil.copy(TMP/(n+'.webp'),OUT); J=OUT/'models.json'
    with LOCK: M=json.loads(J.read_text('utf-8')); j=json.loads((TMP/(n+'.json')).read_text('utf-8')); M[n]={"desc":M.get(n,{}).get("desc",""),"view":"front" if c.get("az")==-90 else "angle",**j,"sha256":hashlib.sha256((OUT/(n+".webp")).read_bytes()).hexdigest()}; J.write_text(json.dumps(M,ensure_ascii=False,indent=1),'utf-8',newline='\n')
    return n+' ok'
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex:   # 셋씩 함께 그림
        for m in ex.map(go,sys.argv[1:]): print(m,flush=True)
