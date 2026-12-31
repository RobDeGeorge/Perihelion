import json,sys,subprocess
sys.path.insert(0,'/tmp/claude-0/s/857960279667/scratchpad/lead'); sys.path.insert(0,'.')
from rays import ray
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/857960279667/scratchpad/ext/'; HULL,WHITE,DK='#c9c7bf','#f2f2ee','#77797c'; it=[]
B=lambda a,b,c:it.append(dict(b=[a,b],c=c)); L=lambda p,q,w,h,c:it.append(dict(l=[p,q,w,h],c=c)); low=lambda x,y:ray(x,y)[0]
# banks: 12 strips of 7 m, wider by 18 m each side
for z in (35.6,-35.6):
    s=1 if z>0 else -1
    for i in range(12):
        y=-176+i*7.275
        for k in (1,-1): B((min(k*45,k*63),y+.1,z-.12),(max(k*45,k*63),y+7.1,z+.12),WHITE)
    for k in (1,-1):
        for i in range(0,13,3): B((min(k*45,k*62.6),-176+i*7.275-.15,z-s*.75-.3),(max(k*45,k*62.6),-176+i*7.275+.15,z-s*.75+.3),DK)
# belly field
for k in (1,-1):
    for i in range(8):
        y0=-263.8+i*8; y1=y0+7.7; X0,X1=sorted((k*14,k*45)); z=lambda x,y:low(x,y)-.5
        q=[low(k*x,y) for x in (15,22,30,38,44) for y in (y0,(y0+y1)/2,y1)]; zz0=min(q[0::3])-1.6; zz1=min(q[2::3])-1.6; d=max(0,max((zz0+zz1)/2-m for m in q[1::3])+.5); zz0-=d; zz1-=d
        it.append(dict(p=[(X0,y0,zz0),(X1,y0,zz0),(X1,y1,zz1),(X0,y1,zz1)],c=WHITE))
Y=-382.4; W,H=3.6,1.2
for s in (1,-1):
    L([s*37.2,-384.2,63.1+H/2],[s*30.2,-384.2,63.1+H/2],7.2,H,HULL); L([s*30.5,Y,63.1],[s*23.7,Y,84.55],W,H,HULL); L([s*24.0,Y,84.+H/2],[s*3.5,Y,84.+H/2],W,H,HULL)
for s in (1,-1):
    for y in (-376,-312): it.append(dict(d=[[s*47,y,low(s*47,y)-.95],.65],c='#b9b6ad')); it.append(dict(d=[[s*47,y,low(s*47,y)-.8],.8],c='#55585c'))
    for y in (-375,-312): z=low(s*42,y)-.9; B((s*42-1.1,y-1.1,z-.12),(s*42+1.1,y+1.1,z+.1),'#55585c'); B((s*42-.95,y-.95,z-.2),(s*42+.95,y+.95,z),'#b9b6ad')
    for x in (66,76):
        ys=list(range(128,300,6)); P=[(s*x,y,min(q for q in ray(s*x,y))-.75) for y in ys if ray(s*x,y)]
        for a,b in zip(P,P[1:]): L(a,b,.6,.35,HULL)
import numpy as np
V=[('top',[230,-560,260],[0,-270,45],44,None,'Rear radiators over and under the spine: 18 m wider on each side',[((56,-132,36),'new, 12 panels',(60,-170)),((26.5,-382.4,75),'channel',(150,90))]),
('side',[92,-450,112],[16,-386,74],40,None,'Channel for the sodium pipes, one on each side',[((27.5,-382.4,73),'new, 3.6 m wide,\n1.2 m high',(170,130))]),
('bel',[60,-335,-165],[8,-232,-46],40,[.6,-.5,-.6],'Radiator panels flat on the belly, in front of the oxygen tanks',[((32,-236,-48.5),'new, 31 x 64 m\non each side',(300,-170))]),
('cov',[64,-400,-90],[45,-376,-57],40,[.6,-.5,-.6],'Openings in the belly, shut in normal times, four of each',[((47,-376,-57.2),'round, 1.3 m: pressure relief\nof the cistern',(170,150)),((42,-375,-57.4),'square, 1.9 m: pressure relief\nof the reactor hall',(-180,-170))]),
('bow',[140,205,-95],[66,215,-28],50,[.6,-.5,-.6],'Shield over the fuel cell pipes under the bow hull',[((66,205,-29.6),'new, 0.6 m wide',(-200,170)),((76,215,-25.5),'',(0,0))])]
j=[]
for n,e,a,f,sun,*_ in V:
    for t,q in (('0',[]),('1',it)): d=dict(out=f'{S}{n}{t}.png',eye=e,at=a,fov=f,items=q,w=1500,h=950); d.update({'sun':sun or [-.6,.8,.7]}); j.append(d)
json.dump(j,open(S+'j3.json','w')); print(subprocess.run(['node',S+'shot.cjs',S+'j3.json'],capture_output=True,text=True).stdout[:60])
F=lambda s,b=1:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
def proj(p,e,a,f):
    p,e,a=(np.array(q,float) for q in (p,e,a)); w=a-e; w/=np.linalg.norm(w); r=np.cross(w,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,w); d=p-e; k=475/np.tan(np.radians(f)/2)/(d@w); return 750+(d@r)*k,475-(d@u)*k
RH=1030; c=Image.new('RGB',(3040,110+len(V)*RH),'#0b1018'); g=ImageDraw.Draw(c); g.text((20,28),'TODAY',fill='#dfe6ee',font=F(48)); g.text((1560,28),'PROPOSED',fill='#ffc04d',font=F(48))
for r,(n,e,a,f,_,ti,lab) in enumerate(V):
    y0=110+r*RH; g.text((20,y0),f'{r+1}  {ti}',fill='#dfe6ee',font=F(34))
    for k in (0,1): c.paste(Image.open(f'{S}{n}{k}.png'),(k*1540,y0+56))
    for p,tx,(dx,dy) in lab:
        if not tx: continue
        x,y=proj(p,e,a,f); x+=1540; y+=y0+56; X,Y_=x+dx,y+dy; b=g.multiline_textbbox((X,Y_),tx,font=F(30),anchor='mm',align='center'); g.line([(x,y),(X,Y_)],fill='#ffc04d',width=5); g.ellipse([x-9,y-9,x+9,y+9],fill='#ffc04d'); g.rounded_rectangle([b[0]-14,b[1]-12,b[2]+14,b[3]+14],10,fill='#0b1018',outline='#ffc04d',width=3); g.multiline_text((X,Y_),tx,font=F(30),fill='#ffffff',anchor='mm',align='center')
c.save(S+'all.png'); c.resize((1520,c.height//2)).save(S+'alls.png')
