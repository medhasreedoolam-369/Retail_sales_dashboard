import pandas as pd, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = '/home/claude/Retail_Sales_Dashboard_Project'
d = pd.read_pickle('/tmp/dash.pkl'); T = d.Item_MRP.sum()
chartjs = open('/tmp/node_modules/chart.js/dist/chart.umd.js').read()
keys = {'cat': 'Item_Category', 'type': 'Item_Type', 'outlet': 'Outlet_Identifier', 'otype': 'Outlet_Type',
        'tier': 'Outlet_Location_Type', 'size': 'Outlet_Size', 'item': 'Item_Identifier'}
lists = {k: sorted(d[v].unique()) for k, v in keys.items()}
idx = {k: {v: i for i, v in enumerate(lists[k])} for k in keys}
rows = [[idx[k][r[v]] for k, v in keys.items()] + [float(r.Item_MRP)] for _, r in d.iterrows()]
itype = d.drop_duplicates('Item_Identifier').set_index('Item_Identifier').Item_Type.to_dict()
data = json.dumps({**lists, 'itype': [itype[i] for i in lists['item']], 'rows': rows}, separators=(',', ':'))

# ---- auto-generated insights (full data) ----
g = lambda k: d.groupby(k).Item_MRP.sum().sort_values(ascending=False)
ty, ot, ou, ti, ca = g('Item_Type'), g('Outlet_Type'), g('Outlet_Identifier'), g('Outlet_Location_Type'), g('Item_Category')
cnt = d.groupby('Outlet_Identifier').size(); sup = d[d.Outlet_Type != 'Grocery Store']; gro = d[d.Outlet_Type == 'Grocery Store']
gs = gro.groupby('Outlet_Identifier').Item_MRP.sum().mean(); ss = sup.groupby('Outlet_Identifier').Item_MRP.sum().mean()
top5 = ty.head(5).sum() / T; topi = d.groupby('Item_Identifier').Item_MRP.sum().sort_values(ascending=False)
pr = d.groupby('Item_Type').Item_MRP.mean()
insights = [
 f"<b>Snack Foods ({ty.iloc[0]/T:.1%}) and Fruits &amp; Vegetables ({ty.iloc[1]/T:.1%})</b> lead; the top 5 categories ({', '.join(ty.index[:5])}) generate {top5:.0%} of sales value. Protect shelf space and availability here.",
 f"<b>Food dominates the mix</b> ({ca['Food']/T:.0%}) while Drinks contribute only {ca['Drinks']/T:.0%} - a clear cross-sell / range-expansion opportunity.",
 f"<b>Supermarket Type 1 outlets deliver {ot['Supermarket Type1']/T:.0%} of sales</b> (6 of 10 stores). Per store, Type 3 (OUT027) is the top outlet at {ou.iloc[0]:,.0f}.",
 f"<b>Grocery stores trail:</b> avg {gs:,.0f} per store vs {ss:,.0f} for supermarkets, because they stock ~{gro.groupby('Outlet_Identifier').size().mean():.0f} listings vs ~{sup.groupby('Outlet_Identifier').size().mean():.0f}. Widening their range is the biggest lever.",
 f"<b>Tier 3 cities lead</b> with {ti['Tier 3']/T:.0%} of sales, ahead of Tier 2 ({ti['Tier 2']/T:.0%}) and Tier 1 ({ti['Tier 1']/T:.0%}) - mainly because they host more outlets/listings, not higher prices.",
 f"<b>Average price is flat (~{d.Item_MRP.mean():.0f}) across every outlet and tier</b>, so sales differences are driven by assortment breadth (listings), not pricing. Top single product: {topi.index[0]} ({itype[topi.index[0]]}).",
 "<b>Data note:</b> the file has no sales-amount column, so sales value = Item_MRP per item-outlet listing (1 unit assumed). Re-run with actual units sold to confirm."]

