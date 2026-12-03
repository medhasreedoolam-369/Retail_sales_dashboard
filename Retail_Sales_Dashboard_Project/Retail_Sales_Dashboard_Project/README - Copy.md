# Business Analytics Internship - Retail Sales Dashboard
Sysslan IT Solutions | Dataset: Big Mart Sales (5,681 item-outlet rows, 10 outlets, 1,543 products)

| Folder | Level | Contents |
|---|---|---|
| 00_Raw_Data | - | Original CSV, untouched |
| Level1_Data_Understanding | 1 | Overview, data dictionary, data-quality issues, descriptive stats (xlsx) |
| Level2_Data_Preparation | 2 | Cleaned CSVs (full + dashboard-ready), cleaning log, pipeline script |
| Level3_Sales_Analysis | 3 | Excel workbook with live formulas: overall KPIs, by item type/category/outlet/outlet type/tier/size, top 20 products |
| Level4_Data_Visualization | 4 | Interactive dashboard (HTML, filters + KPIs), 5 PNG charts, build script |
| Level5_Dashboard_and_Insights | 5 | Final dashboard with highlights + written business insights |

**Important assumption:** the CSV has no sales-amount column (no Item_Outlet_Sales). "Sales value" = sum of Item_MRP per item-outlet listing (1 unit assumed).
Open the HTML dashboards in any browser (works offline).
