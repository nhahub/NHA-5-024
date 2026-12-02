CREATE EXTERNAL DATA SOURCE GoldLake
WITH (LOCATION = 'https://aqua1storage.dfs.core.windows.net/gold');
GO

-- Dimensions
CREATE VIEW dbo.dim_crop AS
SELECT * FROM OPENROWSET(BULK 'dim_crop', DATA_SOURCE = 'GoldLake', FORMAT = 'DELTA') AS r;
GO
CREATE VIEW dbo.dim_date AS
SELECT * FROM OPENROWSET(BULK 'dim_date', DATA_SOURCE = 'GoldLake', FORMAT = 'DELTA') AS r;
GO
CREATE VIEW dbo.dim_governorate AS
SELECT * FROM OPENROWSET(BULK 'dim_governorate', DATA_SOURCE = 'GoldLake', FORMAT = 'DELTA') AS r;
GO
CREATE VIEW dbo.dim_source AS
SELECT * FROM OPENROWSET(BULK 'dim_source', DATA_SOURCE = 'GoldLake', FORMAT = 'DELTA') AS r;
GO

-- Facts
CREATE VIEW dbo.fact_crop_national AS
SELECT * FROM OPENROWSET(BULK 'fact_crop_national', DATA_SOURCE = 'GoldLake', FORMAT = 'DELTA') AS r;
GO
CREATE VIEW dbo.fact_water_usage AS
SELECT * FROM OPENROWSET(BULK 'fact_water_usage', DATA_SOURCE = 'GoldLake', FORMAT = 'DELTA') AS r;
GO

-- KPIs
CREATE VIEW dbo.KPI1_Water_Productivity AS
SELECT * FROM OPENROWSET(BULK 'KPI1_Water_Productivity', DATA_SOURCE = 'GoldLake', FORMAT = 'DELTA') AS r;
GO
CREATE VIEW dbo.KPI3_Reporting_Coverage AS
SELECT * FROM OPENROWSET(BULK 'KPI3_Reporting_Coverage', DATA_SOURCE = 'GoldLake', FORMAT = 'DELTA') AS r;
GO
CREATE VIEW dbo.KPI4_Crop_Water_Share AS
SELECT * FROM OPENROWSET(BULK 'KPI4_Crop_Water_Share', DATA_SOURCE = 'GoldLake', FORMAT = 'DELTA') AS r;
GO
CREATE VIEW dbo.KPI5_YOY_Water_Use_Change AS
SELECT * FROM OPENROWSET(BULK 'KPI5_YOY_Water_Use_Change', DATA_SOURCE = 'GoldLake', FORMAT = 'DELTA') AS r;
GO
