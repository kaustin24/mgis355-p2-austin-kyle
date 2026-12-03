# Model card: laptop list-price model

| Field | |
|---|---|
| **Decision and user** | A pricing analyst at an IT reseller sets the list price for each new or refurbished laptop before it goes on sale. This happens once per listing, every time stock comes in. The model suggests a price. If the analyst's planned price is more than €200 away from it, they review the listing before publishing. |
| **Unit of prediction** | One row per laptop listing on PC Componentes. |
| **Target** | `Final Price`: the listed selling price in euros, as recorded on the site. Excludes listings with no specs (1), with an unlisted storage type (41), and extra color copies of the same laptop (60). |
| **Data** | "Laptops Price Dataset" (Kaggle, Apache 2.0), scraped from pccomponentes.com. 2,160 rows, 2,058 after cleaning. A single snapshot with no collection date given. **Real data.** |
| **Features** | All known at prediction time: yes. Status (new/refurbished), Brand, CPU, RAM, Storage, Storage type, GPU, Screen, Touch. Brands, CPUs and GPUs with fewer than 5 training laptops are grouped as "Other". |
| **Excluded on purpose** | `Laptop` (full name): an ID, different on every row, so it would only memorize. `Model` (product line, 112 values): possible memorization. Adding it cut test MAE by only €13, so it stays out (see verification.md). |
| **Split** | Random 70/30 split, `random_state=42`: 1,440 training laptops, 618 test laptops. The listings are a single snapshot with no dates, so there is no time order to respect. Color duplicates were removed first, so no laptop appears in both sets. |
| **Baseline** | Median price for the laptop's brand and condition (from training rows): **€535** average miss. A single average price for everything misses by €710. |
| **Model** | Random forest (300 trees). Test MAE **€251**, a 53% smaller miss than the baseline. RMSE €389. 62% of test laptops priced within €200. Linear regression scored MAE €260, RMSE €366, with 51% within €200. |
| **Metric, cost and threshold** | Every euro of miss costs about the same: overpricing leaves the laptop unsold, underpricing gives away margin. The goal is accuracy on the majority of laptops, so **MAE** is the main metric. A miss over **€200** would change the listed price, so that is the app's review limit. With RMSE as the metric, linear regression would have been chosen, because it avoids some of the forest's large misses on expensive laptops. |
| **Where it is weakest** | **Refurbished laptops:** average miss €324, against €219 for new ones. **Laptops over €2,000:** €527 average miss. **Unusual spec combinations** the model never saw, such as an RTX 4090 with 16 GB RAM; the app warns on these. |
| **Do not use it for** | Second-hand or trade-in values. It learned retail list prices from one store, not what used laptops resell for. Also not for prices outside Spain or the euro, or as an automatic price with no human review. |
| **What would change the recommendation** | If high-end laptops over €2,000 became most of the inventory, big misses would matter more. RMSE would then be the right metric, and linear regression (RMSE €366 against €389) the better model. Separately, if the share of new listings priced within €200 fell below **51%**, linear regression's level, the forest would no longer earn its place and should be retrained or replaced. |
