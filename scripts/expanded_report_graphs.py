"""Five additional Matplotlib figures, computed from project models and saved trials."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from core.quantum_states import STATES
from core.noise_models import NoiseSpec, MODELS
from core.teleportation import exact_output
from core.metrics import fidelity, probabilities
OUT=ROOT/'output/report/simple_revision/graphs';OUT.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.size':12,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white'})
blue='#386b95'; orange='#bd7134'
def save(fig,name):
 fig.tight_layout();fig.savefig(OUT/f'{name}.png',dpi=220);plt.close(fig)
labels=['Horizontal','Vertical','Diagonal','Anti-diagonal','Circular +','Circular −']
# New figure 4: phase sensitivity from saved results.
df=pd.read_csv(ROOT/'results/state_dependence.csv');df.to_csv(OUT/'phase_states.csv',index=False)
fig,ax=plt.subplots(figsize=(7,3.7));bars=ax.bar(labels,df.fidelity*100,color=blue,width=.6)
ax.bar_label(bars,fmt='%.0f%%',padding=4);ax.set(ylabel='Fidelity (%)',ylim=(0,112),title='Phase-flip noise affects different inputs differently');ax.set_yticks([0,25,50,75,100]);ax.tick_params(axis='x',labelsize=9);save(fig,'phase_states')
# New figure 5: bit-flip noise has different state sensitivity.
rows=[]
for name,state in STATES.items():
 spec=NoiseSpec('Bit flip',.3);rows.append({'state':name,'model':spec.model,'strength':.3,'location':spec.location,'fidelity':fidelity(state,exact_output(state,spec))})
df=pd.DataFrame(rows);df.to_csv(OUT/'bit_states.csv',index=False)
fig,ax=plt.subplots(figsize=(7,3.7));bars=ax.bar(labels,df.fidelity*100,color=blue,width=.6)
ax.bar_label(bars,fmt='%.0f%%',padding=4);ax.set(ylabel='Fidelity (%)',ylim=(0,112),title='Diagonal inputs resist this bit-flip channel');ax.set_yticks([0,25,50,75,100]);ax.tick_params(axis='x',labelsize=9);save(fig,'bit_states')
# New figure 6: common parameter, common circular input, different channels.
state=STATES['|+i⟩ · circular'];rows=[]
for model in MODELS:
 spec=NoiseSpec(model,.3);rows.append({'model':model,'strength':.3,'location':spec.location,'input':'Circular +','fidelity':fidelity(state,exact_output(state,spec))})
df=pd.DataFrame(rows);df.to_csv(OUT/'channel_comparison.csv',index=False)
fig,ax=plt.subplots(figsize=(7,3.7));bars=ax.bar(['Bit flip','Phase flip','Depolarizing','Amplitude\ndamping'],df.fidelity*100,color=blue,width=.6)
ax.bar_label(bars,fmt='%.1f%%',padding=4);ax.set(ylabel='Fidelity (%)',ylim=(0,112),title='Four noise types at the same setting p = 0.30');ax.set_yticks([0,25,50,75,100]);save(fig,'channel_comparison')
# New figure 7: observable probability changes for H under depolarization.
state=STATES['|0⟩ · H'];before=probabilities(exact_output(state,NoiseSpec(strength=0)));after=probabilities(exact_output(state,NoiseSpec(strength=.3)))
pd.DataFrame({'outcome':[0,1],'ideal_probability':before,'noisy_probability':after}).to_csv(OUT/'output_probabilities.csv',index=False)
fig,ax=plt.subplots(figsize=(7,3.7));x=np.arange(2)
a=ax.bar(x-.18,before*100,.36,label='Ideal p = 0',color=blue);b=ax.bar(x+.18,after*100,.36,label='Depolarizing p = 0.30',color=orange)
ax.bar_label(a,fmt='%.0f%%',padding=4);ax.bar_label(b,fmt='%.0f%%',padding=4);ax.set(xticks=x,xticklabels=['Bob measures 0','Bob measures 1'],ylabel='Probability (%)',ylim=(0,130),title='Noise changes Bob’s measurement probabilities');ax.set_yticks([0,25,50,75,100]);ax.legend(loc='upper right',fontsize=10);save(fig,'output_probabilities')
# New figure 8: repeatability of saved readout-calibration experiment.
df=pd.read_csv(ROOT/'results/readout_trials.csv');df[['trial','raw_error','mitigated_error']].to_csv(OUT/'repeated_mitigation.csv',index=False)
fig,ax=plt.subplots(figsize=(7,3.7));ax.plot(df.trial,df.raw_error,'o-',label='Before mitigation',color=orange);ax.plot(df.trial,df.mitigated_error,'s-',label='After mitigation',color=blue)
ax.set(xlabel='Trial number',ylabel='Absolute error in Z estimate',ylim=(0,.26),xticks=range(1,13),title='Readout calibration reduces error in these 12 trials');ax.legend(fontsize=10,loc='upper right');ax.grid(alpha=.18);save(fig,'repeated_mitigation')
print(pd.read_csv(OUT/'channel_comparison.csv').to_string(index=False))
print('New graphs:',OUT)
