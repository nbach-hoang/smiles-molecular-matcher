# SMILES Molecular Matcher

[Try the app](https://smiles-molecular-matcher.streamlit.app/)

The app ranks candidate molecules against a lead compound using RDKit Morgan fingerprints (ECFP4, 2,048 bits) and Tanimoto similarity. The score measures 2D structural similarity. It does not predict biological activity or docking interactions.

## Example

The default example compares ketoprofen, aspirin and ethanol with ibuprofen. Select **Run Virtual Screening Alignment** to see the rankings.

![Ibuprofen screening results showing ketoprofen, aspirin and ethanol in descending similarity order](docs/rankings.png)

## Run locally

```sh
python -m pip install -r requirements.txt
python -m streamlit run main_script.py
```

GitHub Actions refreshes the screenshot when the app or its dependencies change. To regenerate it locally, install Chrome and Selenium, then run `python scripts/capture_rankings.py`.
