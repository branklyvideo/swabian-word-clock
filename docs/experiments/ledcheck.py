import re
G=[[("’S","SISCH"),("ISCH","SISCH"),("K",None),("DREI","DREI"),("MUA",None)],
[("VIERDL","VIERDL"),("O",None),("FENF","FENF"),("TP",None)],
[("ZEHN","ZEHN"),("Q",None),("ZWANZICH","ZWANZICH")],
[("NACH","NACH"),("VOR","VOR"),("HALBER","HALBER")],
[("OISE","H1"),("ZWOIE","H2"),("ELFE","H11")],
[("SIEBENE","H7"),("SEGGSE","H6")],
[("ZWELFE","H0"),("K",None),("DREIE","H3"),("X",None)],
[("VIERE","H4"),("RB",None),("FEMFE","H5"),("U",None)],
[("ACHDE","H8"),("TJ",None),("NEUNE","H9"),("O",None)],
[("Ö",None),("A","MSG"),("Q",None),("L","MSG"),("ZVK",None),("L","MSG"),("R",None),("E","MSG"),("J",None),("S","MSG"),("B",None)],
[("ZEHNE","H10"),("P",None),("G","MSG"),("Y",None),("U","MSG"),("X",None),("T","MSG"),("Ä",None),("E","MSG")],
[("TÖ",None),("M","MSG"),("WKÜ",None),("A","MSG"),("B",None),("M","MSG"),("RQJ",None),("A","MSG")]]
P=1000/60; total=0
for r,row in enumerate(G):
    cells=[]
    for t,k in row:
        for ch in re.findall("’?.",t): cells.append((ch,k))
    assert len(cells)==13,(r,len(cells))
    # chambers
    ch=[];s=0
    for i in range(1,14):
        if i==13 or cells[i][1]!=cells[s][1] or cells[s][1]=="MSG": ch.append((s,i,cells[s][1])); s=i
    singles=[c for c in ch if c[2] and c[1]-c[0]==1]
    best=None
    for par,s0 in (("even",12.5),("odd",12.5-P/2)):
        xs=[];x=s0
        while x<325: xs.append(x); x+=P
        ok=True; used=0; per={}
        for (a,b,k) in ch:
            if not k: continue
            x0,x1=a*25,b*25
            u=[x for x in xs if x0<x<x1 and min(x-x0,x1-x)>=4.6-1e-9]
            per[(a,k)]=len(u); used+=len(u)
            if not u: ok=False
        if ok and (best is None or used>best[1]): best=(par,used,len(xs),per)
    assert best,("row",r)
    total+=best[2]
    print(r,best[0],"leds",best[2],"used",best[1],"min/chamber",min(best[3].values()))
print("total grid leds",total)
