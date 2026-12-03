# Data note

## Source
- **Dataset:** "Laptops Price Dataset" by Juan Merino Bermejo, on Kaggle:
  https://www.kaggle.com/datasets/juanmerinobermejo/laptops-price-dataset
- **Collected from:** pccomponentes.com, a Spanish electronics retailer. Listings of new and refurbished laptops with their specs and selling price in euros.
- **License:** Apache 2.0, which allows use with attribution.
- **How I got it:** downloaded the CSV from the Kaggle page.
- **Real or synthetic:** real retail listings. It is a single snapshot; the source does not give the date the listings were collected.
- **Personal data:** none. Every row describes a product, not a person.

## Rows and columns
| | Rows | Columns |
|---|---|---|
| Original file from Kaggle | 2,160 | 12 |
| `data/laptops_clean.csv` (in this repo) | 2,058 | 12 |

Columns: `Laptop` (full listing name), `Status` (New / Refurbished), `Brand`, `Model` (product line), `CPU`, `RAM` (GB), `Storage` (GB), `Storage type`, `GPU`, `Screen` (inches), `Touch` (Yes / No), `Final Price` (€, the target).

**The file in this repo is already cleaned.** The fixes below were applied to the original Kaggle file to produce it. `model.ipynb` starts from the cleaned file.

## Problems the file hid, and what I did about each

**1. Blanks in `GPU` that didn't mean "missing" (1,370 rows).**
63% of laptops had no GPU listed. A blank here means no separate graphics card was listed, not that the value is unknown. 14 of those laptops had a dedicated card written in their name but not in the `GPU` column (for example an ASUS ROG Flow with an RTX 4050 and seven laptops with an MX 350). I copied those cards into `GPU` and labeled the remaining 1,356 as `Integrated`.
*This is an assumption, not a recorded value.* It is supported by three checks:
- the store lists dedicated cards when present;
- none of the remaining processors is a model that needs a separate card;
- the prices fit (median about €770 for integrated, against about €1,700 for dedicated).

If a listing left out its card, the model would underprice it.

**2. A zero that meant missing (1 row).**
One Alurin laptop showed `Storage = 0`, and its name listed no specs at all. I dropped it, because there was nothing to recover the value from.

**3. Blank `Storage type` (41 rows).**
These names don't say SSD, eMMC or hard drive. Some older 500 GB and 1 TB models may be hard disks, so I dropped the rows rather than guess. They were mostly cheap or older machines (median price €551, against €1,032 overall), so the model doesn't cover laptops with an unlisted storage type.