CSS = """*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,sans-serif;background:#f3f5fa;color:#1c2540}
header{background:#1F3864;color:#fff;padding:18px 28px;display:flex;justify-content:space-between;align-items:center}
header h1{margin:0;font-size:22px}header span{font-size:12px;opacity:.8}.wrap{padding:18px 28px;max-width:1400px;margin:auto}
.filters{display:flex;gap:12px;flex-wrap:wrap;align-items:end;background:#fff;padding:12px 16px;border-radius:10px;margin-bottom:16px}
.filters label{font-size:11px;color:#59627a;display:flex;flex-direction:column;gap:4px;font-weight:bold}
select,button{padding:7px 10px;border:1px solid #c7cee0;border-radius:6px;font-size:13px;background:#fff}button{background:#F79A3A;border:0;color:#fff;font-weight:bold;cursor:pointer}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:16px}
.kpi{background:#fff;border-radius:10px;padding:14px 16px;border-left:5px solid #F79A3A}.kpi small{color:#59627a;font-size:11px;font-weight:bold;text-transform:uppercase}
.kpi div{font-size:24px;font-weight:bold;margin-top:6px;color:#1F3864}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(430px,1fr));gap:14px}
.card{background:#fff;border-radius:10px;padding:14px 16px}.card h3{margin:0 0 2px;font-size:15px;color:#1F3864}.card p{margin:0 0 8px;font-size:11px;color:#59627a}
.cv{position:relative;height:300px}.ins{background:#fff;border-radius:10px;padding:14px 22px;margin-top:16px;border-top:5px solid #F79A3A}
.ins h2{margin:4px 0 8px;font-size:17px;color:#1F3864}.ins li{margin:8px 0;font-size:14px;line-height:1.45}
footer{text-align:center;font-size:11px;color:#59627a;padding:14px}@media(max-width:520px){.grid{grid-template-columns:1fr}.wrap{padding:12px}}"""
JS = """const D=__DATA__,F={cat:'',type:'',otype:'',tier:'',size:''},K={cat:0,type:1,otype:3,tier:4,size:5},HI=__HI__;
const NAVY='#1F3864',OR='#F79A3A',PAL=['#1F3864','#F79A3A','#4F7CAC','#8FB8DE','#C0504D','#7FB069','#9B7EDE','#E5C07B'];
const fmt=v=>v>=1e6?(v/1e6).toFixed(2)+'M':v>=1e3?(v/1e3).toFixed(1)+'K':v.toFixed(0);
const sel=(id,key,label,list)=>{document.getElementById('f').insertAdjacentHTML('beforeend','<label>'+label+'<select id="s_'+key+'"><option value="">All</option>'+list.map((x,i)=>'<option value="'+i+'">'+x+'</option>').join('')+'</select></label>')};
sel(0,'cat','Item Category',D.cat);sel(0,'type','Item Type',D.type);sel(0,'otype','Outlet Type',D.otype);sel(0,'tier','Location Tier',D.tier);sel(0,'size','Outlet Size',D.size);
document.getElementById('f').insertAdjacentHTML('beforeend','<button id="rst">Reset filters</button>');
const rows=()=>D.rows.filter(r=>Object.keys(K).every(k=>F[k]===''||r[K[k]]==F[k]));
const agg=(rs,c,list)=>{const m={};rs.forEach(r=>m[r[c]]=(m[r[c]]||0)+r[7]);return Object.entries(m).map(([i,v])=>[list[i],v]).sort((a,b)=>b[1]-a[1])};
const mk=(id,type,opt)=>new Chart(document.getElementById(id),{type,data:{labels:[],datasets:[{data:[],backgroundColor:NAVY}]},options:Object.assign({responsive:true,maintainAspectRatio:false,plugins:{legend:{display:type==='doughnut',position:'right'},tooltip:{callbacks:{label:c=>' Sales value: '+Math.round(c.raw).toLocaleString()}}}},opt)});
const ax=(x,y)=>({scales:{x:{title:{display:!!x,text:x},ticks:{callback:function(v){const l=this.getLabelForValue(v);return typeof l==='number'?fmt(l):l}}},y:{title:{display:!!y,text:y}}}});
const hb=(x,y)=>Object.assign({indexAxis:'y'},{scales:{x:{title:{display:true,text:x},ticks:{callback:v=>fmt(v)}},y:{title:{display:true,text:y},ticks:{autoSkip:false,font:{size:10}}}}});
const vb=(x,y)=>({scales:{x:{title:{display:true,text:x}},y:{title:{display:true,text:y},ticks:{callback:v=>fmt(v)},beginAtZero:true}}});
const C={type:mk('c1','bar',hb('Sales value','Item type')),cat:mk('c2','doughnut',{}),outlet:mk('c3','bar',vb('Outlet','Sales value')),otype:mk('c4','bar',vb('Outlet type','Sales value')),
tier:mk('c5','bar',vb('Location tier','Sales value')),top:mk('c6','bar',hb('Sales value','Product ID'))};
const paint=(ch,a,pal)=>{ch.data.labels=a.map(x=>x[0]);const ds=ch.data.datasets[0];ds.data=a.map(x=>x[1]);
const mx=Math.max(...a.map(x=>x[1]));ds.backgroundColor=pal||(HI?a.map(x=>x[1]===mx?OR:NAVY):NAVY);ch.update()};
function render(){const rs=rows(),tot=rs.reduce((s,r)=>s+r[7],0);
const ty=agg(rs,1,D.type),it={};rs.forEach(r=>it[r[6]]=(it[r[6]]||0)+r[7]);
const ou=new Set(rs.map(r=>r[2])),pr=new Set(rs.map(r=>r[6]));
const k=[['Total Sales Value',fmt(tot)],['Listings',rs.length.toLocaleString()],['Avg Item Price',rs.length?(tot/rs.length).toFixed(1):'-'],['Products',pr.size.toLocaleString()],['Outlets',ou.size],['Top Item Type',ty.length?ty[0][0]:'-']];
document.getElementById('k').innerHTML=k.map(x=>'<div class="kpi"><small>'+x[0]+'</small><div'+(x[0]==='Top Item Type'?' style="font-size:17px;margin-top:11px"':'')+'>'+x[1]+'</div></div>').join('');
paint(C.type,ty);paint(C.cat,agg(rs,0,D.cat),PAL);
paint(C.outlet,agg(rs,2,D.outlet));paint(C.otype,agg(rs,3,D.otype));paint(C.tier,agg(rs,4,D.tier).sort((a,b)=>a[0]<b[0]?-1:1),null);
paint(C.top,Object.entries(it).sort((a,b)=>b[1]-a[1]).slice(0,10).map(([i,v])=>[D.item[i]+' ('+D.itype[i]+')',v]))}
Object.keys(K).forEach(k=>document.getElementById('s_'+k).onchange=e=>{F[k]=e.target.value;render()});
document.getElementById('rst').onclick=()=>{Object.keys(F).forEach(k=>{F[k]='';document.getElementById('s_'+k).value=''});render()};render();"""

