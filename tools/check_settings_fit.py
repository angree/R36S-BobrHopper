import re,struct
def load(p):
    d=open(p,'rb').read(); n=struct.unpack('<H',d[12:14])[0]; g={}
    for i in range(n):
        cp,x,y,w,h,xo,yo,adv=struct.unpack('<HHHHHhhH',d[14+16*i:30+16*i]); g[cp]=adv
    return g
fonts={'18px (PC, R36S, Amiga 640)':(load('data/fonts/retro_18.fnt'),448),'9px (SF2000, Amiga 320)':(load('data_sf2000/fonts/retro_9.fnt'),224)}
s=open('src/ui/lang.cpp',encoding='utf-8').read()
body=re.search(r'enum Str \{(.*?)\};',open('src/ui/lang.h',encoding='utf-8').read(),re.S).group(1)
body='\n'.join(l.split('//')[0] for l in body.split('\n'))
names=[n.strip() for n in body.replace('\n',' ').split(',') if n.strip()]; names=names[:names.index('Count')]
rows=[re.findall(r'"((?:[^"\\]|\\.)*)"',l) for l in re.findall(r'^    \{(".*")\},$',s[s.index('kText'):],re.M)]
T=dict(zip(names,rows))
langs=re.findall(r'"([^"]+)"',re.search(r'names\[lang::kLanguages\] = \{(.*?)\};',open('src/ui/screens.cpp',encoding='utf-8').read(),re.S).group(1))
chars=['BRENT VATNE','AVOCODER','WHEELER','PALMER','JUWAN']
pairs=[('Players',['TwoPlayers','OnePlayer','AskOnStart']),('ControlP1','PADS'),('ControlP2','PADS'),('Respawn',['On','Off']),
       ('Sounds',['10']),('Music',['10']),('View',['Normal','Wide']),('Language','LANG'),('Character',['CharBeaver','CharChicken','CharBacon']+chars),
       ('Shadows',['Full','Simple','Off']),('FpsCounter',['On','Off']),('NightMode',['Off','4200 K']),('ScreenShape',['ShapeFull','ShapeNarrow','ShapePhone'])]
code=['EN','PL','ES','LA','IT','DE','FR','PT','NL','TR','ID','SV','CS','FIL','FI','HU','SW']
for fname,(g,avail) in fonts.items():
    W=lambda t:sum(g.get(ord(c.upper()),g.get(ord(c),0)) for c in t)
    gap=avail//28  # one space-ish
    bad=[]
    for i,c in enumerate(code):
        for lab,vals in pairs:
            if vals=='PADS': v=['ARROWS','WSAD','PAD 1','PAD 2','PAD LEFT','PAD RIGHT']
            elif vals=='LANG': v=langs
            else: v=[T[x][i] if x in T else x for x in vals]
            vv=max(v,key=W); need=W(T[lab][i])+W(vv)
            if need+gap>avail: bad.append((need,c,T[lab][i],vv))
    print(fname,'avail',avail,'gap',gap)
    for b in sorted(bad,reverse=True): print('  ',b)
