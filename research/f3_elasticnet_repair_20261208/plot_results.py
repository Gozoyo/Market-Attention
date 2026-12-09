from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
r=pd.read_csv(root/'results/results.csv')
colors={'DV':'#42647f','EW':'#888f98','EN':'#167d8d'}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
primary=r[r.period=='primary_2015_2019_continuous'].set_index('case').loc[['DV','EW','EN']]
fig,axes=plt.subplots(1,4,figsize=(12,3.6),layout='constrained')
for ax,key,title,unit in zip(axes,['return_pct','sharpe_bil','maxdd_pct','half_turnover_annualized'],
                            ['Net cumulative return','BIL-excess Sharpe','Maximum drawdown','Annual half-turnover'],['%','','%','x']):
    bars=ax.bar(primary.index,primary[key],color=[colors[c] for c in primary.index],width=.62)
    ax.axhline(0,color='#d7dce0',lw=.8);ax.set_title(title,fontsize=10);ax.set_ylabel(unit)
    ax.bar_label(bars,fmt='%.2f',padding=3,fontsize=9);ax.margins(y=.2)
fig.suptitle('Repaired F3 stock portfolios | 2015–2019 forward development comparison\nSame stock-selection state, 10bp per actual fill; accounts begin in 2010',fontsize=12)
fig.savefig(root/'results/primary_comparison.png',dpi=180);plt.close(fig)
years=r[r.period.astype(str).str.fullmatch(r'\d{4}')]
fig,ax=plt.subplots(figsize=(11,4),layout='constrained');x=np.arange(10)
for i,c in enumerate(['DV','EW','EN']):
    v=years[years.case==c].sort_values('period')
    ax.bar(x+(i-1)*.25,v.return_pct,width=.24,color=colors[c],label=c)
ax.set_xticks(x,[str(y) for y in range(2010,2020)]);ax.set_ylabel('Net calendar-year return (%)')
ax.axhline(0,color='#555',lw=.8);ax.axvline(4.5,color='#888',linestyle='--',lw=1)
ax.set_title('All development years retained | EN and EW identical before 2015');ax.legend(ncol=3,frameon=False)
fig.savefig(root/'results/yearly_returns.png',dpi=180);plt.close(fig)
