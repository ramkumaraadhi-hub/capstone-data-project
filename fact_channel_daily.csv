# Capstone Project – Marketing ROI & Budget Reallocation
### Part A – Problem Framing

## 1. Business Objective
The objective is to maximize total revenue generated from marketing spends while staying within a fixed monthly budget. The company uses multiple channels such as Search, Paid Social, Email, Referral and Organic. The goal is to identify high-performing channels and reallocate spending to maximize revenue efficiency.

## 2. North Star Metric
**Incremental Revenue per ₹ Spent**

This metric directly measures how effectively marketing investment converts into revenue. It is simple, interpretable and aligns with business growth.

## 3. Supporting KPIs
1. ROAS (Revenue / Spend)
2. CAC Proxy (Spend / Orders)
3. Conversion Rate (Sessions → Orders)
4. Revenue per Session
5. AOV (Average Order Value)
6. Discount Rate
7. Gross vs Net Revenue
8. New vs Returning Customer Share
9. Attributed Revenue (Last Touch)
10. Channel-wise Spend Share %
11. Channel-wise Revenue Share %
12. CPC, CTR, CVR

## 4. Attribution Rule
**Last-Touch Attribution**

Each order is attributed to the most recent session from the user. That session’s channel and campaign receive 100% credit for the revenue. This is simple, industry-standard and matches typical e-commerce behaviour.

## 5. Stakeholder Questions
1. Which channels generate the highest revenue per ₹ spent?
2. Which campaigns are wasting budget?
3. How do conversion rates differ across devices, city tiers, and new vs returning users?
4. Which channels should receive more budget next month?
5. How does attributed ROAS differ from blended ROAS?
6. Based on regression models, which channels have highest marginal impact?
7. What is the expected revenue impact after reallocating the budget?

--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

## 1. Project Overview + North Star

This project analyses 7 months of e‑commerce marketing data (July 2025 – January 2026) to diagnose channel performance, identify wasted spend, build an attribution model, estimate incremental revenue using regression, and recommend a revenue‑maximizing budget plan for the next month.

**North Star Metric:**  
**Incremental Revenue per ₹ Spent (ROAS)**  
This metric directly reflects the efficiency of each rupee invested and aligns with the goal of maximizing revenue under a fixed budget.

---

## 2. Attribution Method Used

**Last‑Touch Attribution**  
Each order is attributed fully (100%) to the channel and campaign of the **most recent session** before purchase.

Reasons for choosing this method:
- Industry‑standard for e‑commerce
- Easy to operationalize
- Avoids multi‑touch complexity
- Matches typical user journey behavior (search → click → convert)

Attributed metrics generated:
- Attributed revenue by channel & campaign  
- Attributed orders  
- Attributed ROAS / CAC  
- Channel spend share vs revenue share  

---

## 3. How to Run ETL End‑to‑End

The ETL pipeline is fully implemented in `etl/etl_pipeline.py`.

### **Steps to run ETL:**

1. Place all raw data files inside:
   ```
   /data_raw/
   ```
2. Run the ETL script:
   ```bash
   python etl/etl_pipeline.py
   ```
3. The script:
   - Loads raw CSV + JSON files
   - Cleans & standardises channel/category fields
   - Deduplicates sessions, spend logs and orders
   - Joins sessions → orders → order_items → products
   - Attributes revenue to campaigns/channels
   - Builds curated fact tables
   - Generates derived KPIs (ROAS, CAC, CVR, RPS)
   - Saves final curated datasets into:
     ```
     /data/
     ```

No manual intervention is required after running the script.

---

## 4. Curated Outputs Generated

After ETL runs successfully, the following curated datasets are created:

### **1. fact_sessions.csv**
- One row per session  
- Fields: session info, device, channel, purchase flag, order_id, net revenue, is_new_user, etc.

### **2. fact_campaign_daily.csv**
- One row per date per campaign  
- Fields: spend, clicks, impressions, attributed sessions/orders/revenue, CPC, CTR, CVR, ROAS, CAC, etc.

### **3. fact_channel_daily.csv**
- One row per date per channel  
- Fields: total spend, total attributed revenue, orders, day‑of‑week, promo flag, trend index

### **4. Additional Output (from analysis notebook)**
- `top_categories_by_channel.csv` (used for View 4 – Segments & Opportunities)

---

## 5. Dashboard Tool Used + How to Open It

**Tool:** Tableau Desktop  
**File:**  
```
/dashboard/Marketing_ROI_Dashboard.twbx
```

### Contains 4 mandatory dashboard views:
1. **Executive Summary**
2. **Channel & Campaign Performance**
3. **Attribution vs Regression**
4. **Segments & Opportunities**

### How to open:
1. Install Tableau Desktop or Tableau Public.
2. Double‑click `.twbx` file.  
3. Ensure `/data` curated files exist alongside the workbook (Tableau will auto‑connect).

---

## 6. Repository Structure (for reference)

```
├── README.md
├── data_raw/            # Raw input files
├── data/                # Curated outputs from ETL
│   ├── fact_sessions.csv
│   ├── fact_campaign_daily.csv
│   ├── fact_channel_daily.csv
│   └── top_categories_by_channel.csv
├── etl/
│   └── etl_pipeline.py
├── analysis/
│   └── analysis.ipynb
├── dashboard/
│   └── Marketing_ROI_Dashboard.twbx
└── final_story/
    └── Decision_Memo.pdf
```

---

## 7. Author
**Ram Kumar V**  