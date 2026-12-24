"""Experiment readout, unit economics, night-user bonus. Run after run.py."""
import pandas as pd, numpy as np
from scipy import stats
o=pd.read_parquet('data/orders_clean.parquet'); sn=pd.read_csv('data/store_nights.csv')
a=pd.read_csv('data/experiment_assignment.csv'); c=pd.read_csv('data/customers.csv')
o['cm']=o.net_revenue-o.rider_cost-o.packaging
post=o[o.since_launch]; pre=o[~o.since_launch]
u=a.merge(c).set_index('customer_id')
def agg(df,p):
    g=df.groupby('customer_id'); return pd.DataFrame({p+'orders':g.size(),p+'gmv':g.gmv.sum(),p+'cm':g.cm.sum()})
for df,p in [(pre,'pre_'),(post[post.night],'night_'),(post[~post.night],'day_'),(post,'all_')]:
    u=u.join(agg(df,p))
u=u.fillna({k:0 for k in u.columns if k.startswith(('pre_','night_','day_','all_'))})
u['converted']=(u.night_orders>0).astype(int)
T=u.experiment_group=='free_delivery'
print('SRM p',stats.chisquare(T.value_counts()).pvalue)
print('city p',stats.chi2_contingency(pd.crosstab(u.city,T))[1])
u['signup_day']=(pd.to_datetime(u.signup_date)-pd.Timestamp('2026-01-01')).dt.days
def test(s,label):
    x,y=s[T.loc[s.index]].dropna(),s[~T.loc[s.index]].dropna()
    d=x.mean()-y.mean(); se=np.sqrt(x.var()/len(x)+y.var()/len(y))
    return dict(metric=label,control=y.mean(),free=x.mean(),diff=d,lo=d-1.96*se,hi=d+1.96*se,lift_pct=100*d/y.mean(),p=stats.ttest_ind(x,y,equal_var=False).pvalue)
bal=pd.DataFrame([test(u[k],k) for k in ['pre_orders','pre_gmv','pre_cm','signup_day']]); print(bal.round(4).to_string(index=False))
nb=post[post.night].groupby('customer_id')
res=pd.DataFrame([test(u.converted,'Night conversion (share of users)'),test(u.night_orders,'Night orders per user'),
 test(nb.gmv.mean(),'Night AOV per buyer (Rs)'),test(nb.cm.mean(),'Night CM per order, pre store cost, per buyer (Rs)'),
 test(u.night_cm,'Night CM per user, pre store cost (Rs)'),test(u.day_orders,'Day orders per user'),
 test(u.all_cm,'Total CM per user, day+night, pre store cost (Rs)')])
print(res.round(4).to_string(index=False)); res.to_csv('data/experiment_results.csv',index=False)
p=post[post.night]; wk=((p.ts-pd.Timestamp('2026-09-28')).dt.days//7+1)
w=p.assign(week=wk).groupby(['customer_id','week']).size().unstack(fill_value=0).reindex(u.index,fill_value=0)
weekly=pd.DataFrame([test(w[k],k) for k in w.columns]).rename(columns={'metric':'week'}); print(weekly.round(4).to_string(index=False)); weekly.to_csv('data/experiment_weekly.csv',index=False)
print('slope of lift/week',stats.linregress(weekly.week,weekly.lift_pct))
print(p.merge(a).groupby(['experiment_group','delivery_fee']).size())
print(p.assign(n15=p.discount>0).merge(a).groupby('experiment_group')[['n15','discount','cm']].mean())
# unit economics
ns=sn.store_cost.sum(); nn=post.night.sum()
post=post.assign(store=np.where(post.night,ns/nn,0), h=post.ts.dt.hour)
post['band']=pd.cut(post.h,[-1,3,5,11,17,21,23],labels=['00-04 night','04-06','06-12','12-18','18-22','22-24'])
cols=['gmv','discount','net_revenue','rider_cost','packaging','store','refund']
t=post.groupby('band',observed=True)[cols].mean(); t['cm']=t.net_revenue-t.rider_cost-t.packaging-t.store; t['orders']=post.band.value_counts()
print(t.round(2).to_string())
k=post.groupby(['city','band'],observed=True).agg(n=('gmv','size'),m=('cm','sum'))
s=sn.groupby('city').store_cost.sum()
for city in s.index: k.loc[(city,'00-04 night'),'m']-=s[city]
print((k.m/k.n).unstack().round(2).to_string())
nm=post[post.night]; cm_pre=nm.cm.mean()
print('night cm before store',cm_pre,'store/order',ns/nn,'orders/storenight',nn/len(sn),'breakeven',2300/cm_pre if cm_pre>0 else None,'night total',nm.cm.sum()-ns)
for city,g in nm.groupby('city'): print(city,g.cm.mean(),len(g)/len(sn[sn.city==city]), 2300/g.cm.mean(), g.cm.sum()-s[city])
print('CM with refunds netted at 22%', (post.net_revenue-.22*post.refund-post.rider_cost-post.packaging-post.store).groupby(post.night).mean())
print('CM with full refund cost', (post.net_revenue-post.refund-post.rider_cost-post.packaging-post.store).groupby(post.night).mean())
print('night fee by group, weekly night margin'); wm=nm.assign(w=wk).groupby('w').cm.agg(['size','sum']); wm['net']=wm['sum']-ns/8; print(wm)
# bonus: causal effect on day orders is in 'Day orders per user'. Forecast: day-of-week mean x recent level
d=nm.groupby(nm.ts.dt.normalize()).size()
def fc(tr,idx):
    last=tr[-28:]; f=last.groupby(last.index.dayofweek).mean()/last.mean(); base=tr[-14:].mean()
    return pd.Series([base*f[i.dayofweek] for i in idx],idx)
bt=fc(d[:-14],d.index[-14:]); print('backtest MAPE',(abs(bt-d[-14:])/d[-14:]).mean()*100)
idx=pd.date_range(d.index[-1]+pd.Timedelta('1D'),periods=28); f=fc(d,idx)
f.round().rename('night_orders_forecast').rename_axis('date').to_csv('data/forecast.csv')
print(f.resample('7D').sum(), d.resample('7D',origin='start').sum())

# robustness: adjust for the signup-date imbalance
X=np.column_stack([np.ones(len(u)),T.astype(float),u.signup_day-u.signup_day.mean(),u.pre_orders-u.pre_orders.mean()])
for k in ['night_orders','all_cm']:
    b=np.linalg.lstsq(X,u[k].values,rcond=None)[0]; print('adjusted',k,b[1])
# scenarios over 8 weeks: everyone at the control (Rs 25) behaviour
ctl=nm[nm.customer_id.map(u.experiment_group)=='control']
for city,g in ctl.groupby('city'):
    n=len(g)*len(u)/(~T).sum(); m=g.cm.mean()*n
    print(city,'orders',round(n),'cm/order',round(g.cm.mean(),2),'4 stores',round(m-4*56*2300),'3 stores',round(m-3*56*2300),'2 stores',round(m-2*56*2300))
# night adopters: difference-in-differences on day orders (correlational, self-selected)
ad=u.converted==1
for name,m in [('night users',ad),('others',~ad)]:
    ids=u.index[m]
    print(name,'day orders/user/week pre',pre.customer_id.isin(ids).sum()/len(ids)/8,'post',post[~post.night].customer_id.isin(ids).sum()/len(ids)/8)
