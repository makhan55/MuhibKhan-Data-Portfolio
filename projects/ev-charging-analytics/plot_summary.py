"""Render aggregate results from the supplied report (no raw third-party data)."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
def read(name):
    with (root/name).open() as f:
        return list(csv.DictReader(f))

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,
    'axes.spines.right':False,'axes.spines.left':False,'axes.titleweight':'bold'})
colors = ['#a95d38','#48938b','#254e70']
rows = read('reported-reconstruction.csv')
fig, ax = plt.subplots(figsize=(8.6,4.6))
fig.subplots_adjust(left=.26,right=.94,bottom=.23,top=.79)
fig.text(.06,.93,'SOC-aware modeling reduces reconstruction error',fontsize=16,weight='bold')
fig.text(.06,.865,'91 kWh source-scale case • 101 cumulative checkpoints',color='#555555')
labels = [r['model'] for r in rows]
values = [float(r['mae_minutes']) for r in rows]
bars = ax.barh(labels,values,color=colors,height=.56)
ax.invert_yaxis()
ax.set_xlim(0,6.15)
ax.set_xlabel('Mean absolute error (minutes)')
ax.set_axisbelow(True)
ax.grid(axis='x',alpha=.18)
ax.tick_params(axis='y',length=0,pad=8)
for b,v in zip(bars,values):
    ax.text(v+.08,b.get_y()+b.get_height()/2,f'{v:.3f}',va='center',weight='bold')
fig.text(.06,.07,'Source: CDS 411 report, section 5.4. Reconstruction of the same profile; not independent prediction.',fontsize=9,color='#555555')
fig.savefig(root/'model-error-comparison.png',dpi=180,facecolor='white')
plt.close(fig)

rows = read('reported-external-comparison.csv')
fig, ax = plt.subplots(figsize=(8.6,4.8))
fig.subplots_adjust(left=.13,right=.95,bottom=.23,top=.76)
fig.text(.06,.935,'External estimates reveal the limits of the model',fontsize=16,weight='bold')
fig.text(.06,.87,'Predicted vs. published charging duration under different capacity assumptions',color='#555555')
groups = [rows[:2],rows[2:]]
labels = ['Honda estimate\n20–80% SOC','Car and Driver test\n10–90% SOC']
for i,(group,label) in enumerate(zip(groups,labels)):
    vals = [float(group[0]['model_minutes']),float(group[1]['model_minutes']),float(group[0]['published_minutes'])]
    for j,(val,color,legend) in enumerate(zip(vals,['#254e70','#48938b','#aaaeb2'],['85 kWh model','91 kWh model','Published'])):
        x=i+(j-1)*.22
        ax.bar(x,val,width=.19,color=color,label=legend if i==0 else None)
        ax.text(x,val+.65,f'{val:.1f}',ha='center',fontsize=9,weight='bold')
ax.set_xticks(range(2),labels)
ax.set_ylim(0,55)
ax.set_ylabel('Minutes')
ax.set_axisbelow(True)
ax.grid(axis='y',alpha=.18)
ax.legend(loc='upper center',bbox_to_anchor=(.5,1.15),ncol=3,frameon=False,fontsize=9)
fig.text(.06,.065,'Source: CDS 411 report, section 5.8. Different model years and test conditions limit validation.',fontsize=9,color='#555555')
fig.savefig(root/'external-benchmark-comparison.png',dpi=180,facecolor='white')
plt.close(fig)
