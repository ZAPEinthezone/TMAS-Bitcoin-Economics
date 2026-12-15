"""Python 3.9+，標準函式庫。以分為時間單位，金額單位為 0.01 BTC。"""
import json,random,itertools
from pathlib import Path
P=Path(__file__).resolve().parent
def generate(seed):
    r=random.Random(seed)
    data=[]
    # 每批500窗。類別、標籤、窗數、總額區間、經過時間區間
    for split in ['校準','測試']:
        group=[]
        for kind,y,count,lo,hi,t0,t1 in [
          ('異常分流',1,40,30,320,4,40),('異常循環',1,10,20,260,5,50),
          ('企業調度',0,55,15,260,10,59),('一般付款',0,335,2,115,3,58),
          ('錢包整理',0,60,5,200,6,55)]:
            for _ in range(count):
                a,b,c,d,e,f,*other=r.sample(range(1,501),26)
                total=r.randint(lo,hi)
                t=r.randint(t0,t1)
                u=total*r.randint(30,70)//100
                v=total-u
                if kind in ('異常分流','企業調度'):
                    edges=[[0,a,b,u],[1,a,c,v],[t//2,b,d,u],[t//2,c,e,v],[t-1,d,f,u],[t,e,f,v]]
                elif kind in ('異常循環','錢包整理'):
                    edges=[[0,a,b,total],[t//2,b,c,total],[t,c,a,total]]
                else:
                    edges=[[0,a,b,total]]
                while len(edges)<10:
                    edges.append([r.randrange(60),other.pop(),other.pop(),r.randint(1,65)])
                group.append(dict(split=split,truth=y,kind=kind,edges=sorted(edges)))
        r.shuffle(group)
        data.extend(group)
    for i,w in enumerate(data):w['id']=i+1
    return data
def features(edges):
    # 搜尋按時間遞增、支線金額守恆的三跳路徑，再檢查同起訖與中間節點相異。
    paths=[]
    for x,y,z in itertools.combinations(edges,3):
        if x[0]<y[0]<z[0] and x[2]==y[1] and y[2]==z[1] and x[3]==y[3]==z[3]:
            paths.append((x,y,z))
    for (x,y,z),(i,j,k) in itertools.combinations(paths,2):
        if x[1]==i[1] and z[2]==k[2] and len({x[1],x[2],y[2],i[2],j[2],z[2]})==6:
            return x[3]+i[3],max(z[0],k[0])-min(x[0],i[0]),[x,y,z,i,j,k]
    return 0,0,[]
def evaluate(data):
    for w in data:
        w['amount'],w['minutes'],w['path']=features(w['edges'])
        w['peak']=max(x[3] for x in w['edges'])
    return data
def metrics(d,method,threshold=100,limit=30):
    def flag(w):
        if method=='金額':return w['peak']>=threshold
        if method=='結構':return bool(w['path'])
        return bool(w['path']) and w['amount']>=threshold and w['minutes']<=limit
    tp,fp,fn,tn=[sum((flag(w),w['truth'])==pair for w in d) for pair in [(True,1),(True,0),(False,1),(False,0)]]
    return [tp,fp,fn,tn,fp*500+fn*10000]
if __name__=='__main__':
    d=evaluate(generate(20261215))
    assert len(d)==1000 and sum(len(w['edges']) for w in d)==10000 and len({a for w in d for e in w['edges'] for a in e[1:3]})==500
    cal,test=d[:500],d[500:]
    grid=[(a,t) for a in (25,50,100,150,200) for t in (10,20,30,45,60)]
    best=min(grid,key=lambda g:metrics(cal,'綜合',*g)[-1])
    results={s:{m:metrics(part,m) for m in ('金額','結構','綜合')} for s,part in [('校準',cal),('測試',test)]}
    for name,part in [('校準',cal),('測試',test)]:results[name]['選定']=metrics(part,'綜合',*best)
    print(best,results)
    print([(a,metrics(test,'綜合',a,30)) for a in (25,50,100,150,200)])
    print([(w['id'],w['kind'],w['path']) for w in test if w['amount']>=100 and w['minutes']<=30][:3])
    (P/'data.json').write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
    (P/'results.json').write_text(json.dumps(dict(best=best,results=results,grid=[[a,t,*metrics(cal,'綜合',a,t)] for a,t in grid]),ensure_ascii=False,indent=2),encoding='utf8')
    if (P/'template.html').exists():
        (P/'展示.html').write_text((P/'template.html').read_text(encoding='utf8').replace('DATA_HERE',json.dumps(test,ensure_ascii=False)).replace('GRID_HERE',json.dumps([[a,t,*metrics(cal,'綜合',a,t)] for a,t in grid])),encoding='utf8')
