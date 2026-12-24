import cv2,json,numpy as np,subprocess,sys,math
cv2.setNumThreads(2)
W,H=1080,1920;meta=json.load(open('meta.json'))
def rgba(n):
    a=cv2.imread(n+'.png',-1);y=np.where(a[...,3].any(1))[0];y0,y1=y[0],y[-1]+1
    return a[y0:y1,:,:3],a[y0:y1,:,3],y0
bg=cv2.imread('bg.png')[:,:,:3];dark=cv2.imread('dark.png')[:,:,:3]
A={n:rgba(n) for n in 'h1 h2 c_obj c_pay c_exp c_left c_quote c_pdf end1 end2'.split()}
def over(im,n,op,dy=0):
    if op<=0: return
    c,a,y=A[n];y=int(y+dy);h=min(len(c),H-y);r=im[y:y+h]
    m=cv2.cvtColor(cv2.convertScaleAbs(a[:h],alpha=op),cv2.COLOR_GRAY2BGR)
    r[:]=cv2.add(cv2.multiply(c[:h],m,scale=1/255),cv2.multiply(r,255-m,scale=1/255))
e=lambda x:1-(1-min(1,max(0,x)))**3
io=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
# phone: body with rounded corners, screen 720 wide
SW,SH=720,1403;B=16;PW,PH=SW+2*B,SH+2*B;PX=(W-PW)//2;PY=410
def rr(w,h,r):
    m=np.zeros((h*2,w*2),np.uint8);r*=2;w*=2;h*=2
    cv2.rectangle(m,(r,0),(w-r,h),255,-1);cv2.rectangle(m,(0,r),(w,h-r),255,-1)
    for x in(r,w-r-1):
        for y in(r,h-r-1):cv2.circle(m,(x,y),r,255,-1)
    return cv2.resize(m,(w//2,h//2),interpolation=cv2.INTER_AREA)
body=rr(PW,PH,74);scr=cv2.cvtColor(rr(SW,SH,58),cv2.COLOR_GRAY2BGR)
sh=np.zeros((H,W),np.uint8);sh[PY+26:PY+26+PH,PX:PX+PW]=body[:H-PY-26]
s=cv2.GaussianBlur(cv2.resize(sh,(W//4,H//4)),(0,0),11);sh=cv2.cvtColor(cv2.resize(s,(W,H)),cv2.COLOR_GRAY2BGR)
base=cv2.multiply(bg,255-cv2.convertScaleAbs(sh,alpha=.3),scale=1/255)
bm=cv2.cvtColor(body,cv2.COLOR_GRAY2BGR);r=base[PY:PY+PH,PX:PX+PW];r[:]=cv2.add(cv2.multiply(np.full_like(r,(34,30,28)),bm,scale=1/255),cv2.multiply(r,255-bm,scale=1/255))
pdf=cv2.imread('off-1.png')
pw=860;pdf=pdf[:int(pdf.shape[0]*.80)];pdf=cv2.resize(pdf,(pw,int(pdf.shape[0]*pw/pdf.shape[1])),interpolation=cv2.INTER_AREA)
cache=[None,None]
def phone(i):
    im=base.copy();s=cv2.imread(f'f/{i:05d}.jpg');s=cv2.resize(s,(SW,SH),interpolation=cv2.INTER_AREA)
    t=meta[i]['t']
    if t:
        k=t[2];x,y=int(t[0]*SW/390),int(t[1]*SH/760);o=s.copy()
        cv2.circle(o,(x,y),int(30+22*e(k/17)),(26,111,217),-1,cv2.LINE_AA);al=.55*(1-max(0,k-8)/10);s=cv2.addWeighted(o,al,s,1-al,0)
    q=im[PY+B:PY+B+SH,PX+B:PX+B+SW];q[:]=cv2.add(cv2.multiply(s,scr,scale=1/255),cv2.multiply(q,255-scr,scale=1/255));return im
def zoom(im,z,fy):
    if z<=1.001:return im
    M=np.float32([[z,0,W/2*(1-z)],[0,z,fy*(1-z)]]);o=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR);return o
# timeline
tl=[]
hook=135;end=140
idx={}
for i,m in enumerate(meta):idx.setdefault(m['s'],[]).append(i)
def body_frame(i):
    sc=meta[i]['s'];L=idx[sc];k=i-L[0];n=len(L);im=phone(i)
    z=1.2
    if sc=='obj': z=1+.2*io((k-105)/30)
    if sc=='quote': z=1.2-.2*io(k/20)
    if z>1.001:
        im=zoom(im,z,PY-6);im[:PY-30]=base[:PY-30]
    over(im,'c_'+sc,min(e(k/9),1 if sc=='quote' else io((n-k)/6)),22*(1-e(k/9)));return im
total=len(meta);PD=150
def frame(t):
    if t<hook:
        im=dark.copy();over(im,'h1',e((t-3)/12),30*(1-e((t-3)/12)));over(im,'h2',e((t-50)/12),30*(1-e((t-50)/12)))
        if t>hook-10:im=cv2.addWeighted(im,1-(t-hook+10)/10,body_frame(0)if 0 else phone(0),(t-hook+10)/10,0)
        return im
    t-=hook
    if t<total:return body_frame(t)
    t-=total
    if t<PD:
        im=phone(total-1);a=e(t/16);im=cv2.convertScaleAbs(im,alpha=1);
        d=im[PY:PY+PH,PX:PX+PW];d[:]=cv2.multiply(d,255-cv2.convertScaleAbs(bm,alpha=.5*a),scale=1/255)
        over(im,'c_quote',1-io(t/6));over(im,'c_pdf',e((t-4)/10),20*(1-e((t-4)/10)))
        y=int(H+20-(H+20-500)*a);h=min(len(pdf),H-y)
        if h>0:
            x=(W-pw)//2;cv2.rectangle(im,(x-1,y-1),(x+pw,min(H,y+h)),(190,185,180),1);im[y:y+h,x:x+pw]=pdf[:h]
        if t>PD-10:im=cv2.addWeighted(im,1-(t-PD+10)/10,dark,(t-PD+10)/10,0)
        return im
    t-=PD;im=dark.copy();over(im,'end1',e(t/12),30*(1-e(t/12)));over(im,'end2',e((t-18)/12),30*(1-e((t-18)/12)));return im
N=hook+total+PD+end
if len(sys.argv)>1:
    k=[60]+[hook+idx[s][int(len(idx[s])*f)] for s,f in(('obj',.7),('pay',.95),('exp',.45),('left',.9),('quote',.5))]+[hook+total+45,N-10]
    im=[cv2.resize(frame(x),(480,853),interpolation=cv2.INTER_AREA) for x in k];cv2.imwrite('prev.jpg',np.vstack([np.hstack(im[:4]),np.hstack(im[4:])]));print(N/30)
else:
    p=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -f lavfi -i anullsrc=r=44100:cl=stereo -shortest -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -movflags +faststart tmp.mp4'.split(),stdin=subprocess.PIPE)
    for t in range(N):p.stdin.write(cv2.cvtColor(frame(t),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close();print(p.wait(),N/30)
