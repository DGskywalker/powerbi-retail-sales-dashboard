// ======================================================================================
// TABULAR EDITOR C# SCRIPT FOR AUTOMATED MEASURE CREATION
// ======================================================================================
//
// Purpose: Automatically generates all 18+ DAX measures needed for this project
//          with proper formatting, folder locations, and descriptions.
//
// How to use this script in Power BI via Tabular Editor:
// 1. In Power BI Desktop, navigate to "External Tools" -> click "Tabular Editor".
// 2. In Tabular Editor, click the "Advanced Scripting" tab (usually on the right/top).
// 3. Paste this entire C# script into the Advanced Scripting editor.
// 4. In Power BI, make sure you have already created a blank table named "_Measures Table"
//    (Home -> Enter Data -> Name: _Measures Table -> Load).
// 5. Press F5 or click the green "Run Script" button in Tabular Editor.
// 6. Click File -> Save (Ctrl+S) inside Tabular Editor to save changes back to Power BI.
// 7. Close Tabular Editor and return to Power BI. All measures will be created!

var measuresTable = Model.Tables["_Measures Table"];
if (measuresTable == null) {
    // Fallback: search for any table containing "Measure" in its name
    measuresTable = Model.Tables.FirstOrDefault(t => t.Name.Contains("Measure"));
}

if (measuresTable != null) {
    // Helper function to create/overwrite a measure
    Action<string, string, string, string, string> AddMe = (name, dax, format, desc, displayFolder) => {
        // Delete existing if it exists
        var existing = measuresTable.Measures[name];
        if (existing != null) {
            existing.Delete();
        }
        
        var m = measuresTable.AddMeasure(name);
        m.Expression = dax;
        m.FormatString = format;
        m.Description = desc;
        m.DisplayFolder = displayFolder;
    };

    // --- 1. CORE RATIOS & AGGREGATIONS ---
    string folderCore = "1. Core Metrics";
    AddMe("Total Sales", "SUM(Fact_Sales[Sales / Revenue])", "AED #,##0.00", "Total revenue generated after discounts.", folderCore);
    AddMe("Total Orders", "DISTINCTCOUNT(Fact_Sales[Order ID])", "#,##0", "Total count of unique transactions.", folderCore);
    AddMe("Total Quantity", "SUM(Fact_Sales[Quantity])", "#,##0", "Total units sold.", folderCore);
    AddMe("Total Profit", "SUM(Fact_Sales[Profit])", "AED #,##0.00", "Total net profit.", folderCore);
    AddMe("Profit Margin", "DIVIDE([Total Profit], [Total Sales], 0)", "0.0%", "Profit as a percentage of sales.", folderCore);
    AddMe("Average Order Value", "DIVIDE([Total Sales], [Total Orders], 0)", "AED #,##0.00", "Average revenue per order.", folderCore);
    AddMe("Average Selling Price", "DIVIDE([Total Sales], [Total Quantity], 0)", "AED #,##0.00", "Average price per unit.", folderCore);

    // --- 2. TIME-INTELLIGENCE & TARGETS ---
    string folderTime = "2. Time Intelligence";
    AddMe("YTD Sales", "TOTALYTD([Total Sales], Dim_Date[DateKey])", "AED #,##0.00", "Year-to-date sales.", folderTime);
    AddMe("MTD Sales", "TOTALMTD([Total Sales], Dim_Date[DateKey])", "AED #,##0.00", "Month-to-date sales.", folderTime);
    AddMe("Previous Month Sales", "CALCULATE([Total Sales], DATEADD(Dim_Date[DateKey], -1, MONTH))", "AED #,##0.00", "Sales from the previous calendar month.", folderTime);
    AddMe("Previous Year Sales", "CALCULATE([Total Sales], DATEADD(Dim_Date[DateKey], -1, YEAR))", "AED #,##0.00", "Sales from the same period in the previous year.", folderTime);
    AddMe("Sales Growth %", "VAR PMSales = [Previous Month Sales]\nRETURN\nDIVIDE([Total Sales] - PMSales, PMSales, 0)", "0.0%", "Month-over-month sales growth rate.", folderTime);
    AddMe("Profit Growth %", "VAR PMProfit = CALCULATE([Total Profit], DATEADD(Dim_Date[DateKey], -1, MONTH))\nRETURN\nDIVIDE([Total Profit] - PMProfit, PMProfit, 0)", "0.0%", "Month-over-month profit growth rate.", folderTime);
    AddMe("Target Sales", "[Previous Year Sales] * 1.10", "AED #,##0.00", "Growth target set at 10% YoY based on previous year's performance.", folderTime);

    // --- 3. BUSINESS RATIOS & ANALYTICS ---
    string folderBiz = "3. Business Analytics";
    AddMe("Contribution % of Sales", "DIVIDE([Total Sales], CALCULATE([Total Sales], ALLSELECTED()), 0)", "0.0%", "Percentage contribution of a category or region to total sales.", folderBiz);
    AddMe("Rank by Sales", "IF(ISINSCOPE(Dim_Product[ProductName]), RANKX(ALLSELECTED(Dim_Product[ProductName]), [Total Sales]), BLANK())", "#,##0", "Rank of products based on sales.", folderBiz);
    AddMe("Repeat Customer Rate", "VAR CustomerOrders = ADDCOLUMNS(VALUES(Dim_Customer[CustomerID]), \"@OrderCount\", [Total Orders])\nVAR RepeatCustomersCount = COUNTROWS(FILTER(CustomerOrders, [@OrderCount] > 1))\nVAR TotalCustomersCount = DISTINCTCOUNT(Dim_Customer[CustomerID])\nRETURN DIVIDE(RepeatCustomersCount, TotalCustomersCount, 0)", "0.0%", "Percentage of customers with more than 1 transaction.", folderBiz);
    AddMe("New Customer Count", "VAR SelectedStartDate = MIN(Dim_Date[DateKey])\nRETURN COUNTROWS(FILTER(VALUES(Fact_Sales[CustomerID]), CALCULATE(MIN(Fact_Sales[Order Date]), ALL(Dim_Date)) >= SelectedStartDate))", "#,##0", "Number of new customers acquired during the selected period.", folderBiz);

    Info("Success! Created 18 measures in '" + measuresTable.Name + "' grouped into display folders.");
} else {
    Error("Failed: A table named '_Measures Table' was not found in your model. Please create this blank table first before running the script.");
}
