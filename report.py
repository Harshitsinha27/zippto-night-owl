exec(open('run.py').read())
import pandas as pd
from reportlab.platypus import *
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
S=getSampleStyleSheet(); story=[]
H=lambda t:story.append(Paragraph(t,S['Heading2']))
P=lambda t:story.append(Paragraph(t,S['BodyText']))
def T(rows,w=None):
    t=Table([[Paragraph(str(c),S['BodyText']) for c in r] for r in rows],colWidths=w,repeatRows=1)
    t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.4,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.lightgrey),('VALIGN',(0,0),(-1,-1),'TOP')])); story.append(t)

H('CFO memo: should Zippto keep night delivery?')
P('<b>Decision:</b> Do not keep it in its current form. End free night delivery now and charge Rs 25. Keep Bengaluru nights. Run a 4-week test with 2 night stores instead of 4 in Gurugram, Hyderabad and Mumbai, and close nights in any city that does not break even.')
P('<b>1. Nights lose money.</b> Contribution margin is Rs -21.52 per night order against Rs 97.17 by day (8 weeks since launch), a loss of about Rs 6.3 lakh. Before store cost a night order earns Rs 48.71; the store adds Rs 70.23. At 32.7 orders per store-night we are below the roughly 47 needed.')
P('<b>2. Free delivery buys orders that do not pay, and the effect fades.</b> Night orders per user rose 14.9% (95% CI about 10% to 19%), but conversion moved only 0.35 points (not significant). The weekly lift fell from 36.6% in week 1 to 0% in week 8. Total margin per assigned user, before store cost, fell Rs 7.47 (CI Rs 1.16 to 13.77).')
P('<b>3. The habit is not visible.</b> Weekly night orders went from 3,946 to 3,538. Day ordering did not rise significantly (+1.0%, p=0.28). The 85.7% night repeat rate shows that night buyers return, not that night delivery adds day business.')
P('<b>What the price change does (estimate):</b> if all users behaved like the control group, the 8-week night result would be about: Bengaluru +Rs 0.7 lakh, Mumbai -0.1, Gurugram -2.2, Hyderabad -2.1. With 2 stores, all four turn positive only if demand holds: Gurugram must keep about 88% of orders and Hyderabad about 84%.')
P('<b>Risks:</b> store consolidation was not tested and may lengthen delivery times and lose orders. The test compared Rs 0 with Rs 25, so other prices are unknown. Eight weeks may be too short to see a long-term habit, and the data ends before any seasonal change. Cost inputs are flat assumptions from the cost sheet.')
story.append(PageBreak())

H('M1 Data quality')
T([['Issue','Rows affected','Fix'],
['UTC and IST timestamps mixed (legacy_pos rows end in Z)','102,224 raw rows','Add 5h30m to Z rows'],
['Duplicate order rows (same order_id and status, UTC copy of IST row)','3,702','Keep the app row'],
['13 city spellings for 4 cities','102,359 rows with a variant','Map to 4 names'],
['Test orders (customer C_TEST_QA, GMV Rs 1)','917 raw; 900 after de-duplication','Removed'],
['Refunds stored as negative rows, id suffixed -R','10,128 raw; 10,005 after de-duplication','Netted onto the original order, using its time'],
['Cancelled orders','8,661 (non-test, de-duplicated)','Excluded']],[230,110,170])
P('Count walk: 340,249 raw, 336,547 after duplicates, 335,647 after test orders, 325,642 after netting refund rows, <b>316,981</b> delivered.')
H('M2 Unit economics since launch (Rs per order)')
P('Margin = 22% x (GMV - discount) + delivery fee - rider - Rs 7 packaging - night store cost (16 stores x 56 nights x Rs 2,300, including empty nights).')
T([['Hour band','Orders','Net revenue','Rider','Store','Margin'],['00-04','29,343','113.71','58','70.23','-21.52'],['04-06','none','-','-','-','-'],['06-12','30,545','138.61','34','0','97.61'],['12-18','49,634','139.42','34','0','98.42'],['18-22','49,548','138.77','34','0','97.77'],['22-24','14,656','139.02','42','0','90.02']])
T([['City','Night margin','06-12','12-18','18-22','22-24'],['Bengaluru','-1.77','97.70','98.93','97.02','88.85'],['Gurugram','-50.65','98.12','98.86','98.25','90.26'],['Hyderabad','-52.14','96.94','97.84','98.24','91.37'],['Mumbai','-9.41','97.62','97.93','98.07','90.41']])
P('Refunds are not deducted above, following the cost sheet definition of net revenue. Deducting 22% of refunded GMV gives night -24.36 / day 94.88; deducting the full refund gives -34.44 / 86.76. The conclusion does not change.')

