# Verification log

## Traced number 1: the app's default suggestion, €764
**In the app:** the suggested list price for the default laptop: new HP, Intel Core i5, 16 GB RAM, 512 GB SSD, 15.6", integrated graphics, no touchscreen.

**Reproduced in `model.ipynb`, Step 16, by a different route.** The app builds its input row with `pd.get_dummies` and `reindex`. In the notebook I built the row by hand:
- start from all zeros;
- fill in RAM, Storage and Screen;
- switch on only `Brand_HP`, `CPU_Intel Core i5` and `GPU_Integrated`. New, SSD and no touch are the reference values, so they have no column of their own.

**Result:** €764 in the notebook, €764 in the app. **Matched.** This confirms the app sends the model the same columns, in the same order, as training did.

## Traced number 2: the baseline's average miss, €535
**In the app:** the "How good is it?" tab shows the brand + new/refurbished median rule missing by €535.

**Reproduced in `model.ipynb`, Step 17, by a different route.** The app reads this number from the saved results, which Step 8 computed with a dictionary lookup per test row. In the notebook I rebuilt it with a table merge:
- take the training medians by brand and condition;
- join them onto the 618 test rows;
- fill any missing pair with the overall training median;
- average the absolute misses.

**Result:** €534.96 in the notebook, €535 in the app (rounded). **Matched.**

## Leakage check: `Model` (product line)
**Why this feature:** `Model` (for example VivoBook or ThinkPad) is the column I'm most suspicious of. It is known before pricing, so it passes the time test. But it has 112 values and repeats across laptops, so the forest could memorize what each product line sells for instead of learning from the specs.

**Refit with it added** (`model.ipynb`, Step 12, same split): the forest's test MAE went from **€250.91 to €237.43**, a drop of €13.48 (about 5%).

**Which one this is:** a small drop. That fits a feature carrying a little real information, since a ThinkPad and an IdeaPad with the same specs do sell at different prices. It doesn't fit a feature that gives the answer away, which would cut the error dramatically. But no drop, or a small one, is not proof of innocence. Some of the €13 could be memorization of product lines that appear in both training and test.

**Decision:** I kept `Model` out. The gain is small, and a model that relies on product-line names would do worse on new product lines it has never seen. The app also stays simpler for the analyst.

## Not leakage, but excluded: `Laptop` (full name)
The listing name exists before the price is set, so it passes the time test. Its problem is that it's an ID: it's different on every row, so it gives a new laptop no information. It is excluded as an ID posing as a feature, not as leakage.
