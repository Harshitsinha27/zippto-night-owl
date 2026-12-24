import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import pandas as pd, streamlit as st
st.set_page_config(page_title="Zippto Night Owl", layout="wide")
BANDS={0:'00-04 night',4:'04-06',6:'06-12',12:'12-18',18:'18-22',22:'22-24'}

@st.cache_data
def load():
    o=pd.read_parquet('data/orders_clean.parquet'); s=pd.read_csv('data/store_nights.csv',parse_dates=['night_date'])
    wk=lambda d:(d-pd.to_timedelta(d.dt.dayofweek,unit='D')).dt.strftime('%Y-%m-%d')
    o['week']=wk(o.ts.dt.normalize()); s['week']=wk(s.night_date)
    o['band']=o.ts.dt.hour.map(lambda h:BANDS[max(k for k in BANDS if k<=h)])
    o['experiment_group']=o.experiment_group.fillna('unassigned')
    cost=s.groupby(['city','week']).store_cost.sum()
    n=o[o.night&o.since_launch].groupby(['city','week']).size()
    o=o.join((cost/n).rename('store'),on=['city','week'])
    o['store']=o.store.where(o.night&o.since_launch,0).fillna(0)
    o['cm']=o.net_revenue-o.rider_cost-o.packaging-o.store
    o['on_time']=o.delivered_minutes<=o.promised_minutes
    return o

o=load(); st.title("Zippto Night Owl")
since=st.sidebar.toggle("Since launch only (28 Sep)",True)
d=o[o.since_launch] if since else o
for col,label in [('city','City'),('band','Hour band (IST)'),('week','Week starting'),('experiment_group','Experiment group')]:
    pick=st.sidebar.multiselect(label,sorted(d[col].unique()))
    if pick: d=d[d[col].isin(pick)]
if d.empty: st.warning("No orders match these filters."); st.stop()

def repeat(x):
    n=x.groupby('customer_id').size(); return 100*(n>=2).mean()
def table(by):
    g=d.groupby(by)
    t=g.agg(orders=('gmv','size'),gmv=('gmv','sum'),aov=('gmv','mean'),cm_per_order=('cm','mean'),on_time_pct=('on_time','mean'))
    t['on_time_pct']*=100
    n=d.groupby([by,'customer_id']).size()
    t['repeat_pct']=(n>=2).groupby(level=0).mean()*100
    return t.round(2)

k=st.columns(6)
for c,(lab,val) in zip(k,[("Orders",f"{len(d):,}"),("GMV",f"₹{d.gmv.sum()/1e7:.2f} Cr"),("AOV",f"₹{d.gmv.mean():.0f}"),
    ("Margin / order",f"₹{d.cm.mean():.1f}"),("Repeat rate",f"{repeat(d):.1f}%"),("On time",f"{d.on_time.mean()*100:.1f}%")]):
    c.metric(lab,val)
st.caption("Repeat = share of customers with 2+ orders in the current selection. Night store cost is spread over each city-week's night orders.")
metric=st.selectbox("Trend metric",['orders','gmv','aov','cm_per_order','on_time_pct','repeat_pct'],index=3)
w=d.assign(period=d.night.map({True:'night',False:'day'}))
agg={'orders':('gmv','size'),'gmv':('gmv','sum'),'aov':('gmv','mean'),'cm_per_order':('cm','mean'),'on_time_pct':('on_time','mean')}
if metric=='repeat_pct':
    n=w.groupby(['week','period','customer_id']).size(); tr=(n>=2).groupby(level=[0,1]).mean()*100
else:
    tr=w.groupby(['week','period']).agg(v=agg[metric]).v*(100 if metric=='on_time_pct' else 1)
st.line_chart(tr.unstack())
st.subheader("Drill down: city → store → day")
st.dataframe(table('city'),width='stretch')
city=st.selectbox("City",sorted(d.city.unique())); d=d[d.city==city]
st.dataframe(table('store_id'),width='stretch')
store=st.selectbox("Store",sorted(d.store_id.unique())); d=d[d.store_id==store].assign(day=lambda x:x.ts.dt.date)
st.dataframe(table('day'),width='stretch')
st.subheader("Experiment: night orders per assigned user, lift by week")
w=pd.read_csv('data/experiment_weekly.csv')
st.bar_chart(w.set_index('week').lift_pct)
st.caption("Randomised comparison over all cities; sidebar filters do not apply here.")
