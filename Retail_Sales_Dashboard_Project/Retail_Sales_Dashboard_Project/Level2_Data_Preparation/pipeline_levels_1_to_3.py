"""Levels 1-3: Data understanding, preparation and sales analysis (Big Mart retail data)."""
import pandas as pd, numpy as np, shutil
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = '/home/claude/Retail_Sales_Dashboard_Project'
SRC = '/mnt/user-data/uploads/Big_Mart_Sales.csv'
REF_YEAR = 2013  # reference year for outlet age (Big Mart dataset convention)
shutil.copy(SRC, f'{ROOT}/00_Raw_Data/Big_Mart_Sales.csv')

HDR = PatternFill('solid', fgColor='1F3864'); HF = Font(name='Arial', bold=True, color='FFFFFF')
BF = Font(name='Arial', size=10); TF = Font(name='Arial', bold=True, size=14, color='1F3864')

def put_table(ws, df, r0=1, c0=1, fmts=None):
    for j, col in enumerate(df.columns):
        c = ws.cell(r0, c0 + j, col); c.fill = HDR; c.font = HF
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    for i, row in enumerate(df.itertuples(index=False), 1):
        for j, v in enumerate(row):
            if isinstance(v, (np.integer,)): v = int(v)
            elif isinstance(v, (np.floating,)): v = None if np.isnan(v) else float(v)
            c = ws.cell(r0 + i, c0 + j, v); c.font = BF
            if fmts and df.columns[j] in fmts: c.number_format = fmts[df.columns[j]]
def widths(ws, w=None, default=18):
    for i in range(1, ws.max_column + 1):
        ws.column_dimensions[get_column_letter(i)].width = (w or {}).get(i, default)

raw = pd.read_csv(SRC)
# ---------------- LEVEL 1 ----------------
desc = {
 'Item_Identifier': 'Unique product ID (FD=Food, DR=Drinks, NC=Non-Consumable)',
 'Item_Weight': 'Product weight (kg)', 'Item_Fat_Content': 'Whether the product is low fat or regular',
 'Item_Visibility': 'Share of total display area in the store allotted to the product',
 'Item_Type': 'Product category (16 types)', 'Item_MRP': 'Maximum Retail Price (list price) of the product',
 'Outlet_Identifier': 'Unique store ID', 'Outlet_Establishment_Year': 'Year the store was established',
 'Outlet_Size': 'Store size (Small / Medium / High)', 'Outlet_Location_Type': 'City tier of the store (Tier 1-3)',
 'Outlet_Type': 'Grocery store or Supermarket Type 1/2/3'}
dd = pd.DataFrame({'Column': raw.columns, 'Data Type': [str(t) for t in raw.dtypes],
    'Description': [desc[c] for c in raw.columns], 'Unique Values': [raw[c].nunique() for c in raw.columns],
    'Missing': raw.isna().sum().values, 'Missing %': (raw.isna().mean() * 100).round(2).values,
    'Example': [raw[c].iloc[0] for c in raw.columns]})
