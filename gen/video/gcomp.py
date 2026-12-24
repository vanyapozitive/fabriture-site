import cv2,json,numpy as np,subprocess,sys,math
cv2.setNumThreads(2);id=sys.argv[1];D='g_'+id;W,H=1080,1920
J=json.load(open(D+'/meta.json'));M=J['meta'];NS=J['n'];T=len(M)
for i,m in enumerate(M):   # a mark and a tap end with the touch, never on the next screen
    if m['r'] and m['r'][5]>=0:
        if m['r'][5]==0:
            for k in range(1,8):
                q=M[i-k]['r']
                if q and q[5]<0:q[5]=7-k+1
                else:break
        m['r']=None
    if m['t'] and m['t'][2]>=11:m['t']=None
def rgba(n):
    a=cv2.imread(f'{D}/{n}.png',-1);y=np.where(a[...,3].any(1))[0];return a[y[0]:y[-1]+1,:,:3],a[y[0]:y[-1]+1,:,3],y[0]
A={n:rgba(n) for n in ['t1','t2','e1','e2']+[f's{i}' for i in range(NS)]}
cl=lambda x:min(1,max(0,x));e=lambda x:1-(1-cl(x))**3;io=lambda x:(lambda v:v*v*(3-2*v))(cl(x))
def back(x):x=cl(x)-1;return 1+2.1*x**3+1.1*x**2
def over(im,n,op,dy=0):
    if op<=0.004:return
    c,a,y=A[n];y=int(round(y+dy));y0=max(0,y);h=min(y+len(c),H)
    if h<=y0:return
    c=c[y0-y:h-y];a=a[y0-y:h-y];r=im[y0:h];m=cv2.cvtColor(cv2.convertScaleAbs(a,alpha=op),cv2.COLOR_GRAY2BGR)
    r[:]=cv2.add(cv2.multiply(c,m,scale=1/255),cv2.multiply(r,255-m,scale=1/255))
