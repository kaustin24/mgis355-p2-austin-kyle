# Disclosure note

**Agent used:** Claude (Anthropic) Opus 5.5, throughout the project.

## What the agent did
- Profiled the raw file and found most of the data problems described in data.md.
- Wrote the cleaning code and helped draft the checkpoint proposal.
- Wrote the code in `model.ipynb` and `app.py` from my decisions.
- Drafted `data.md`, `model_card.md`, `verification.md`, `README.md` and this note.
- Set up `requirements.txt` with pinned versions and tested that the notebook and app run on a clean install.

## What I did
- Searched for a topic that would allow for strong analysis, while at the same time not being overcomplicated. I originally spent a lot of time trying to focus on electrcity data supporting datacenters.
- Chose the topic, the dataset and the business decision: a pricing analyst setting list prices.
- Made the modeling decisions: keep GPU and treat blanks as integrated graphics; drop rows with a blank storage type; exclude `Laptop` as an ID; keep `Model` out after the leakage check; choose MAE and the random forest, because my goal is accuracy on most laptops rather than on rare expensive ones.
- Ran every notebook and the app myself, checked the outputs against the expected numbers, and reviewed the app tab by tab.
- Edited the proposal and these documents into my own words.
- verified that the agent wrote code that was similar to what we walked through in lecture.

## Where I overrode the agent
- **Split:** it proposed an 80/20 split with `random_state=355`. I changed it to 70/30 with `random_state=42`, matching how we split data in class.
- **Blank storage types:** it proposed filling them (eMMC for small drives, "Unknown" for the rest). I chose to drop those 41 rows instead of guessing.
- **Extra split check:** it proposed a second split by product line as a robustness check. I cut it as unnecessary for this project.
- **Notebook structure:** I had it move the cleaning out of the model notebook and remove references to class sessions, so the written analysis is about this project only.
- **Datasets:** I turned down its first several dataset suggestions as too far from what I wanted.

## Where it was wrong, and how I caught it
- **GPUs recovered from laptop names.** The agent first told me 3 laptops had a dedicated GPU in the name but a blank GPU column. When I asked whether names could be used to fill GPU values, it rechecked and found **14**: its first search pattern had missed the MX and Radeon cards.
- **The target definition.** The agent described `Final Price` as the price "after any discount shown on the site." When I asked what that sentence meant, it admitted it had never verified this; it had assumed it from the column name. I removed the claim.
- **App prediction:** while testing, a refurbished laptop with an RTX 4090 and 16 GB of RAM was priced at about €1,100. No laptop like that exists in the data, since every RTX 4090 laptop has at least 32 GB. The app now warns when a spec combination never appeared in training.