pair_dups = int(raw.duplicated(['Item_Identifier', 'Outlet_Identifier']).sum())
issues = pd.DataFrame([
 ['Missing values', 'Item_Weight', int(raw.Item_Weight.isna().sum()), '17.2% of rows; item weight is constant per product so it can be recovered from other rows of the same product'],
 ['Missing values', 'Outlet_Size', int(raw.Outlet_Size.isna().sum()), 'Entire outlets OUT010, OUT017, OUT045 have no size recorded'],
 ['Inconsistent labels', 'Item_Fat_Content', int(raw.Item_Fat_Content.isin(['LF', 'reg', 'low fat']).sum()), "5 labels for 2 values: 'LF','low fat' = Low Fat; 'reg' = Regular"],
 ['Illogical values', 'Item_Visibility', int((raw.Item_Visibility == 0).sum()), 'A product on sale cannot have 0% display area - treated as missing'],
 ['Illogical values', 'Item_Fat_Content', int(raw.Item_Identifier.str.startswith('NC').sum()), "Non-consumable items (NC...) are labelled 'Low Fat' / 'Regular' - not meaningful"],
 ['Duplicates', 'All columns', int(raw.duplicated().sum()), 'No fully duplicated rows'],
 ['Duplicates', 'Item + Outlet', pair_dups, 'Each row is a unique item-outlet listing'],
 ['Structural gap', 'Sales amount', 0, "No Item_Outlet_Sales column (this is the test split). Sales value is proxied by Item_MRP per listing"],
], columns=['Issue Type', 'Column', 'Rows Affected', 'Notes'])
num = raw.describe().T.round(3).reset_index().rename(columns={'index': 'Column'})
cat_rows = []
for c in ['Item_Fat_Content', 'Item_Type', 'Outlet_Identifier', 'Outlet_Size', 'Outlet_Location_Type', 'Outlet_Type']:
    for v, n in raw[c].value_counts(dropna=False).items():
        cat_rows.append([c, 'Missing' if pd.isna(v) else v, int(n), round(n / len(raw) * 100, 2)])
catp = pd.DataFrame(cat_rows, columns=['Column', 'Value', 'Count', '% of Rows'])
ov = pd.DataFrame([['Rows', len(raw)], ['Columns', raw.shape[1]], ['Unique products', raw.Item_Identifier.nunique()],
    ['Outlets', raw.Outlet_Identifier.nunique()], ['Total missing cells', int(raw.isna().sum().sum())],
    ['Fully duplicated rows', int(raw.duplicated().sum())], ['Sales column present?', 'No (MRP used as proxy)']], columns=['Metric', 'Value'])
wb = Workbook(); wb.remove(wb.active)
for name, d, w in [('Overview', ov, {1: 28, 2: 28}), ('Data_Dictionary', dd, {1: 28, 2: 12, 3: 62, 4: 14, 5: 10, 6: 11, 7: 20}),
                   ('Data_Quality_Issues', issues, {1: 22, 2: 22, 3: 14, 4: 95}), ('Numeric_Stats', num, {1: 28}),
                   ('Categorical_Profile', catp, {1: 26, 2: 24})]:
    ws = wb.create_sheet(name); put_table(ws, d); widths(ws, w, 13); ws.freeze_panes = 'A2'
wb.save(f'{ROOT}/Level1_Data_Understanding/Level1_Data_Understanding.xlsx')

# ---------------- LEVEL 2 ----------------
df = raw.copy(); log = []
before = df.isna().sum().sum()
m = df.groupby('Item_Identifier').Item_Weight.transform('mean')
df['Item_Weight'] = df.Item_Weight.fillna(m)
n_left = int(df.Item_Weight.isna().sum())
df['Item_Weight'] = df.Item_Weight.fillna(df.groupby('Item_Type').Item_Weight.transform('median'))
log.append(['Missing values', 'Item_Weight', 976, f'Filled with mean weight of the same Item_Identifier; {n_left} rows (16 products) with no weight anywhere filled with Item_Type median'])
mode_size = df.groupby('Outlet_Type').Outlet_Size.agg(lambda s: s.mode().iloc[0])
df['Outlet_Size'] = df.Outlet_Size.fillna(df.Outlet_Type.map(mode_size))
log.append(['Missing values', 'Outlet_Size', 1606, 'Filled with the most common size for that Outlet_Type (Grocery Store->Small, Supermarket Type1->Small)'])
vz = int((df.Item_Visibility == 0).sum())
nz = df.Item_Visibility.replace(0, np.nan)
df['Item_Visibility'] = nz.fillna(nz.groupby(df.Item_Identifier).transform('mean')).fillna(nz.groupby(df.Item_Type).transform('mean'))
log.append(['Incorrect values', 'Item_Visibility', vz, 'Zeros replaced by mean visibility of the same product (fallback: Item_Type mean)'])
df['Item_Fat_Content'] = df.Item_Fat_Content.replace({'LF': 'Low Fat', 'low fat': 'Low Fat', 'reg': 'Regular'})
df['Item_Category'] = df.Item_Identifier.str[:2].map({'FD': 'Food', 'DR': 'Drinks', 'NC': 'Non-Consumable'})
df.loc[df.Item_Category == 'Non-Consumable', 'Item_Fat_Content'] = 'Non-Edible'
log.append(['Inconsistent labels', 'Item_Fat_Content', 350, "Standardised to 'Low Fat' / 'Regular'; 1,087 non-consumable rows set to 'Non-Edible'"])
df['Outlet_Age'] = REF_YEAR - df.Outlet_Establishment_Year
log.append(['New fields', 'Item_Category, Outlet_Age', len(df), f'Item_Category from ID prefix (FD/DR/NC); Outlet_Age = {REF_YEAR} - Outlet_Establishment_Year'])
df['Item_Weight'] = df.Item_Weight.round(3); df['Item_Visibility'] = df.Item_Visibility.round(6); df['Item_MRP'] = df.Item_MRP.round(2)
log.append(['Formatting', 'All', len(df), 'Numeric fields kept as float/int, rounded (MRP 2 dp); categorical fields standardised text'])
full_cols = ['Item_Identifier', 'Item_Category', 'Item_Type', 'Item_Fat_Content', 'Item_Weight', 'Item_Visibility', 'Item_MRP',
             'Outlet_Identifier', 'Outlet_Establishment_Year', 'Outlet_Age', 'Outlet_Size', 'Outlet_Location_Type', 'Outlet_Type']