# background with two soft drifting spots
def spot(col,r,s=8):
    m=np.zeros((H//s,W//s),np.float32)
    return m
yy,xx=np.mgrid[0:H//8,0:W//8].astype(np.float32)*8
NZ=np.random.default_rng(1).uniform(0,1,(H,W,1)).astype(np.float32).repeat(3,2)
def bgf(t):
    b=np.full((H//8,W//8,3),(230,239,246),np.float32)
    for (cx,cy,r,col,k,ph) in ((200,420,620,(196,217,240),.75,0),(930,1500,760,(176,208,238),.6,2),(880,240,420,(236,246,252),.8,4)):
        x=cx+70*math.sin(t/70+ph);y=cy+60*math.cos(t/85+ph);g=np.exp(-((xx-x)**2+(yy-y)**2)/(2*(r*.45)**2))[...,None]*k;b=b*(1-g)+np.array(col,np.float32)*g
    return (cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)+NZ).astype(np.uint8)
dark=np.full((H,W,3),(68,90,111),np.uint8)
# phone sprite
SW,SH=720,1403;B=15;PAD=125;PW,PH=SW+2*B,SH+2*B;QW,QH=PW+2*PAD,PH+2*PAD
def rr(w,h,r,s=3):
    m=np.zeros((h*s,w*s),np.uint8);r*=s;w*=s;h*=s;cv2.rectangle(m,(r,0),(w-r-1,h-1),255,-1);cv2.rectangle(m,(0,r),(w-1,h-r-1),255,-1)
    for x in(r,w-r-1):
        for y in(r,h-r-1):cv2.circle(m,(x,y),r,255,-1)
    return cv2.resize(m,(w//s,h//s),interpolation=cv2.INTER_AREA)
al=np.zeros((QH,QW),np.uint8);al[PAD:PAD+PH,PAD:PAD+PW]=rr(PW,PH,74)
sh=np.roll(al,24,0);sh=cv2.resize(cv2.GaussianBlur(cv2.resize(sh,(QW//4,QH//4)),(0,0),9),(QW,QH));sh=cv2.convertScaleAbs(sh,alpha=.33)
tot=cv2.max(al,sh);spr0=np.zeros((QH,QW,3),np.uint8);m3=cv2.cvtColor(al,cv2.COLOR_GRAY2BGR);spr0=cv2.multiply(np.full_like(spr0,(38,34,32)),m3,scale=1/255)
scr=cv2.cvtColor(rr(SW,SH,60),cv2.COLOR_GRAY2BGR);PY=440
OR=(26,111,217)
def screen(i):
    s=cv2.resize(cv2.imread(f'{D}/{i:05d}.jpg'),(SW,SH),interpolation=cv2.INTER_AREA);t=M[i]['t']
    if t:
        k=t[2];o=s.copy();cv2.circle(o,(int(t[0]*SW/390),int(t[1]*SH/760)),int(26+26*e(k/10)),OR,-1,cv2.LINE_AA);a=.6*(1-max(0,k-6)/6);s=cv2.addWeighted(o,a,s,1-a,0)
    sp=spr0.copy();q=sp[PAD+B:PAD+B+SH,PAD+B:PAD+B+SW];q[:]=cv2.add(cv2.multiply(s,scr,scale=1/255),cv2.multiply(q,255-scr,scale=1/255));return sp
def hand(b,seed=0):  # wobbly rounded box, drawn a bit past its start
    x,y,w,h=b;r=min(h/2,w/2,46);P=[]
    seg=[(x+r,y,x+w-r,y),(x+w-r,y+r,-90),(x+w,y+r,x+w,y+h-r),(x+w-r,y+h-r,0),(x+w-r,y+h,x+r,y+h),(x+r,y+h-r,90),(x,y+h-r,x,y+r),(x+r,y+r,180)]
    for s in seg:
        if len(s)==4:P+=[(s[0]+(s[2]-s[0])*k/14,s[1]+(s[3]-s[1])*k/14) for k in range(14)]
        else:P+=[(s[0]+r*math.cos(math.radians(s[2]+90*k/8)),s[1]+r*math.sin(math.radians(s[2]+90*k/8))) for k in range(8)]
    n=len(P);P=[(P[k%n][0]+3.2*math.sin(k*.21+1)-(7 if k>=n else 0)*(k-n)/10,P[k%n][1]+3.2*math.cos(k*.17)-(9 if k>=n else 0)*(k-n)/10) for k in range(n+10)]
    return np.array(P,np.float32)
def stroke(im,P,f,th,col,op=1):
    k=max(2,int(len(P)*cl(f)));q=im if op>=1 else im.copy();cv2.polylines(q,[np.round(P[:k]*16).astype(np.int32)],False,col,th,cv2.LINE_AA,4)
    if op<1:cv2.addWeighted(q,op,im,1-op,0,im)
# smooth camera
zz=[];z=M[0]['z']
for m in M:z+=(m['z']-z)*.11;zz.append(z)
def phone(im,i,dy=0,z=None):
    z=z or zz[i];X=np.float32([[z,0,W/2-z*QW/2],[0,z,PY-z*PAD+dy]]);a=cv2.warpAffine(tot,X,(W,H));p=cv2.warpAffine(screen(i),X,(W,H));o=cv2.cvtColor(a,cv2.COLOR_GRAY2BGR)
    im=cv2.add(p,cv2.multiply(im,255-o,scale=1/255));r=M[i]['r']
    if r:
        S=SW/390*z;ox=W/2-z*QW/2+z*(PAD+B);oy=PY+z*B+dy;P=hand((ox+r[0]*S,oy+r[1]*S,r[2]*S,r[3]*S));stroke(im,P,io(r[4]/16),8,OR,1 if r[5]<0 else 1-r[5]/8)
    return im
first={}
for i,m in enumerate(M):first.setdefault(m['st'],i)
def dots(im,s,k,op):
    w=[20]*NS;pos=0;g=16;u=e(k/10);W2=[20+44*(u if j==s else (1-u if j==s-1 else 0)) for j in range(NS)];x=W/2-(sum(W2)+g*(NS-1))/2;o=im.copy()
    for j in range(NS):
        c=OR if j==s or j<s else (190,206,220);cv2.line(o,(int((x+7)*16),118*16),(int((x+W2[j]-7)*16),118*16),c,14,cv2.LINE_AA,4);x+=W2[j]+g
    cv2.addWeighted(o,op,im,1-op,0,im)
UL=np.array([(300+480*t,1090+10*math.sin(t*5)-14*t) for t in np.linspace(0,1,40)]+[(780-360*t,1082+22*t+4*math.sin(t*6)) for t in np.linspace(0,1,30)],np.float32)
I=74;E=108;N=I+T+E
def frame(t):
    if t<I+T:
        im=bgf(t)
        if t<I:
            out=io((t-52)/14);over(im,'t1',e((t-2)/12)*(1-out),24*(1-e((t-2)/12))-90*out);over(im,'t2',e((t-7)/14)*(1-out),40*(1-e((t-7)/14))-90*out)
            if t>20 and out<1:stroke(im,UL-np.float32([0,90*out]),io((t-20)/18),9,OR,1-out)
            if t>50:im=phone(im,0,1500*(1-back((t-50)/24)),1)
            return im
        i=t-I;s=M[i]['st'];k=i-first[s];im=phone(im,i)
        if zz[i]>1.02:pass
        if s>0 and k<8:over(im,f's{s-1}',1-io(k/7),-46*io(k/8))
        q=k if s==0 else k-5;over(im,f's{s}',e(q/11),46*(1-e(q/11)));dots(im,s,k,1 if s else e(k/10))
        if i>T-10:im=wipe(im,(i-T+10)/10*.0)
        return im
    k=t-I-T;im=frame_last.copy() if k<14 else dark.copy()
    if k<14:cv2.circle(im,(W//2,H//2),int(1150*io(k/13)),(68,90,111),-1,cv2.LINE_AA)
    th=np.linspace(-100,265,60);C=np.array([(540+120*math.cos(math.radians(a)),700+120*math.sin(math.radians(a))) for a in th],np.float32);V=np.array([(488+40*u,704+42*u) for u in np.linspace(0,1,10)]+[(528+72*u,746-96*u) for u in np.linspace(0,1,16)],np.float32)
    if k>12:stroke(im,C,io((k-12)/16),12,OR)
    if k>26:stroke(im,V,io((k-26)/9),16,(255,255,255))
    over(im,'e1',e((k-30)/12),34*(1-e((k-30)/12)));over(im,'e2',e((k-42)/12),30*(1-e((k-42)/12)));return im
wipe=lambda im,a:im
frame_last=None;frame_last=frame(I+T-1)
if len(sys.argv)>2:
    ks=[45,60]+[I+min(T-1,first[s]+34) for s in range(NS)]+[I+T-4,N-5];im=[cv2.resize(frame(x),(400,711),interpolation=cv2.INTER_AREA) for x in ks]
    while len(im)%6:im.append(np.zeros_like(im[0]))
    cv2.imwrite('gp.jpg',np.vstack([np.hstack(im[r:r+6]) for r in range(0,len(im),6)]));print(N/30)
else:
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -f lavfi -i anullsrc=r=44100:cl=stereo -shortest -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -movflags +faststart {D}/tmp.mp4'.split(),stdin=subprocess.PIPE)
    for t in range(N):p.stdin.write(cv2.cvtColor(frame(t),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close();print(p.wait(),N/30)
