#!/usr/bin/env python3
"""Plot only audited paired values, keeping each recreation visible."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from analyze import analyze, ROOT

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'pdf.fonttype':42,
                     'svg.fonttype':'none','svg.hashsalt':'p34-r2-observation'})
data=analyze()
out=ROOT/'figures';out.mkdir(exist_ok=True)
fig,axes=plt.subplots(1,2,figsize=(6.15,3.35),sharey=True,layout='constrained')
names=['Containerlab','KNE','netlab','Clabernetes']
for i,(flow,name) in enumerate(zip(['clab','kne','netlab','c9s'],names)):
    row=data['flows'][flow]
    for pair in row['pairs']:
        y=i+(pair['block']-5.5)*.045
        axes[0].plot([pair['batch'],pair['separate']],[y,y],color='#adb6bf',lw=.7,zorder=1)
        axes[0].scatter(pair['separate'],y,s=15,marker='o',facecolor='white',edgecolor='#184e6b',lw=.8,zorder=3)
        axes[0].scatter(pair['batch'],y,s=17,marker='x',color='#303030',lw=.8,zorder=4)
        axes[1].scatter(pair['delta'],y,s=20,marker='o' if pair['first']=='separate' else '^',
                        facecolor='white' if pair['first']=='separate' else '#555555',edgecolor='#303030',lw=.7)
    axes[1].plot([row['delta_ms']['median']]*2,[i-.33,i+.33],color='#184e6b',lw=1.6)
axes[0].set_yticks(range(4),names)
axes[0].invert_yaxis()
axes[0].set_xlabel('Duração de observação (ms)')
axes[1].set_xlabel('Separado − agrupado (ms)')
axes[0].set_title('(a) Dois modos por recriação',fontsize=9)
axes[1].set_title('(b) Diferença dentro de cada par',fontsize=9)
axes[1].axvline(0,color='#555555',lw=.6,ls='--')
for ax in axes:
    ax.grid(axis='x',color='#dddddd',lw=.5)
    ax.spines[['top','right']].set_visible(False)
    ax.set_axisbelow(True)
axes[0].legend(handles=[Line2D([],[],marker='o',color='none',markeredgecolor='#184e6b',markerfacecolor='white',label='Separado'),
                       Line2D([],[],marker='x',color='#303030',ls='',label='Agrupado')],fontsize=8,loc='upper center',bbox_to_anchor=(.5,-.19),ncol=2,frameon=False)
axes[1].legend(handles=[Line2D([],[],marker='o',color='none',markeredgecolor='#303030',markerfacecolor='white',label='Separado primeiro'),
                       Line2D([],[],marker='^',color='none',markerfacecolor='#555555',markeredgecolor='#303030',label='Agrupado primeiro')],fontsize=7.5,loc='upper center',bbox_to_anchor=(.5,-.19),frameon=False)
for ext in ['pdf','svg','png']:
    meta={'CreationDate':None,'ModDate':None} if ext=='pdf' else {'Date':None} if ext=='svg' else {}
    fig.savefig(out/f'observation.{ext}',dpi=300,metadata=meta)
    if ext == 'svg':
        target=out/'observation.svg'
        target.write_text('\n'.join(line.rstrip() for line in target.read_text().splitlines())+'\n')
plt.close(fig)
(out/'values.json').write_text(json.dumps(data,indent=2)+'\n')
