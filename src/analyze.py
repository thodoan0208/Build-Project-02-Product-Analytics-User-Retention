from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
def analyze():
    p=ROOT/'reports'
    f=pd.read_csv(p/'funnel_by_channel.csv')
    r=pd.read_csv(p/'retention_by_channel.csv')
    a=pd.read_csv(p/'acquisition_scorecard.csv')
    daily=pd.read_csv(p/'daily_trend.csv')
    cohort=pd.read_csv(p/'cohort_retention.csv')
    totals=r.groupby('age_day')[['eligible_users','retained_users']].sum()
    ret=totals.retained_users/totals.eligible_users
    k={'installs':int(a.installs.sum()),'mature_installs':int(f.installs.sum()),'onboard_pct':100*f.onboard.sum()/f.installs.sum(),
       'trial_to_paid_pct':100*f.paid.sum()/f.trial.sum(),'d1_pct':100*ret[1],'d7_pct':100*ret[7],'d30_pct':100*ret[30],
       'dau_as_of':int(daily.iloc[-1].dau),'mrr_as_of_usd':daily.iloc[-1].mrr_usd,'active_subscriptions_as_of':int(daily.iloc[-1].active_subscriptions),
       'net_revenue_usd':daily.net_revenue_usd.sum(),'media_spend_usd':a.spend_usd.sum()}
    pd.DataFrame([k]).to_csv(p/'executive_kpis.csv',index=False)
    fig=plt.figure(figsize=(16,9),facecolor='#F5F7FB')
    fig.text(.05,.94,'Product growth | Retention & monetization',fontsize=24,weight='bold',color='#192B43')
    fig.text(.05,.90,'FICTIONAL SUBSCRIPTION APP   •   SEP–NOV 2026   •   USD   •   EXACT-DAY RETENTION',fontsize=11,color='#536579')
    cards=[('INSTALLS',f"{k['installs']:,}"),('ONBOARD (MATURE)',f"{k['onboard_pct']:.1f}%"),('D7 RETENTION',f"{k['d7_pct']:.1f}%"),('D30 RETENTION',f"{k['d30_pct']:.1f}%"),('NOV 30 MRR',f"${k['mrr_as_of_usd']:,.0f}")]
    for i,(label,val) in enumerate(cards):
        x=.05+i*.185
        fig.text(x,.836,label,fontsize=10,color='#536579')
        fig.text(x,.778,val,fontsize=25,weight='bold',color='#192B43')
    gs=fig.add_gridspec(2,2,left=.115,right=.95,bottom=.11,top=.71,wspace=.38,hspace=.55)
    ax=fig.add_subplot(gs[0,0])
    vals=f[['installs','onboard','activation','trial','paid']].sum()
    ax.barh(['Install','Onboard','Activate','Trial','Paid'],vals,color='#326C9B'); ax.invert_yaxis(); ax.set_xlim(0,vals.max()*1.2)
    for i,v in enumerate(vals): ax.text(v+100,i,f'{v:,}',va='center',fontsize=9)
    ax.set_title('Ordered funnel | D14-mature cohorts',loc='left',weight='bold')
    ax2=fig.add_subplot(gs[0,1])
    pv=r.pivot(index='channel_name',columns='age_day',values='retention_pct')
    im=ax2.imshow(pv,vmin=0,vmax=60,cmap='Blues',aspect='auto')
    ax2.set_xticks(range(3),[f'D{x}' for x in pv.columns]); ax2.set_yticks(range(len(pv)),pv.index)
    for i in range(len(pv)):
        for j in range(3): 
            v=pv.iloc[i,j]; ax2.text(j,i,f'{v:.1f}%',ha='center',va='center',color='white' if v>36 else '#192B43',fontsize=10,weight='bold')
    ax2.set_title('Exact-day retention | eligible users',loc='left',weight='bold')
    ax3=fig.add_subplot(gs[1,0])
    dates=pd.to_datetime(daily.date_key); ax3.plot(dates,daily.dau,color='#326C9B',lw=2); ax3.set_title('Daily active users | activity date',loc='left',weight='bold'); ax3.set_ylabel('Users')
    ax4=fig.add_subplot(gs[1,1])
    ax4.plot(dates,daily.mrr_usd,color='#168477',lw=2); ax4.set_title('End-of-day contracted MRR | USD',loc='left',weight='bold'); ax4.set_ylabel('USD')
    for axis in [ax,ax3,ax4]:
        axis.set_facecolor('#F5F7FB'); axis.spines[['top','right','left']].set_visible(False); axis.tick_params(length=0,labelsize=9); axis.grid(axis='y',alpha=.18)
    for axis in [ax3,ax4]:
        import matplotlib.dates as md
        axis.xaxis.set_major_locator(md.MonthLocator()); axis.xaxis.set_major_formatter(md.DateFormatter('%b'))
    fig.text(.05,.035,'Synthetic data | Paid funnel uses cohorts observed ≥14 days; D1/D7/D30 each use their own eligible population. MRR is a snapshot, not cash revenue.',fontsize=10,color='#536579')
    fig.savefig(ROOT/'assets/dashboard_preview.png',dpi=150,bbox_inches='tight'); plt.close(fig)
    return k
if __name__=='__main__': print(analyze())
