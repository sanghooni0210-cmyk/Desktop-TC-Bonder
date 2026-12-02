from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1];d=json.loads((R/'data/structural_results.json').read_text());a=d[1];b=d[2];m=json.loads((R/'data/motion_precision_results.json').read_text());o=m['optics'];fig,ax=plt.subplots(figsize=(8.5,4.0),layout='constrained');x=np.arange(3);w=.35
for j,c in enumerate([a,b]):
 vals=[c['cases'][k]['tip_relative_xy_um'] for k in ['eccentric_proxy','thermal_4K','thermal_0p5K']];bars=ax.bar(x+(j-.5)*w,vals,w,label=c['material']);ax.bar_label(bars,fmt='%.3f',padding=3,fontsize=9)
ax.set_xticks(x,['52 mm offset proxy\n50 N + couple','4 K lateral asymmetry\nthermal field','0.5 K asymmetry\nthermal field']);ax.set_ylabel('Estimated tip XY drift (µm)');ax.axhline(1,ls='--',color='gray',label='1 µm total target (reference)');ax.set_ylim(0,7.3);ax.legend(frameon=False,ncol=3,loc='upper left');ax.grid(axis='y',alpha=.25);fig.savefig(R/'figures/frame_comparison.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(8.5,3.6),layout='constrained');names=['Vision translation + rotation','XY stage','Theta stage','Calibration','Thermal drift','Guide / Abbe'];other=list(o['budget_um'].values())[1:];vals=np.array([[o['cases']['initial']['vision_combined_worst_um'],*other],[o['cases']['improved_target']['vision_combined_worst_um'],*other]]);left=np.zeros(2)
for j,name in enumerate(names):ax.barh([0,1],vals[:,j],left=left,label=name,height=.46);left+=vals[:,j]
ax.axvline(1,ls='--',color='#333333');ax.text(1.01,1.35,'1 µm target',fontsize=9);ax.set_yticks([0,1],['0.05 px localization','0.02 px target']);ax.invert_yaxis();ax.set_xlabel('Worst-case radial error sum (µm)');ax.set_xlim(0,1.62);ax.legend(loc='upper center',bbox_to_anchor=(.5,-.18),ncol=3,frameon=False,fontsize=8);ax.grid(axis='x',alpha=.2)
for i,v in enumerate(left):ax.text(v+.02,i,f'{v:.3f}',va='center',fontsize=10)
fig.savefig(R/'figures/precision_budget.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(8.5,3.7),layout='constrained');x=np.arange(4);w=.2
for j,(c,p) in enumerate([(a,'0'),(a,'4'),(b,'0'),(b,'4')]):ax.bar(x+(j-1.5)*w,c['modal'][p]['Hz'],w,label=f"{c['material']} / {p} kg")
ax.set_xticks(x,['Mode 1','Mode 2','Mode 3','Mode 4']);ax.set_ylabel('Natural frequency (Hz)');ax.legend(frameon=False,ncol=2);ax.grid(axis='y',alpha=.2);fig.savefig(R/'figures/modal_comparison.png',dpi=180);plt.close(fig)
