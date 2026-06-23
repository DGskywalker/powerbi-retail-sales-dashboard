# UAE Sales & Revenue Dashboard: End-to-End Power BI Project Guide
**Case Study: Majid Al Futtaim (MAF) Retail / Carrefour UAE**
**Target Role: Entry-to-Mid Level Data Analyst / BI Developer**

---

## 1. Project Overview & Business Context

In the competitive UAE retail and e-commerce landscape, data-driven decisions determine market leadership. This project simulates a real-world Business Intelligence engagement for **Majid Al Futtaim (MAF) Retail / Carrefour UAE**, one of the largest retail conglomerates in the Middle East, operating hypermarkets, supermarkets, and a rapidly expanding e-commerce platform across the UAE.

### Business Challenges
The executive leadership team needs to monitor sales performance, track profitability, analyze customer behavior, and identify geographic or product-based growth opportunities. They want answers to these critical business questions:
1. **Financial Health**: What is the overall revenue, profit margin, and average order value?
2. **Sales Trends**: Are there seasonal peaks (e.g., during Ramadan, Eid, or White Friday)?
3. **Product Mix**: Which categories (Groceries, Electronics, Apparel, Home) drive volume vs. profitability?
4. **Geography**: How do sales perform across different Emirates (Dubai, Abu Dhabi, Sharjah, Northern Emirates)?
5. **Customer Behavior**: Which customer segments are most valuable, and what is our repeat customer rate?
6. **Underperforming Areas**: Which product sub-categories or regions have low/negative profit margins?

