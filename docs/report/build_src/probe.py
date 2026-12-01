import re, hocine
d=hocine.load(); ab,s12,s34=hocine.segments(d)
keys=["etc..","Hippo RAG","on F1","HippoRAG's","agents loop","sits in","Where Instead","ten or 5","Time causes","Another issue","This turns","Graphs also let","Table 1 explains","this kind of questions","cost stay","the boundaries","We inspire","limiting what","in Table 2","beating HippoRAG","HippoRAG [1]","HippoRAG 2","Workstation","18 Sep","27 development","three points","met most","developed their part","Dates","Oct","Nov","Elmejrab Matin","1,414","1,392","other 22","first interface pages","first version of the ingestion","OmniStream RAG","LlamaIndex pipeline"]
for seg,name in ((ab,"AB"),(s12,"S12"),(s34,"S34")):
    for t in re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>",seg):
        for k in keys:
            if k in t: print(name,"|",k,"|",t[:300]); break