df[full_cols].to_csv(f'{ROOT}/Level2_Data_Preparation/Big_Mart_Sales_Clean_Full.csv', index=False)
dash = df.drop(columns=['Item_Weight', 'Item_Visibility'])
log.append(['Removed columns', 'Item_Weight, Item_Visibility', len(df), 'Not needed for sales analysis or dashboards; kept in the Full file, dropped from the dashboard-ready file'])
dash = dash[[c for c in full_cols if c in dash.columns]]
dash.to_csv(f'{ROOT}/Level2_Data_Preparation/Big_Mart_Sales_Clean_Dashboard.csv', index=False)
ver = pd.DataFrame([['Missing cells before', int(before)], ['Missing cells after', int(df.isna().sum().sum())],
    ['Fat content labels before', raw.Item_Fat_Content.nunique()], ['Fat content labels after', df.Item_Fat_Content.nunique()],
    ['Zero visibility before', vz], ['Zero visibility after', int((df.Item_Visibility == 0).sum())], ['Rows (unchanged)', len(df)]], columns=['Check', 'Value'])
wb = Workbook(); wb.remove(wb.active)
ws = wb.create_sheet('Cleaning_Log'); put_table(ws, pd.DataFrame(log, columns=['Step', 'Column(s)', 'Rows Affected', 'Treatment'])); widths(ws, {1: 22, 2: 28, 3: 14, 4: 110}, 14)
ws = wb.create_sheet('Before_After_Checks'); put_table(ws, ver); widths(ws, {1: 30, 2: 14}, 14)
wb.save(f'{ROOT}/Level2_Data_Preparation/Level2_Cleaning_Log.xlsx')
dash.to_pickle('/tmp/dash.pkl'); print(ver.to_string())

# ---------------- LEVEL 3 ----------------
N = len(dash) + 1
cols = list(dash.columns); L = {c: get_column_letter(i + 1) for i, c in enumerate(cols)}
rng = lambda c: f"Data!${L[c]}$2:${L[c]}${N}"
SALES = rng('Item_MRP')
wb = Workbook(); wb.remove(wb.active)
ws = wb.create_sheet('Overall')
ws['A1'] = 'Overall Sales Performance'; ws['A1'].font = TF
ws['A2'] = 'Sales value = sum of Item_MRP across item-outlet listings (no sales amount column in the data; 1 unit per listing assumed).'; ws['A2'].font = Font(name='Arial', italic=True, size=9)
kp = [('Total Sales Value', f'=SUM({SALES})', '#,##0'), ('Total Listings (item-outlet rows)', f"=COUNTA({rng('Item_Identifier')})", '#,##0'),
      ('Average Item Price (MRP)', f'=AVERAGE({SALES})', '#,##0.00'), ('Median Item Price (MRP)', f'=MEDIAN({SALES})', '#,##0.00'),
      ('Highest Price', f'=MAX({SALES})', '#,##0.00'), ('Lowest Price', f'=MIN({SALES})', '#,##0.00'),
      ('Unique Products (static: distinct count from Python)', int(dash.Item_Identifier.nunique()), '#,##0'),
      ('Outlets (static: distinct count from Python)', int(dash.Outlet_Identifier.nunique()), '#,##0'),
      ('Avg Sales Value per Outlet', '=B4/B11', '#,##0')]