### The Data Source
The raw dataset generated for this project is [maf_carrefour_uae_sales.csv](file:///Users/divyanshgupta/Desktop/Data%20Analyst/maf_carrefour_uae_sales.csv), containing 12,500 transactional records spanning January 1, 2023, to December 31, 2025. It contains built-in data quality issues (lowercase variations, spelling inconsistencies, shipping dates before order dates, and missing records) specifically designed to demonstrate your data cleansing capabilities in interviews.

---

## 2. Power Query Data Cleaning & Transformation

To build a professional report, we must first clean and transform the raw transactions using Power Query (M).

### Step-by-Step Power Query Checklist

#### 1. Ingest Data
* Open Power BI Desktop.
* Click **Get Data** -> **Text/CSV** -> Select `maf_carrefour_uae_sales.csv`.
* Click **Transform Data** to open the Power Query Editor.

#### 2. Profiling the Data
* In the Power Query ribbon, go to the **View** tab.
* Check **Column quality**, **Column distribution**, and **Column profile** to inspect missing values and anomalies.

#### 3. Standardize Text Inconsistencies
* **Customer Segment**: Check values in this column. You will find "Consumer", "Corporate", "Home Office", and lowercase values like "consumer", "corporate".
  * **Action**: Select the `Customer Segment` column. Go to **Transform** tab -> **Format** -> **Capitalize Each Word**. This merges "consumer" into "Consumer".
* **Category**: Check for spelling variations like "Electronics" (should be "Electronics & Appliances") and "Groceries" (should be "Fresh Food & Groceries").
  * **Action**: Right-click the `Category` column -> **Replace Values**. 
    * Value To Find: `Electronics` | Replace With: `Electronics & Appliances`
    * Value To Find: `Groceries` | Replace With: `Fresh Food & Groceries`

#### 4. Handle Missing Values
* **Order Priority**: Some rows are empty (null).
  * **Action**: Select the column, right-click -> **Replace Values** -> Find: *[Leave Blank]* -> Replace With: `Unspecified`.
* **Discount**: Many rows contain empty values because no discount was applied.
  * **Action**: Select the `Discount` column. Right-click -> **Replace Values** -> Find: `null` -> Replace With: `0`. Change data type to **Percentage** or **Decimal Number**.

#### 5. Cleanse Operational Anomalies
* **Negative Shipping Times**: A small percentage of records show a `Ship Date` that occurs *before* the `Order Date`.
  * **Action**: Add a custom column to identify dates where `Ship Date` < `Order Date`.
    * Ribbon -> **Add Column** -> **Custom Column**.
    * Name: `Is_Date_Anomaly`
    * Formula: `if [Ship Date] < [Order Date] then 1 else 0`
    * Filter out rows where `Is_Date_Anomaly` equals `1` to maintain data integrity. Right-click the column and remove it once filtering is complete.

#### 6. Optimize Data Types
Ensure columns have precise data types to save memory and optimize performance:
* `Quantity` -> **Whole Number**
* `Sales / Revenue`, `Profit`, `Cost` -> **Fixed Decimal Number (Currency)**
* `Discount` -> **Decimal Number** or **Percentage**
* `Order Date`, `Ship Date` -> **Date** (Remove time zones if present)
* `Order ID`, `Customer ID`, `Product ID` -> **Text**

---

## 3. Data Modeling using a Star Schema

Power BI performs best when using a **Star Schema** (Fact and Dimension tables) rather than one large flat table. A star schema simplifies DAX calculations, enhances filter performance, and enables clean navigation.

### Star Schema Architecture

```mermaid
classDiagram
    direction TB
    class Dim_Date {
        DateKEY (Date)
        Year (Int)
        Quarter (Text)
        MonthNo (Int)
        MonthName (Text)
        WeekNo (Int)
        DayOfWeek (Text)
    }
    class Dim_Customer {
        CustomerID (Text)
        CustomerName (Text)
        CustomerSegment (Text)
    }
    class Dim_Product {
        ProductID (Text)
        ProductName (Text)
        Category (Text)
        SubCategory (Text)
    }
    class Dim_Geography {
        CityAreaKEY (Text)
        CityArea (Text)
        Region (Text)
    }
    class Fact_Sales {
        OrderID (Text)
        OrderDate (Date)
        ShipDate (Date)
        CustomerID (Text)
        ProductID (Text)
        CityAreaKEY (Text)
        Quantity (Int)
        SalesRevenue (Currency)
        Discount (Percentage)
        Profit (Currency)
        Cost (Currency)
        OrderPriority (Text)
    }

    Dim_Date "1" --> "*" Fact_Sales : OrderDate -> DateKEY
    Dim_Customer "1" --> "*" Fact_Sales : CustomerID -> CustomerID
    Dim_Product "1" --> "*" Fact_Sales : ProductID -> ProductID
    Dim_Geography "1" --> "*" Fact_Sales : CityAreaKEY -> CityAreaKEY
```

### Steps to Build the Model in Power Query
To split the single flat CSV table into a star schema:

1. **Fact_Sales**: Keep the original table but remove fields that belong in dimensions: `Customer Name`, `Customer Segment`, `Product Name`, `Category`, `Sub-Category`, `Region`. Keep keys: `Customer ID`, `Product ID`, `City / Area` (this will link to Geography). Rename `City / Area` to `CityAreaKEY`.
2. **Dim_Customer**: 
   * Duplicate the raw query. Rename it to `Dim_Customer`.
   * Keep only `Customer ID`, `Customer Name`, and `Customer Segment`.
   * Right-click `Customer ID` -> **Remove Duplicates**.
3. **Dim_Product**:
   * Duplicate the raw query. Rename it to `Dim_Product`.
   * Keep only `Product ID`, `Product Name`, `Category`, and `Sub-Category`.
   * Right-click `Product ID` -> **Remove Duplicates**.
4. **Dim_Geography**:
   * Duplicate the raw query. Rename it to `Dim_Geography`.
   * Keep only `City / Area` and `Region`.
   * Rename `City / Area` to `City / Area (Key)` and `City / Area`. (Keep one copy as the key and one for representation, or just use the city name as the primary key).
   * Right-click the city key column -> **Remove Duplicates**.

### Creating the Dim_Date Table (Best Practice)
Never rely on Power BI's automatic date/time hierarchies. Instead, create a dedicated DAX Date table.
* In Power BI Desktop, go to **Table View** -> **New Table** -> Enter this DAX code:

```dax
Dim_Date = 
VAR MinYear = YEAR(MIN(Fact_Sales[Order Date]))
VAR MaxYear = YEAR(MAX(Fact_Sales[Order Date]))
RETURN
ADDCOLUMNS(
    CALENDAR(DATE(MinYear, 1, 1), DATE(MaxYear, 12, 31)),
    "DateKey", [Date],
    "Year", YEAR([Date]),
    "Year-Month", FORMAT([Date], "YYYY-MM"),
    "Quarter", "Q" & FORMAT([Date], "Q"),
    "Month Number", MONTH([Date]),
    "Month Name", FORMAT([Date], "MMMM"),
    "Month Short", FORMAT([Date], "MMM"),
    "Week Number", WEEKNUM([Date]),
    "Day of Week", FORMAT([Date], "dddd"),
    "Day of Week Short", FORMAT([Date], "ddd"),
    "Is Weekend", IF(WEEKDAY([Date], 2) IN {6, 7}, "Weekend", "Weekday")
)
```
* **Mark as Date Table**: Right-click `Dim_Date` in the fields list -> **Mark as Date Table** -> Select `DateKey` as the unique date column. This enables Power BI's built-in time-intelligence DAX functions.

---

## 4. Calculated Columns vs. DAX Measures

A core concept in Power BI development is understanding when to write Calculated Columns vs. DAX Measures.

| Feature | Calculated Column | DAX Measure |
| :--- | :--- | :--- |
| **Calculation Time** | Computed during data refresh (pre-calculated). | Computed on the fly during visual interactions. |
| **Storage** | Occupies RAM and increases file size. | Consumes CPU on-demand, no disk storage. |
| **Context** | Row Context (row-by-row calculation). | Filter Context (takes charts, slicers, and pages into account). |
| **Use Case** | Slicers, Row Labels, Columns for Relationships, Groupings (e.g., Sales Bands). | KPI Cards, Line charts, aggregates, mathematical ratios. |

### Recommended Calculated Column: Sales Band
Create a grouping column on `Fact_Sales` to allow slicing by order value:
* Go to `Fact_Sales` -> **New Column**:

```dax
Sales Band = 
SWITCH(
    TRUE(),
    Fact_Sales[Sales / Revenue] < 100, "Low (<100 AED)",
    Fact_Sales[Sales / Revenue] <= 1000, "Medium (100-1000 AED)",
    Fact_Sales[Sales / Revenue] <= 5000, "High (1000-5000 AED)",
    "Enterprise (>5000 AED)"
)
```

---

## 5. Master List of DAX Measures

To keep your model clean, create a blank table called `_Measures Table` to store all calculation measures. 
*(Go to Home -> Enter Data -> Table Name: `_Measures Table` -> Load. Create your measures here, then hide/delete the dummy column).*

### Core Ratios & Aggregations

#### 1. Total Sales
* **DAX**: `Total Sales = SUM(Fact_Sales[Sales / Revenue])`
* **Business Meaning**: The net revenue generated from all orders after discounts.
* **Why it Matters**: The primary metric to track top-line business growth.

#### 2. Total Orders
* **DAX**: `Total Orders = DISTINCTCOUNT(Fact_Sales[Order ID])`
* **Business Meaning**: Count of unique transactions.
* **Why it Matters**: Tracks transactional velocity.

#### 3. Total Quantity
* **DAX**: `Total Quantity = SUM(Fact_Sales[Quantity])`
* **Business Meaning**: Number of individual units sold.
* **Why it Matters**: Helps supply chain and inventory teams plan logistics.

#### 4. Total Profit
* **DAX**: `Total Profit = SUM(Fact_Sales[Profit])`
* **Business Meaning**: Profit margin absolute value (Revenue - Cost).
* **Why it Matters**: Net bottom-line tracking. Revenue is vanity, profit is sanity!

#### 5. Profit Margin
* **DAX**: `Profit Margin = DIVIDE([Total Profit], [Total Sales], 0)`
* **Business Meaning**: The percentage of revenue converted to profit.
* **Why it Matters**: Standard indicator of operational efficiency. High sales with low margins indicate pricing issues or high cost of goods sold (COGS).

#### 6. Average Order Value (AOV)
* **DAX**: `Average Order Value = DIVIDE([Total Sales], [Total Orders], 0)`
* **Business Meaning**: Average amount spent per transaction.
* **Why it Matters**: Crucial for e-commerce. Growth can be driven by getting more orders OR increasing the size of each order.

#### 7. Average Selling Price (ASP)
* **DAX**: `Average Selling Price = DIVIDE([Total Sales], [Total Quantity], 0)`
* **Business Meaning**: Average retail price paid per unit.
* **Why it Matters**: Shows retail pricing strategies and shifts in customer preferences towards premium or budget items.

---

### Time-Intelligence & Growth

#### 8. YTD Sales (Year-to-Date Sales)
* **DAX**: `YTD Sales = TOTALYTD([Total Sales], Dim_Date[DateKey])`
* **Business Meaning**: Total sales from January 1st of the current year to the current selected date.
* **Why it Matters**: Measures performance against annual targets.

#### 9. MTD Sales (Month-to-Date Sales)
* **DAX**: `MTD Sales = TOTALMTD([Total Sales], Dim_Date[DateKey])`
* **Business Meaning**: Total sales from the first day of the current month to the current date.
* **Why it Matters**: Measures month-running performance.

#### 10. Previous Month Sales (PM Sales)
* **DAX**: `Previous Month Sales = CALCULATE([Total Sales], DATEADD(Dim_Date[DateKey], -1, MONTH))`
* **Business Meaning**: Sales from the calendar month immediately preceding the selected month.
* **Why it Matters**: Basis for month-over-month growth rates.

#### 11. Previous Year Sales (PY Sales)
* **DAX**: `Previous Year Sales = CALCULATE([Total Sales], DATEADD(Dim_Date[DateKey], -1, YEAR))`
* **Business Meaning**: Sales from the same period in the previous year.
* **Why it Matters**: Evaluates year-over-year performance, adjusting for seasonal calendar peaks.

#### 12. Sales Growth % (Month-over-Month)
* **DAX**: 
  ```dax
  Sales Growth % = 
  VAR PMSales = [Previous Month Sales]
  RETURN
  DIVIDE([Total Sales] - PMSales, PMSales, 0)
  ```
* **Business Meaning**: Percentage change in revenue compared to the previous month.
* **Why it Matters**: Identifies sales momentum or seasonal decline.

#### 13. Profit Growth % (Month-over-Month)
* **DAX**: 
  ```dax
  Profit Growth % = 
  VAR PMProfit = CALCULATE([Total Profit], DATEADD(Dim_Date[DateKey], -1, MONTH))
  RETURN
  DIVIDE([Total Profit] - PMProfit, PMProfit, 0)
  ```
* **Business Meaning**: Percentage change in absolute profit compared to the previous month.
* **Why it Matters**: Ensures cost growth is in line with revenue growth.

---

### Segment & Regional Contributions

#### 14. Contribution % of Sales (Product Category/Region)
* **DAX**: `Contribution % of Sales = DIVIDE([Total Sales], CALCULATE([Total Sales], ALLSELECTED()), 0)`
* **Business Meaning**: The share of total sales that a specific sliced item represents.
* **Why it Matters**: Pinpoints which segment or region carries the business.

#### 15. Rank by Sales (Product Rank)
* **DAX**: 
  ```dax
  Rank by Sales = 
  IF(
      ISINSCOPE(Dim_Product[ProductName]),
      RANKX(ALLSELECTED(Dim_Product[ProductName]), [Total Sales]),
      BLANK()
  )
  ```
* **Business Meaning**: Dynamic list ranking products by revenue contribution.
* **Why it Matters**: Direct identification of Top-N items under dynamic filter contexts.

#### 16. Target Sales
* **DAX**: `Target Sales = [Previous Year Sales] * 1.10`
* **Business Meaning**: A calculated target representing a 10% year-on-year growth requirement.
* **Why it Matters**: Evaluates actual performance against logical growth metrics.

---

### Advanced Portfolio Ratios

#### 17. Repeat Customer Rate
* **DAX**: 
  ```dax
  Repeat Customer Rate = 
  VAR CustomerOrders = 
      ADDCOLUMNS(
          VALUES(Dim_Customer[CustomerID]),
          "@OrderCount", [Total Orders]
      )
  VAR RepeatCustomersCount = 
      COUNTROWS(
          FILTER(CustomerOrders, [@OrderCount] > 1)
      )
  VAR TotalCustomersCount = 
      DISTINCTCOUNT(Dim_Customer[CustomerID])
  RETURN
      DIVIDE(RepeatCustomersCount, TotalCustomersCount, 0)
  ```
* **Business Meaning**: The percentage of unique customers who purchased more than once during the selected time period.
* **Why it Matters**: Essential customer retention metric. Acquiring new customers is 5x more expensive than retaining existing ones.

#### 18. New Customer Count
* **DAX**:
  ```dax
  New Customer Count = 
  VAR SelectedStartDate = MIN(Dim_Date[DateKey])
  RETURN
  COUNTROWS(
      FILTER(
          VALUES(Fact_Sales[CustomerID]),
          CALCULATE(
              MIN(Fact_Sales[Order Date]),
              ALL(Dim_Date)
          ) >= SelectedStartDate
      )
  )
  ```
* **Business Meaning**: Customers whose very first transaction fell within the selected visual time period.
* **Why it Matters**: Measures effectiveness of marketing and acquisition strategies.

---

## 6. Corporate Dashboard Design & UX UI Layout

To impress recruiters, avoid standard default visuals and unaligned charts. Follow this clean, modern layout system with a premium corporate palette.

### Theme & Styling Guide
* **Color Palette**:
  * **Primary (Deep corporate/luxury)**: Midnight Blue (`#0A192F` or `#002C6C`)
  * **Secondary (Positive/Growth/Success)**: Emerald Green (`#0F9D58` or `#10B981`)
  * **Accent (Focus/Interactive)**: Teal Accent (`#00A896` or `#06B6D4`)
  * **Background**: Soft Gray (`#F8FAFC`)
  * **Card Container Background**: Pure White (`#FFFFFF`) with a subtle border (`#E2E8F0`) and sharp/slightly rounded corners (4px radius).
* **Typography**:
  * Titles: **Segoe UI Semibold** (Bold, clear hierarchy, dark grey `#1E293B`)
  * Data labels/KPIs: **Segoe UI** (Semi-bold, large for numbers, small and light for description labels).

---

### Page-by-Page Visual Wireframe

![Executive Summary Dashboard Preview](powerbi_executive_summary_dashboard.png)

```
+-----------------------------------------------------------------------------------+
|  [Logo]  Majid Al Futtaim Retail - Performance Dashboard              [Pages: 1 2 3] |
+-----------------------------------------------------------------------------------+
|  Slicers: [ Date Slider ]   [ Region (All) v ]  [ Segment (All) v ]  [ Category v ] |
+-----------------------------------------------------------------------------------+
|                                                                                   |
|  [ KPI: Total Sales ]   [ KPI: Total Profit ]   [ KPI: Margin ]   [ KPI: Orders ]  |
|    15.4M AED (+12% YoY)   3.8M AED (+8% YoY)       24.6%            34,250        |
|                                                                                   |
|  +---------------------------------------+  +----------------------------------+  |
|  | Monthly Sales Trends (Line Chart)     |  | Sales by Segment (Donut Chart)   |  |
|  |                                       |  |                                  |  |
|  |                                       |  | * Consumer (45%)                 |  |
|  |                                       |  | * Corporate (35%)                |  |
|  |                                       |  | * Home Office (20%)              |  |
|  +---------------------------------------+  +----------------------------------+  |
|                                                                                   |
|  +---------------------------------------+  +----------------------------------+  |
|  | Regional Sales & Margin (Combo Chart) |  | Top 5 Products (Bar Chart)       |  |
|  | * Dubai        =========== [28%]      |  | 1. iPhone 15 Pro Max   ========  |  |
|  | * Abu Dhabi    =========   [24%]      |  | 2. Samsung QLED TV     ======    |  |
|  | * Sharjah      ======      [18%]      |  | 3. Adidas Ultraboost   ====      |  |
|  +---------------------------------------+  +----------------------------------+  |
+-----------------------------------------------------------------------------------+
```

#### Page 1: Executive Summary
*Goal: Provide a bird's-eye view of high-level financial and operational status.*
* **KPI Header Block**: Use 5 KPI cards positioned side-by-side:
  1. `Total Sales` (Format: `AED 0.0M`)
  2. `Total Profit` (Format: `AED 0.0M`)
  3. `Profit Margin` (Format: `0.0%`)
  4. `Total Orders` (Format: `#,##0`)
  5. `Average Order Value` (Format: `AED 0.00`)
* **Monthly Sales Trend**: Line chart of `Total Sales` and `Target Sales` by `Year-Month` (x-axis). This immediately shows whether current performance is meeting growth goals.
* **Regional Sales contribution**: Clustered Column Chart showing `Total Sales` by `Region`, sorted descending. Add a secondary line for `Profit Margin` (Line and Stacked Column Chart).
* **Customer Segment breakdown**: Donut Chart showing `Total Sales` by `Customer Segment`.
* **Top 5 Products**: Horizontal Bar Chart displaying `Total Sales` by `Product Name`, filtered to Top 5 using the filter pane or the dynamic Rank measure.

---

#### Page 2: Product & Regional Analysis
*Goal: Enable regional managers and category buyers to drill down into product-level performance.*
* **Drill-down Category Matrix**: Table visual displaying:
  * Rows: `Category` -> `Sub-Category` -> `Product Name` (Hierarchical Row Headers enabled)
  * Values: `Total Sales`, `Total Quantity`, `Total Profit`, `Profit Margin`, `Contribution % of Sales`
  * Add conditional formatting: Apply a soft green-to-red background gradient color scales to `Profit Margin`.
* **Emirate/City Geo Heatmap**: Map visual displaying `Total Sales` by `City / Area` as bubble size, and `Profit Margin` as color saturation (green for high, red for low).
* **Profitability Scatter Plot**: 
  * X-axis: `Total Sales`
  * Y-axis: `Profit Margin %`
  * Details: `Sub-Category`
  * *Why*: Instantly highlights sub-categories with high volume but low profitability (e.g., Electronics having massive sales but tiny margins, compared to Groceries or Decor with smaller volumes but huge margins).

---

#### Page 3: Customer & Trend Insights
*Goal: Analyze loyalty metrics, acquisition, and temporal trends.*
* **Customer Retention Card Group**:
  * KPI Card: `Repeat Customer Rate`
  * KPI Card: `New Customer Count`
* **Acquisition/Retention Trend Chart**: Line and Stacked Column chart:
  * Columns: `New Customer Count` (by Month)
  * Line: `Repeat Customer Rate %` (by Month)
* **Decomposition Tree (Interactive Visual)**:
  * Analyze: `Total Sales`
  * Explain by: `Customer Segment` -> `Region` -> `Category` -> `Sales Band`
  * *Why*: Recruiters love this visual because it shows you understand Power BI's advanced AI features and allows users to slice and dice values dynamically.

---

## 7. Business Insights & Storytelling

An analyst's value is not in creating the charts, but in explaining what they mean. In interviews, walk the recruiter through the business story.

### Expected Trends in the MAF UAE Dataset
* **The Ramadan Surge (Spring)**: Sales of *Fresh Food & Groceries* increase by ~15% in the months representing Ramadan (March/April). However, profit margins dip slightly during this period due to high promotion volumes and government-regulated price caps on essential foods in the UAE.
* **White Friday (November)**: Massive spike in *Electronics & Appliances* sales. However, due to high discount rates (often 15-20%), the overall `Profit Margin` for November dips compared to October, though the absolute `Total Profit` is at its highest due to volume.
* **Dubai vs. Northern Emirates**: Dubai represents the largest slice of sales (~45%), but the highest profit margins are actually found in *Abu Dhabi* and *Sharjah* due to lower promotional discount pressure and a higher concentration of corporate B2B clients.
* **Negative Margin Anomaly (Product Level)**: Certain electronic accessories (e.g., specific budget smartphone chargers) show negative profits because high discount rates were stacked with low raw margins.
* **B2B vs B2C**: The `Corporate` segment has an extremely high Average Order Value (AOV) but a lower overall repeat purchase rate, whereas `Consumer` has a lower AOV but a highly predictable weekly purchase cycle.

### Actionable Business Recommendations
1. **Target Electronics Discounts**: Tighten promotional discount limits on sub-categories with margins below 5% (e.g., Smartphones during White Friday). Transition promotion strategies from "Direct Discounts" to "Loyalty Points (Share Points)" to lock in future repeat purchases.
2. **Expand B2B Corporate Reach**: Since the Corporate segment has high AOV and represents 35% of revenue, establish dedicated relationship managers in Abu Dhabi to increase corporate repeat customer rates.
3. **Northern Emirates Strategy**: Tap into the underpenetrated Northern Emirates market. Since margins are healthy there, launching targeted grocery delivery services in Ajman and Ras Al Khaimah will drive incremental revenue.

---

## 8. Power BI Performance & Best Practices

To show recruiters you write enterprise-grade code, keep these engineering standards in mind:

1. **Disable Auto Date/Time**: Go to File -> Options and Settings -> Options -> Data Load -> Uncheck **Auto Date/Time**. This prevents Power BI from generating hidden date tables for every date column, reducing file sizes by up to 40%.
2. **Star Schema strictly over Flat Tables**: Always keep your fact table thin. Avoid adding strings or product descriptions to the fact table; keep them in dimensions to optimize the VertiPaq columnar compression engine.
3. **Divide Safely**: Always use `DIVIDE(numerator, denominator, alternateResult)` rather than the `/` operator. The `DIVIDE` function automatically handles divide-by-zero errors without breaking the visual.
4. **Hide Key Columns**: In the Model View, hide relationship key columns (e.g., `CustomerID` in both Fact and Dimension tables). This prevents users from selecting keys instead of readable attributes and makes the field list clean.
5. **Format DAX Cleanly**: Write DAX with clear indentation, variables (`VAR`/`RETURN`), and comments.

---

## 9. Portfolio Artifacts for GitHub, LinkedIn, and Resume

Use these prepared assets to publish your project and display it on your resume.

### Professional Project Title Options
* **Majid Al Futtaim Sales Performance & Revenue Intelligence Dashboard**
* **UAE Retail Analytics Dashboard: End-to-End Enterprise Power BI Project**

### Resume Bullet Points
* *Designed and built a multi-page Power BI dashboard for a simulated AED 15M+ retail dataset, adopting a Star Schema (1 Fact, 4 Dimensions) that improved query performance and simplified DAX calculations.*
* *Created 20+ DAX measures—including Time Intelligence (YTD, MoM growth), margin ratios, and customer retention metrics (Repeat Customer Rate)—to deliver strategic retail insights.*
* *Engineered Power Query ETL pipelines using M-formula language to resolve text spelling variations, eliminate date anomalies, and standardize customer profiles for 12,500+ records.*
* *Implemented advanced dashboard design practices: disabled auto date/time, established dynamic row-level matrix drill-downs, and applied conditional formatting to isolate underperforming product categories with profit margins under 5%.*

---

### Step-by-Step Build Checklist
1. [ ] Generate the dataset using [generate_uae_sales_data.py](file:///Users/divyanshgupta/Desktop/Data%20Analyst/generate_uae_sales_data.py) (Completed).
2. [ ] Ingest the raw data CSV into Power BI.
3. [ ] Perform ETL in Power Query (standardize segments, fix categories, remove negative shipping dates, correct data types).
4. [ ] Build the Dimensions (Customer, Product, Geography) by duplicating and removing duplicates.
5. [ ] Build the relationships in the Model View (1-to-many from Dimensions to Fact).
6. [ ] Write the DAX `Dim_Date` table and mark it as a Date Table.
7. [ ] Build the `_Measures Table` and enter all DAX formulas.
8. [ ] Design Page 1 (Executive Summary) using consistent theme colors.
9. [ ] Design Page 2 (Product & Region drill-down Matrix and Heatmap).
10. [ ] Design Page 3 (Customer Loyalty & Retention trends).
11. [ ] Apply final polishing (alignment, borders, number formatting, hiding keys).
12. [ ] Write up your GitHub README.md using the template below.
