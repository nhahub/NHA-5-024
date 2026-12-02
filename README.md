# AquaAgri Egypt 💧🌾

An end-to-end **data engineering** project that analyzes **irrigation water use vs. crop production** in Egypt. It is built on Azure with a **Bronze → Silver → Gold (medallion)** architecture and ends with Power BI dashboards.

> DEPI – AI, Data Science and Microsoft Engineering Track · Final Project · Team 24

![AquaAgri Egypt – Project Infographic](docs/AquaAgri_Infographic.png)

---

## 📌 Problem Statement

Egypt faces growing pressure on its water resources, and agriculture is the largest consumer. Data about irrigation, crop production and climate is scattered across different sources and formats, which makes it hard to measure how efficiently water is used.

This project brings those sources into one pipeline and answers questions such as:

- How productive is water use for each crop (production per unit of water)?
- Which crops take the biggest share of irrigation water?
- How does water use change year over year?
- Which governorates and years are missing data (reporting coverage)?

---

## 🏗️ Architecture

![Architecture](docs/architecture.png)

| Layer | Tool | Purpose |
|-------|------|---------|
| Ingestion & orchestration | Azure Data Factory | Copy pipelines, failure alert |
| Storage | ADLS Gen2 | `bronze`, `silver`, `gold` containers |
| Transformation | Azure Databricks (PySpark, Delta Lake) | Cleaning and star-schema modeling |
| Serving | Azure Synapse Analytics (serverless SQL) | Views over the Gold layer |
| Visualization | Power BI | Interactive dashboards |

---

## 📂 Data Sources

| Source | Dataset | Origin |
|---|---|---|
| FAOSTAT | `Production_Crops_Livestock_E_All_Data_(Normalized).csv` | Official FAOSTAT website, Crops and livestock products domain |
| CAPMAS | Annual Bulletin of Irrigation and Water Resources Statistics (PDFs, 2016 to 2020) | Official CAPMAS Egypt website |
| Climate and Kaggle | Temperature and precipitation datasets; water usage and crop datasets | Kaggle and open climate data portals |
---

## 🔄 ADF Pipelines

**1. `PL_Bronze_to_Silver_Faostat`** – copies the FAOSTAT file into the pipeline. If the copy fails, a Web activity sends a failure alert.

![PL_Bronze_to_Silver_Faostat](Pipelines/PL_Bronze_to_Silver_Faostat.png)

**2. `PL_Test_Databricks`** – triggers the Databricks job that runs the transformation notebooks.

![PL_Test_Databricks](Pipelines/PL_Test_Databricks.png)

**3. `PL_Load_Gold_to_Synapse`** – loads the Gold dimensions, facts and KPI tables so they can be served through Synapse.

![PL_Load_Gold_to_Synapse 1](Pipelines/PL_Load_Gold_to_Synapse_1.png)
![PL_Load_Gold_to_Synapse 2](Pipelines/PL_Load_Gold_to_Synapse_2.png)

---

## ⭐ Gold Layer (Star Schema)

| Type | Tables |
|------|--------|
| **Dimensions** | `dim_crop`, `dim_date`, `dim_governorate`, `dim_source` |
| **Facts** | `fact_water_usage`, `fact_crop_national` |
| **KPIs** | `KPI1_Water_Productivity`, `KPI3_Reporting_Coverage`, `KPI4_Crop_Water_Share`, `KPI5_YOY_Water_Use_Change` |

The Gold tables are stored as **Delta** folders in ADLS Gen2 and exposed in Synapse through SQL views (`synapse/sql/02_gold_views.sql`).

---

## 📊 Dashboards

The Power BI report (`powerbi/AquaAgri.pbix`) has three pages:

### Overview
![Overview](powerbi/dashboard%20screenshots/Overview.png)

### Crop Analysis
![Crop Analysis](powerbi/dashboard%20screenshots/Crop%20Analysis.png)

### Governorate Analysis
![Governorate Analysis](powerbi/dashboard%20screenshots/Governorate%20Analysis.png)

---

## 💡 Key Insights

- **Water use is concentrated in a few governorates.** Beheira (24.1bn m³), Sharqia (21.7bn), Dakahlia (18.9bn), Kafr El-Sheikh (17.3bn) and Minya (15.3bn) are the top five water users, while Cairo, Suez and Port Said use almost none.
- **Rice, maize and wheat are the heaviest water consumers.** Maize (41bn m³), rice (35bn) and wheat (28bn) lead water usage by crop. Maize and wheat also appear among the top five crops by production.
- **Sugar cane leads on both production and yield.** It has the highest production (78bn) and the highest yield per hectare (524.6K kg/ha), followed by sugar beet (55bn production, 268.15K kg/ha).
- **Water use changed noticeably between 2016 and 2019.** Total water use fell from 43.5bn m³ in 2016 to 36.3bn in 2018, then rose to 40.2bn in 2019. The year with the lowest rainfall (2017, 13 mm on average) was followed by a jump in rainfall in 2018 (56 mm) and the lowest water use in the period.
- **Rainfall varies widely across governorates.** Alexandria (128 mm) and Kafr El-Sheikh (114 mm) receive the most, while Aswan (1.6 mm) and Luxor (2.9 mm) receive the least.
- **Overall figures:** 200bn m³ of water used and 432bn of total production across 185 crops, which gives a water productivity of 227.97.

---

## 🗂️ Repository Structure

```
NHA-5-024/
├── adf/                 # Azure Data Factory: pipelines, datasets, linked services
├── databricks/          # PySpark notebooks (bronze → silver → gold)
├── synapse/             # Synapse workspace config and SQL scripts
│   └── sql/             # 02_gold_views.sql
├── powerbi/             # AquaAgri.pbix + dashboard screenshots
├── Pipelines/           # Screenshots of the ADF pipelines
├── docs/                # Summary, documentation, presentation, architecture diagram
└── README.md
```

---

## 📄 Documentation

- 📘 [Full documentation](docs/documentation.pdf)
- 📝 [Project summary](docs/Summary.pdf)
- 🎤 [Presentation](docs/Presentation.pptx)

---

## 🚀 How to Reproduce

1. Create an Azure Storage account (ADLS Gen2) with three containers: `bronze`, `silver`, `gold`.
2. Upload the source files (FAOSTAT, CAPMAS) to `bronze`.
3. Import the pipelines, datasets and linked services from `adf/` into Azure Data Factory, and update the linked services with your own storage account and Databricks workspace.
4. Run the notebooks in `databricks/` (or the Databricks job triggered by `PL_Test_Databricks`) to build Silver and Gold.
5. Run `PL_Load_Gold_to_Synapse`, then create the views with `synapse/sql/02_gold_views.sql`.
6. Open `powerbi/AquaAgri.pbix` and point it to your Synapse serverless SQL endpoint.

> ⚠️ No keys, tokens or connection strings are stored in this repo. Add your own credentials in Azure.

---

## 👥 Team

| Name |
|------|
| Ahmed Sameh Elkholy |
| Mahmoud Hassan Soliman |
| Nada Sami Salem |
| Nour Amr Saad |
