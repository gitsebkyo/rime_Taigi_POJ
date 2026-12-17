import re,sys,json,cmudict
sys.path.insert(0,'/mnt/project-files/output/poj_translit_v6')
import poj_translit as P
d=cmudict.dict()
rows=[l.split('\t') for l in open('/mnt/project-files/output/taigi_eng_cmu_v5/taigi_eng_cmu.dict.yaml',encoding='utf8').read().split('...\n',1)[1].splitlines() if l.count('\t')==2]
W=set(r[1] for r in rows)
st=lambda ph:[re.sub(r'\d','',p) for p in ph]
def forms(b):
    o=[b+'s',b+'ed',b+'ing']
    if re.search(r'(s|x|z|ch|sh|o)$',b):o.append(b+'es')
    if b.endswith('e'):o+=[b+'d',b[:-1]+'ing']
    if b.endswith('y'):o+=[b[:-1]+'ies',b[:-1]+'ied']
    if len(b)>2:o+=[b+b[-1]+'ing',b+b[-1]+'ed']
    return o
SUF=[['S'],['Z'],['IH','Z'],['AH','Z'],['T'],['D'],['IH','D'],['AH','D'],['IH','NG']]
def stem(v):
    for n in (2,1):
        if len(v)>n and st(v[-n:]) in SUF:return v[:-n]
def sim(a,b):
    return a is not None and len(a)==len(b) and all(x==y or (x[-1].isdigit() and y[-1].isdigit() and x[:-1]==y[:-1] and x[-1]==y[-1]) for x,y in zip(a,b))

RED={'AH0','ER0'}
def ok_swap(v0,v1):
    """只允許：音素數相同、子音全同、主重音母音相同（AA↔AO 除外）、
    其餘母音差異不可由完整母音變成弱化的 AH0/ER0"""
    if len(v0)!=len(v1):return False
    for x,y in zip(v0,v1):
        if x==y:continue
        if not(x[-1].isdigit() and y[-1].isdigit()):return False
        if x[-1]=='1' or y[-1]=='1':
            if not(x[-1]==y[-1]=='1' and {x[:-1],y[:-1]}=={'AA','AO'}):return False
        elif y in RED and x not in RED|{'IH0'}:return False
    return True
res={}
for _,b,_ in rows:
    if len(b)<4 or b not in d or len(d[b])!=2 or d[b][0]==d[b][1]:continue
    v0,v1=d[b]; n0=n1=0;fs=[]
    for f in forms(b):
        if f in W and f in d and f!=b:
            s=stem(d[f][0])      # 變化形實際輸出的讀音
            a,c=sim(v0,s) if s else False, sim(v1,s) if s else False
            if a and not c:n0+=1
            if c and not a:n1+=1;fs.append(f)
    if n1 and not n0 and ok_swap(v0,v1):res[b]=(v0,v1,fs)
print(len(res))
E_=P.English();E_.cmu()
new={k:[list(x) for x in v] for k,v in E_._cmu.items()}
for b,(v0,v1,fs) in res.items(): new[b]=[v1,v0]
E_._cmu=new
chg=[];out=[]
for poj,w,wt in rows:
    p=E_.convert(w)[1]
    if p!=poj:chg.append((w,poj,p))
    out.append((p,w,wt))
print('POJ changes',len(chg))
pass
head=open('/mnt/project-files/output/taigi_eng_cmu_v5/taigi_eng_cmu.dict.yaml',encoding='utf8').read().split('...\n',1)[0]
open('/mnt/project-files/output/taigi_eng_cmu_v6/taigi_eng_cmu.dict.yaml','w',encoding='utf8').write(head+'...\n\n'+''.join(f'{p}\t{w}\t{wt}\n' for p,w,wt in out))
pass
