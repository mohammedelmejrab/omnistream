import re, hocine
d=hocine.load(); ab,s12,s34=hocine.segments(d)
for k in ["three points","LlamaIndex pipeline","on F1","HippoRAG's","Hocine Ferhat</w:t>","Dates</w:t>","Hidden reasoning by the new model"]:
    for seg in (ab,s12,s34):
        i=seg.find(k)
        if i>=0: print("==",k); print(seg[max(0,i-300):i+500]); break