H('M4 Experiment readout')
P('<b>Randomisation:</b> 21,098 free vs 20,902 control (sample-ratio test p=0.34); city mix p=0.49; pre-launch orders, GMV and margin are balanced (p&gt;0.48). <b>One imbalance:</b> signup date differs by 3 days (p=0.009). Adjusting for signup date and pre-period orders leaves the results almost unchanged (night orders +0.097, total margin -Rs 7.10).')
r=pd.read_csv('data/experiment_results.csv')
T([['Metric','Control','Free','Difference (95% CI)','p']]+[[x.metric,f'{x.control:.3f}',f'{x.free:.3f}',f'{x["diff"]:.3f} ({x.lo:.3f}, {x.hi:.3f})',f'{x.p:.4f}'] for _,x in r.iterrows()],[190,55,55,160,50])
P('AOV and per-buyer margin compare buyers, who are selected after assignment, so read them as descriptive. Several metrics were tested without a multiple-testing correction.')
w=pd.read_csv('data/experiment_weekly.csv')
P('<b>Novelty:</b> the lift trends down about 4.3 points per week (p=0.002).')
T([['Week','Lift %','p']]+[[int(x.week),f'{x.lift_pct:.1f}',f'{x.p:.3f}'] for _,x in w.iterrows()],[60,80,80])

H('M3 The 12 questions')
rows=[['Question and query','Answer']]
for n,q,df in out:
    rows.append([f'<b>{n}</b><br/><font name="Courier" size="6">{q.replace("&","&amp;").replace("<","&lt;").replace(chr(10),"<br/>")}</font>',df.to_string(index=False).replace('  ',' ').replace('\n','<br/>')])
T(rows,[340,170])
P('Q12 lift is free delivery over control: +14.85%. In night rows, "False" means day and "True" means night. All queries run on the tables built in sql/01_clean.sql.')

H('M7 AI judgment')
P('<b>Where AI helped:</b> an AI assistant (Claude) profiled the data, wrote the SQL, Python, dashboard and drafted this report.')
P('<b>How the work was checked:</b> the cleaning counts reconcile from raw to final; every refund links to an original order; blended margin equals the night and day margins weighted by share; the experiment was re-estimated with covariate adjustment.')
P('<b>Where AI was wrong:</b> its first refund check joined on the raw order_id and reported all 10,128 refunds as having no original order. The ids carry an -R suffix; after stripping it there are no orphans. Its first count of misspelled city rows (315,584) also counted correctly capitalised names; the right figure is 102,359.')
H('Bonus')
P('<b>Do night users order more by day?</b> Night users went from 0.432 to 0.430 day orders per week, others from 0.425 to 0.430. This comparison is self-selected; the randomised result (+1.0%, not significant) also shows no clear day effect.')
P('<b>4-week forecast:</b> about 3,550 night orders per week, 23 Nov to 20 Dec (recent level x weekday pattern; 2-week holdout error 3.3%). It assumes current pricing and cannot foresee festivals. Daily values are in data/forecast.csv.')
SimpleDocTemplate('docs/report.pdf',pagesize=A4,leftMargin=40,rightMargin=40,topMargin=36,bottomMargin=36).build(story)
