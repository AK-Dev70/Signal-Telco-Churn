"""Reproducible figures for the notebook and repository."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import seaborn as sns
import pandas as pd
from .data import OUT, NUM

INK,TEAL,RED,GOLD = '#122b35','#007668','#ba4931','#a36607'
DIR = OUT/'figures'

def save(fig, name, title, note):
    fig.suptitle(title,x=.045,y=.965,ha='left',fontsize=16,weight='bold',color=INK)
    fig.text(.045,.035,note,color='#465e66',fontsize=9)
    fig.tight_layout(rect=(.03,.085,.98,.895),pad=1.1)
    fig.savefig(DIR/(name+'.png'),dpi=150,facecolor='white')
    plt.close(fig)

def plots(d,report,corr,curves):
    DIR.mkdir(parents=True,exist_ok=True)
    sns.set_theme(style='whitegrid',font_scale=.95,rc={'axes.spines.top':False,
        'axes.spines.right':False,'axes.edgecolor':'#ccd8d8','grid.color':'#e6ebeb','text.color':INK})
    fig,axes=plt.subplots(1,3,figsize=(12,4.6))
    for c,ax,label in zip(NUM,axes,['Tenure (months)','Monthly charges (USD)','Total charges (USD)']):
        ax.hist(d[c].dropna(),bins=18,color=TEAL,edgecolor='white')
        ax.axvline(d[c].median(),color=RED,ls='--',lw=2)
        ax.set_xlabel(label)
        ax.grid(axis='x',visible=False)
    axes[0].set_ylabel('Accounts')
    save(fig,'distributions','How long do customers stay and what do they pay?',
         'Dashed lines mark medians. The total charges histogram excludes 11 blank values. USD is an assumption.')
    fig,ax=plt.subplots(figsize=(8,5.2))
    sns.heatmap(corr.rename(columns={'left':'Churn'},index={'left':'Churn'}),ax=ax,
                cmap=sns.diverging_palette(15,170,as_cmap=True),center=0,vmin=-1,vmax=1,
                annot=True,fmt='.2f',linewidths=3,cbar_kws={'shrink':.8})
    ax.tick_params(axis='both',rotation=0)
    save(fig,'correlations','Tenure and total charges move together',
         'Pearson correlations on available pairs. Churn is encoded as 1 for Yes and 0 for No.')
    fig,ax=plt.subplots(figsize=(10,4.7))
    tab=pd.DataFrame(report['cross']).pivot(index='contract',columns='band',values='rate')
    order=[x['group'] for x in report['groups'] if x['field']=='Tenure band']
    sns.heatmap(tab[order],ax=ax,annot=True,fmt='.1%',linewidths=4,cmap=sns.light_palette(TEAL,as_cmap=True),
                vmin=0,vmax=.57,cbar=False)
    ax.set(xlabel='Tenure in months',ylabel='')
    ax.tick_params(axis='both',rotation=0)
    save(fig,'segments','New month-to-month customers have the highest churn',
         'Each cell shows the share that left. The first two cells for two-year plans each contain fewer than 40 accounts.')
    fig,(ax,bx)=plt.subplots(1,2,figsize=(11,5.1))
    for (name,(fpr,tpr)),color in zip(curves.items(),['#859499',TEAL,RED]):
        ax.plot(fpr,tpr,color=color,label=f"{name}  {report['results'][name]['auc']:.3f}",
                ls='--' if name=='Baseline' else '-',lw=2)
    ax.legend(loc='lower right',frameon=False,fontsize=9)
    ax.set(xlabel='False positive rate',ylabel='True positive rate')
    cap=pd.DataFrame(report['capacity'])
    bx.plot(cap.pct,cap.recall,color=TEAL,lw=2.3)
    bx.plot([0,100],[0,1],ls='--',color='#859499')
    bx.scatter([10],[cap.iloc[9].recall],color=RED,zorder=3)
    bx.set(xlabel='Share contacted',ylabel='Share of churners reached')
    bx.xaxis.set_major_formatter(PercentFormatter(100))
    bx.yaxis.set_major_formatter(PercentFormatter(1))
    save(fig,'performance','Model discrimination and contact coverage',
         'Test set only. Left panel shows ROC curves. Right panel compares model ranking with random outreach.')