def page(level):
    l5 = level == 5
    title = 'Retail Sales Dashboard' + (' - Insights' if l5 else ' - Visualizations')
    ins = '<section class="ins"><h2>Key Business Insights</h2><ul>' + ''.join(f'<li>{i}</li>' for i in insights) + '</ul></section>' if l5 else ''
    note = 'Highlighted bar = top performer in each view. Filters update every chart and KPI.' if l5 else 'Use the filters to explore.'
    cards = [('c1', 'Sales by Item Type', 'Which product categories drive sales value'), ('c2', 'Sales Distribution by Item Category', 'Food vs Drinks vs Non-Consumable'),
             ('c3', 'Sales by Outlet', 'Compare each of the 10 stores'), ('c4', 'Sales by Outlet Type', 'Grocery vs Supermarket formats'),
             ('c5', 'Sales by Location Tier', 'City tier performance'), ('c6', 'Top 10 Products by Sales Value', 'Product ID (item type)')]
    cs = ''.join(f'<div class="card"><h3>{t}</h3><p>{s}</p><div class="cv"><canvas id="{i}"></canvas></div></div>' for i, t, s in cards)
    body = (f'<header><h1>{title}</h1><span>Sysslan IT Solutions - Business Analytics Internship</span></header><div class="wrap">'
            f'<div class="filters" id="f"></div><div class="kpis" id="k"></div><div class="grid">{cs}</div>{ins}</div>'
            f'<footer>{note} Sales value = sum of Item_MRP per item-outlet listing (dataset has no sales-amount column).</footer>')
    html = f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{CSS}</style></head><body>{body}<script>{chartjs}</script><script>{JS.replace("__DATA__", data).replace("__HI__", "true" if l5 else "false")}</script></body></html>'
    return html
