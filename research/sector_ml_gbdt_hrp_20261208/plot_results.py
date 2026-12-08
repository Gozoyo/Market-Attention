"""Build shareable figures from aggregate research tables only."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent;out=root/'results'
r=pd.read_csv(out/'results.csv');cases=['B','EW','G','H','IV']
colors=['#5968AC','#888888','#DA8B27','#16867B','#B0669D']
p=r[r.period=='primary_2015_2019_continuous'].set_index('case').loc[cases]
fig,axs=plt.subplots(2,2,figsize=(11,7),constrained_layout=True)
for ax,(col,label) in zip(axs.flat,[('cagr_252_pct','Net CAGR (%)'),('sharpe_bil','BIL-excess Sharpe'),('maxdd_pct','Maximum drawdown (%)'),('half_turnover_annualized','Annualized half-turnover (x)')]):
    ax.bar(cases,p[col],color=colors)
    for k,value in enumerate(p[col]):ax.text(k,value,f'{value:.2f}',ha='center',va='bottom',fontsize=9)
    ax.set_ylabel(label);ax.spines[['right','top']].set_visible(False);ax.grid(axis='y',alpha=.15)
fig.suptitle('2015–2019 forward development comparison | Native QC, after 10 bp costs')
fig.savefig(out/'primary_comparison.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(10,4.6),constrained_layout=True)
years=[str(y) for y in range(2015,2020)];x=np.arange(5);width=.15
for k,c in enumerate(cases):
    z=r[(r.case==c)&r.period.isin(years)].set_index('period').loc[years]
    ax.bar(x+(k-2)*width,z.return_pct,width=width,color=colors[k],label=c)
ax.set_xticks(x,years);ax.set_ylabel('Net return (%)');ax.axhline(0,color='black',lw=.7)
ax.legend(ncol=5);ax.grid(axis='y',alpha=.15);ax.spines[['right','top']].set_visible(False)
ax.set_title('All five primary-development years; continuous account slices')
fig.savefig(out/'yearly_returns.png',dpi=180);plt.close(fig)
