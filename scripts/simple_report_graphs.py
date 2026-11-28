"""Create accessible Matplotlib charts from the project's calculated results."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/report/graphs'; OUT.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.size':12,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white'})
f=pd.read_csv(ROOT/'results/ideal.csv')
fig,ax=plt.subplots(figsize=(7,3.8))
bars=ax.bar(['Horizontal','Vertical','Diagonal','Anti-diagonal','Circular +','Circular −'],f.fidelity*100,color='#386b95',width=.6)
ax.bar_label(bars,fmt='%.0f%%',padding=4); ax.set(ylim=(0,112),ylabel='Fidelity (%)',title='Ideal teleportation reproduces all six input states')
ax.tick_params(axis='x',labelsize=10);ax.set_yticks([0,25,50,75,100]);fig.tight_layout();fig.savefig(OUT/'ideal.png',dpi=220);plt.close(fig)
f=pd.read_csv(ROOT/'results/noise_sweep.csv'); f=f[f.model=='Depolarizing'].iloc[::4]
fig,ax=plt.subplots(figsize=(7,3.8));ax.plot(f.strength*100,f.fidelity*100,'o-',color='#386b95',lw=2)
for x,y in zip(f.strength*100,f.fidelity*100):ax.annotate(f'{y:.0f}%',(x,y),xytext=(0,8),textcoords='offset points',ha='center',fontsize=10)
ax.set(xlabel='Depolarizing noise strength (%)',ylabel='Fidelity (%)',ylim=(40,110),title='More depolarizing noise lowers teleportation fidelity');ax.grid(alpha=.2);fig.tight_layout();fig.savefig(OUT/'noise.png',dpi=220);plt.close(fig)
s=json.loads((ROOT/'results/summary.json').read_text())['readout']
fig,ax=plt.subplots(figsize=(7,3.8));bars=ax.bar(['Before mitigation','After mitigation'],[s['raw'],s['mitigated']],yerr=[s['raw_stderr'],s['stderr']],capsize=6,color=['#949ea9','#386b95'],width=.5)
ax.bar_label(bars,labels=[f"{s['raw']:.3f}",f"{s['mitigated']:.3f}"],padding=10)
ax.axhline(s['target'],ls='--',color='#bd7134',label='Correct noisy-state value = 0.850')
ax.set(ylim=(0,1.05),ylabel='Measured Z value',title='Readout mitigation improves this measurement estimate');ax.legend(loc='upper left',fontsize=10);fig.tight_layout();fig.savefig(OUT/'mitigation.png',dpi=220);plt.close(fig)
print(OUT)