open(f'{R}/Level4_Data_Visualization/Level4_Interactive_Dashboard.html', 'w').write(page(4))
open(f'{R}/Level5_Dashboard_and_Insights/Level5_Retail_Sales_Dashboard.html', 'w').write(page(5))

# static PNG charts (Level 4) for reports / video
plt.rcParams.update({'font.family': 'DejaVu Sans', 'axes.spines.top': False, 'axes.spines.right': False})
def png(name, fn):
    fig, ax = plt.subplots(figsize=(9, 5)); fn(ax); plt.tight_layout(); fig.savefig(f'{R}/Level4_Data_Visualization/{name}.png', dpi=130); plt.close(fig)
def hbar(ax, s, t, hi=True):
    s = s.sort_values(); ax.barh(s.index, s.values, color=['#F79A3A' if i == len(s) - 1 and hi else '#1F3864' for i in range(len(s))])
    ax.set_title(t, loc='left', fontweight='bold', color='#1F3864'); ax.set_xlabel('Sales value (sum of MRP)')
    for i, v in enumerate(s.values): ax.text(v, i, f' {v/1000:.1f}K', va='center', fontsize=8)
def vbar(ax, s, t):
    ax.bar(s.index, s.values, color=['#F79A3A' if i == 0 else '#1F3864' for i in range(len(s))]); ax.set_title(t, loc='left', fontweight='bold', color='#1F3864'); ax.set_ylabel('Sales value (sum of MRP)')
    for i, v in enumerate(s.values): ax.text(i, v, f'{v/1000:.1f}K', ha='center', va='bottom', fontsize=8)
    plt.setp(ax.get_xticklabels(), rotation=25, ha='right')
png('chart1_sales_by_item_type', lambda a: hbar(a, ty, 'Sales Value by Item Type'))
png('chart2_category_distribution', lambda a: (a.pie(ca.values, labels=ca.index, autopct='%1.1f%%', colors=['#1F3864', '#F79A3A', '#8FB8DE'], startangle=90, wedgeprops={'width': .45}), a.set_title('Sales Distribution by Item Category', loc='left', fontweight='bold', color='#1F3864')))
png('chart3_sales_by_outlet', lambda a: vbar(a, ou, 'Sales Value by Outlet'))
png('chart4_sales_by_outlet_type', lambda a: vbar(a, ot, 'Sales Value by Outlet Type'))
png('chart5_top10_products', lambda a: hbar(a, topi.head(10).rename(lambda i: f'{i} ({itype[i]})'), 'Top 10 Products by Sales Value'))
open(f'{R}/Level5_Dashboard_and_Insights/Level5_Business_Insights.md', 'w').write('# Business Insights - Retail Sales Dashboard\n\n' + '\n'.join(f'{n}. ' + i.replace('<b>', '**').replace('</b>', '**').replace('&amp;', '&') for n, i in enumerate(insights, 1)) + '\n')
print(len(data) // 1000, 'KB data'); print(*insights, sep='\n')