put_table(ws, pd.DataFrame(columns=['KPI', 'Value']), r0=3)
for i, (k, f, nf) in enumerate(kp, 4):
    ws.cell(i, 1, k).font = BF; c = ws.cell(i, 2, f); c.font = BF; c.number_format = nf
widths(ws, {1: 55, 2: 20}); TOTAL = 'Overall!$B$4'

def group_sheet(name, key, extra=None, top=None):
    g = dash.groupby(key, observed=True).Item_MRP.sum().sort_values(ascending=False)
    if top: g = g.head(top)
    ws = wb.create_sheet(name)
    ecols = list(extra.columns[1:]) if extra is not None else []
    heads = [key] + ecols + ['Listings', 'Total Sales Value', 'Avg Price', '% of Total Sales', 'Rank']
    put_table(ws, pd.DataFrame(columns=heads))
    r0 = len(heads) - 4  # column index of 'Listings'
    cl, cs = get_column_letter(r0), get_column_letter(r0 + 1)
    for i, v in enumerate(g.index, 2):
        ws.cell(i, 1, v).font = BF
        for j, ec in enumerate(ecols): ws.cell(i, 2 + j, extra.loc[v, ec]).font = BF
        a = f'$A{i}'
        ws.cell(i, r0, f"=COUNTIFS({rng(key)},{a})").number_format = '#,##0'
        ws.cell(i, r0 + 1, f"=SUMIFS({SALES},{rng(key)},{a})").number_format = '#,##0'
        ws.cell(i, r0 + 2, f"=IFERROR({cs}{i}/{cl}{i},0)").number_format = '#,##0.00'
        ws.cell(i, r0 + 3, f"={cs}{i}/{TOTAL}").number_format = '0.0%'
        ws.cell(i, r0 + 4, f"=RANK({cs}{i},{cs}$2:{cs}${len(g) + 1})")
        for t in range(5): ws.cell(i, r0 + t).font = BF
    widths(ws, None, 20); ws.column_dimensions['A'].width = 28; ws.freeze_panes = 'A2'
group_sheet('By_Item_Type', 'Item_Type'); group_sheet('By_Item_Category', 'Item_Category'); group_sheet('By_Outlet_Type', 'Outlet_Type')
group_sheet('By_Location_Tier', 'Outlet_Location_Type'); group_sheet('By_Outlet_Size', 'Outlet_Size')
ex = dash.drop_duplicates('Outlet_Identifier')[['Outlet_Identifier', 'Outlet_Type', 'Outlet_Location_Type', 'Outlet_Size', 'Outlet_Age']].set_index('Outlet_Identifier', drop=False)
group_sheet('By_Outlet', 'Outlet_Identifier', extra=ex)
it = dash.drop_duplicates('Item_Identifier')[['Item_Identifier', 'Item_Type']].set_index('Item_Identifier', drop=False)
group_sheet('Top_20_Products', 'Item_Identifier', extra=it, top=20)
ws = wb.create_sheet('Data'); put_table(ws, dash, fmts={'Item_MRP': '#,##0.00'}); widths(ws, None, 20); ws.freeze_panes = 'A2'
wb.save(f'{ROOT}/Level3_Sales_Analysis/Level3_Sales_Analysis.xlsx')
