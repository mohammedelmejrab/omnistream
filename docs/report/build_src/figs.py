import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
plt.rcParams.update({"font.family":"Times New Roman","font.size":10,"axes.spines.top":False,"axes.spines.right":False,
                     "axes.edgecolor":"#888","axes.labelcolor":"#222","xtick.color":"#333","ytick.color":"#333"})
C=["#2a78d6","#eb6834","#1baf7a","#eda100"]
ds=["MuSiQue","2Wiki","HotpotQA"]
def grouped(fname,title,series,ylabel):
    fig,ax=plt.subplots(figsize=(6.6,3.7),dpi=200)
    n=len(series); w=0.19; gap=0.012
    for i,(name,vals) in enumerate(series):
        xs=[d+(i-(n-1)/2)*w for d in range(3)]
        b=ax.bar(xs,vals,w-gap,color=C[i],label=name,zorder=3)
        for x,v in zip(xs,vals): ax.text(x,v+1,f"{v:.1f}",ha="center",va="bottom",fontsize=7,color="#222")
    ax.set_xticks(range(3)); ax.set_xticklabels(ds)
    ax.set_ylabel(ylabel); ax.set_ylim(0,104)
    ax.yaxis.grid(True,color="#e6e6e6",zorder=0); ax.set_title(title,fontsize=10.5,fontweight="bold")
    ax.legend(ncol=2,fontsize=8,frameon=False,loc="upper center",bbox_to_anchor=(0.5,-0.1))
    fig.tight_layout(); fig.savefig(fname); plt.close(fig)
grouped("fig_f1.png","QA F1 on the 200 test questions per dataset",
 [("Own retrieval (single-step)",[44.2,68.1,74.1]),("HippoRAG 1",[29.8,59.5,55.0]),
  ("Own retrieval + subagents (multi-step)",[49.0,82.7,79.8]),("IRCoT + HippoRAG 1",[33.3,62.7,59.2])],"F1 (%)")
grouped("fig_r5.png","Passage Recall@5 on the 200 test questions per dataset",
 [("Own retrieval (single-step)",[64.1,90.4,90.0]),("HippoRAG 1",[51.9,89.1,77.7]),
  ("IRCoT + own retrieval (multi-step)",[73.2,97.9,94.8]),("IRCoT + HippoRAG 1",[57.6,93.9,83.0])],"Recall@5 (%)")
# Gantt
rows=[("WP1 Streaming ingestion",[(1,3)],[(1,4)],[]),
      ("WP2 Routing and graph construction",[(1,7)],[(1,9)],[(10,11)]),
      ("WP3 Retrieval and answer generation",[(4,10)],[(3,9)],[]),
      ("WP4 Backend, API and UI",[(1,6),(9,12)],[(1,8)],[(10,12)]),
      ("WP5 Evaluation and testing",[(8,12)],[(6,9)],[(10,11)]),
      ("Final report, poster, demo, code freeze",[(11,12)],[(9,9)],[(10,12)])]
fig,ax=plt.subplots(figsize=(6.8,3.2),dpi=200)
for i,(name,plan,done,rem) in enumerate(rows):
    y=len(rows)-1-i
    for a,b in plan: ax.barh(y+0.2,b-a+1,left=a-0.5,height=0.3,color="#c9c9c4",zorder=3)
    for a,b in done: ax.barh(y-0.15,b-a+1,left=a-0.5,height=0.3,color=C[0],zorder=3)
    for a,b in rem: ax.barh(y-0.15,b-a+1,left=a-0.5,height=0.3,color="white",edgecolor=C[0],hatch="////",lw=0.8,zorder=3)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows][::-1],fontsize=8.5)
ax.set_xticks(range(1,13)); ax.set_xticklabels([f"W{i}" for i in range(1,13)],fontsize=8)
ax.set_xlim(0.5,12.5); ax.xaxis.grid(True,color="#ececec",zorder=0)
ax.axvline(9.5,color="#444",lw=1,ls="--",zorder=4); ax.text(9.55,len(rows)-0.45,"end of W9",fontsize=7.5,color="#333")
ax.legend(handles=[Patch(color="#c9c9c4",label="Planned"),Patch(color=C[0],label="Actual (completed)"),
                   Patch(facecolor="white",edgecolor=C[0],hatch="////",label="Remaining")],
          ncol=3,fontsize=8,frameon=False,loc="upper center",bbox_to_anchor=(0.45,-0.09))
ax.set_title("Planned vs. actual schedule (12-week semester)",fontsize=10.5,fontweight="bold")
fig.tight_layout(); fig.savefig("fig_gantt.png"); plt.close(fig)
