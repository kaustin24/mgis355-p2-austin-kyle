# What should this laptop list for?

A random-forest model and Streamlit app that suggest a list price for a new or refurbished laptop from its specs, for a pricing analyst at an IT reseller.

- **App:** _paste the Streamlit URL here_
- **Video:** _paste the video link here_

## Files
| File | What it is |
|---|---|
| `app.py` | The Streamlit app. It loads `model.joblib` and never retrains. |
| `model.ipynb` | Load, check, split, fit, evaluate; saves `model.joblib`; verification steps at the end. |
| `model.joblib` | The trained model the app loads. |
| `data/laptops_clean.csv` | Cleaned laptop listings (2,058 rows). The cleaning is described in `data.md`. |
| `model_card.md` · `data.md` · `verification.md` · `disclosure.md` | Model card, data note, verification log, disclosure note. |
| `requirements.txt` | Package versions (Python 3.14). |

## Run locally
```
pip install -r requirements.txt
jupyter notebook model.ipynb      # Run All: rebuilds model.joblib
streamlit run app.py
```

Kyle Austin · MGIS 355 · Fall 2026
Streamlit Dashboard link: https://austin-kyle-laptop-price.streamlit.app/
