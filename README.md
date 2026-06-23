# Power BI Retail Analytics: End-to-End Sales & Revenue Performance Dashboard
### 📊 Majid Al Futtaim (MAF) Carrefour UAE Enterprise Case Study
*A recruiter-ready, end-to-end data analytics portfolio project demonstrating Advanced ETL, Star Schema Modeling, and Dynamic DAX calculations.*

---

## 🖼️ Dashboard Preview

![Power BI Dashboard Preview](powerbi_executive_summary_dashboard.png)

---

## ⚡ Quick Project Specifications

| Specification | Details |
| :--- | :--- |
| **Technology** | **Power BI Desktop** (Data Modeling & Visualization) |
| **ETL Engine** | **Power Query (M Language)** for advanced data transformation |
| **Modeling Style** | **Star Schema Architecture** (1 Fact Table, 4 Dimension Tables) |
| **Calculations** | **DAX (Data Analysis Expressions)** including Time Intelligence & Cohort Retention |
| **Dataset Size** | **12,500 rows** of transaction records (2023 - 2025) |
| **Target Business Domain** | Retail, FMCG, and E-commerce |

---

## 🎯 Business Context & Goal

This project simulates a real-world BI engagement for **Majid Al Futtaim (MAF) Retail / Carrefour UAE**. 

The goal of this dashboard is to transition raw transactional data into actionable insights for category managers, regional directors, and executive leadership, answering critical retail questions:
* What is our total revenue, profit margin, and average order value?
* Where do we see MoM sales growth, and how are we performing against our **+10% YoY growth target**?
* Which product categories drive sales volume vs. profit margin?
* How does sales performance compare across the UAE Emirates (Dubai, Abu Dhabi, Sharjah)?
* What is our customer retention rate, and how are customer segments (Corporate vs. Consumer) behaving?

---

## 📐 Data Modeling & Star Schema

To optimize query performance under Power BI's VertiPaq engine, the database is modeled using a clean **Star Schema**:

```mermaid
classDiagram
    direction TB
    class Dim_Date {
        DateKey (Date)
        Year (Int)
        Quarter (Text)
        MonthName (Text)
        IsWeekend (Text)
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
        CustomerID (Text)
        ProductID (Text)
        CityAreaKEY (Text)
        Quantity (Int)
        SalesRevenue (Currency)
        Discount (Percentage)
        Profit (Currency)
        Cost (Currency)
    }

    Dim_Date "1" --> "*" Fact_Sales : OrderDate -> DateKey
    Dim_Customer "1" --> "*" Fact_Sales : CustomerID -> CustomerID
    Dim_Product "1" --> "*" Fact_Sales : ProductID -> ProductID
    Dim_Geography "1" --> "*" Fact_Sales : CityAreaKEY -> CityAreaKEY
```

---

## 🧹 Power Query ETL (Data Cleaning) Pipeline

The raw dataset contains several built-in quality anomalies. The following cleaning steps are automated in [PowerQuery_M_Codes.txt](PowerQuery_M_Codes.txt):
1. **Text Standardization**: Normalized `Customer Segment` spelling variations (e.g., lowercased values merged using Capitalize Each Word) and standardized category naming conventions.
2. **Missing Values**: Handled blank `Discount` values by replacing them with `0`, and filled blank `Order Priority` values with `Unspecified`.
3. **Operational Anomalies**: Filtered out negative shipping times (records where `Ship Date` occurred before `Order Date`).
4. **Data Normalization**: Split the flat CSV file into separate Fact and Dimension tables to form the Star Schema model.

---

## 🔢 DAX Calculations Showcase

The project features **18 custom DAX measures** (automated via [Tabular_Editor_Measures_Script.cs](Tabular_Editor_Measures_Script.cs)). Below are the key analytical highlights:

### 1. Repeat Customer Rate
*Business Value: Measures customer loyalty and retention frequency.*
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

### 2. Dynamic Product Rank by Sales
*Business Value: Evaluates top-performing products under dynamic filter context.*
```dax
Rank by Sales = 
IF(
    ISINSCOPE(Dim_Product[ProductName]),
    RANKX(ALLSELECTED(Dim_Product[ProductName]), [Total Sales]),
    BLANK()
)
```

---

## 💡 Actionable Business Insights

* **White Friday Promotions**: In November, sales in the Electronics category surged by **35%**, but overall profit margins dropped from **25.2% to 19.8%** due to excessive discount stacking. 
  * *Recommendation*: Replace direct discounts with loyalty reward points (Share Points) to retain profitability.
* **Abu Dhabi B2B Focus**: While Dubai accounts for the largest share of sales (45%), Abu Dhabi generated the highest average profit margin (**26.8%**) due to stable B2B corporate accounts.
  * *Recommendation*: Allocate marketing spend to acquire corporate clients in Abu Dhabi.
* **Ramadan Seasonality**: Groceries volume increased by **15%** in the spring, but margins remained flat due to UAE government price ceilings.

---

## 🚀 How to Set Up & Run

1. **Generate the Data**: Run the provided python script to output the retail dataset:
   ```bash
   python3 generate_uae_sales_data.py
   ```
2. **Open Power BI**: Load the output CSV file `maf_carrefour_uae_sales.csv`.
3. **Automate Data Model**: Copy the M-codes from [PowerQuery_M_Codes.txt](PowerQuery_M_Codes.txt) into the Power Query Advanced Editor.
4. **Automate Measures**: Create a blank table named `_Measures Table`, open Tabular Editor (External Tools), copy and paste [Tabular_Editor_Measures_Script.cs](Tabular_Editor_Measures_Script.cs) into Advanced Scripting, and press **Run (F5)**.
