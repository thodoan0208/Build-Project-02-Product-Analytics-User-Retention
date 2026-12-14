"""Fictional subscription app; deterministic seed. Dates UTC, cash USD cents."""
from pathlib import Path
import numpy as np
import pandas as pd
from datetime import date,timedelta,datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
START=date(2026,9,1); END=date(2026,11,30); LAST_INSTALL=date(2026,11,30)
def generate(seed=42):
    rng=np.random.default_rng(seed)
    channels=[(1,'Google Ads',1),(2,'Meta Ads',1),(3,'TikTok Ads',1),(4,'Organic',0),(5,'Referral',0)]
    campaigns=[(11,1,'Search - Utility'),(21,2,'Meta - Broad'),(31,3,'TikTok - Video'),(41,4,'Organic'),(51,5,'Referral')]
    dates=[START+timedelta(days=i) for i in range((END-START).days+1)]
    users=[]; events=[]; ads=[]; subs=[]; tx=[]; uid=eid=sid=tid=0
    def event(u,d,name,minute=0,session=0):
        nonlocal eid
        eid+=1
        stamp=int(datetime(d.year,d.month,d.day,tzinfo=timezone.utc).timestamp()*1000000)+minute*60*1000000+eid%1000000
        events.append((eid,u,d.isoformat(),stamp,name,session))
    def payment(u,d,kind,gross,sub=0):
        nonlocal tid
        tid+=1
        refund=gross if rng.random()<.035 else 0
        tx.append((tid,u,d.isoformat(),kind,sub,gross,refund))
    for d in dates:
        for (cid,ch,_),lam,cpi,onb,ret,trial,convert in zip(campaigns,[24,26,31,18,8],[240,210,165,0,0],[.78,.70,.56,.82,.85],[.68,.61,.47,.74,.78],[.40,.36,.28,.42,.44],[.55,.48,.38,.56,.60]):
            n=int(rng.poisson(lam*(1.18 if d.month==11 else 1)))
            if ch<=3:
                clicks=n+int(rng.poisson(n*8+5)); impressions=clicks*int(rng.integers(18,45))
                ads.append((d.isoformat(),cid,impressions,clicks,int(round(n*cpi*rng.uniform(.85,1.15)))))
            for i in range(n):
                uid+=1; u=uid
                platform=str(rng.choice(['Android','iOS'],p=[.64,.36]))
                country=str(rng.choice(['VN','US','GB','Other'],p=[.33,.32,.15,.20]))
                users.append((u,d.isoformat(),cid,platform,country))
                event(u,d,'first_open',0,u*100)
                event(u,d,'session_start',1,u*100)
                onboard=rng.random()<onb
                if onboard:
                    event(u,d,'onboarding_complete',4,u*100)
                    activated=rng.random()<.88
                else: activated=False
                if activated: event(u,d,'activation',7,u*100)
                trial_started=activated and rng.random()<trial
                if trial_started:
                    event(u,d,'trial_start',10,u*100)
                    paid_date=d+timedelta(days=7)
                    if paid_date<=END and rng.random()<convert:
                        sid+=1
                        mrr=699 if platform=='Android' else 999
                        event(u,paid_date,'subscription_start',20)
                        payment(u,paid_date,'subscription_initial',mrr,sid)
                        period=paid_date
                        # Billing is a simplified 30-day cycle. Cancel at term end (no renewal).
                        while period+timedelta(days=30)<=END:
                            next_bill=period+timedelta(days=30)
                            if rng.random()<.23:
                                event(u,next_bill,'subscription_end',21)
                                break
                            event(u,next_bill,'subscription_renew',20)
                            payment(u,next_bill,'subscription_renewal',mrr,sid)
                            period=next_bill
                        expiry=period+timedelta(days=30)
                        subs.append((sid,u,paid_date.isoformat(),expiry.isoformat(),mrr))
                # Return probability declines with age. Only session_start counts as activity.
                for age in range(1,min((END-d).days,60)+1):
                    prob=ret*(age+1)**(-.46)*(1.12 if activated else .64)
                    if rng.random()<prob:
                        activity=d+timedelta(days=age)
                        session=u*100+age
                        event(u,activity,'session_start',60,session)
                        if rng.random()<.65: event(u,activity,'feature_use',62,session)
                        if rng.random()<.018:
                            event(u,activity,'purchase',70,session)
                            payment(u,activity,'one_time_purchase',int(rng.choice([199,499,1299])))
    tables={
      'dim_date':( [(d.isoformat(),d.strftime('%Y-%m')) for d in dates],['date_key','month']),
      'dim_channel':(channels,['channel_id','channel_name','is_paid']),
      'dim_campaign':(campaigns,['campaign_id','channel_id','campaign_name']),
      'dim_user':(users,['user_id','install_date','campaign_id','platform','country']),
      'fact_ads_daily':(ads,['date_key','campaign_id','impressions','clicks','spend_cents']),
      'fact_events':(events,['event_id','user_id','event_date','event_timestamp','event_name','session_id']),
      'fact_subscriptions':(subs,['subscription_id','user_id','start_date','end_date_exclusive','monthly_price_cents']),
      'fact_transactions':(tx,['transaction_id','user_id','transaction_date','transaction_type','subscription_id','gross_cents','refund_cents'])}
    out=ROOT/'data/raw'; out.mkdir(parents=True,exist_ok=True)
    for name,(rows,cols) in tables.items():
        pd.DataFrame(rows,columns=cols).to_csv(out/f'{name}.csv',index=False)
    return {k:len(v[0]) for k,v in tables.items()}
if __name__=='__main__': print(generate())
