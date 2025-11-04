# Privacy-Preserving Techniques Healthcare Demo (Streamlit)

A comprehensive Streamlit demo app that demonstrates and compares four major privacy-preserving techniques on synthetic healthcare data:

1. **k-Anonymity** - Ensures each record is indistinguishable from at least k-1 others
2. **l-Diversity** - Extends k-anonymity by ensuring diversity in sensitive attributes
3. **t-Closeness** - Ensures sensitive attribute distributions match overall distribution
4. **Differential Privacy** - Provides mathematical privacy guarantees through controlled noise

## Requirements

- Python 3.8+

## Installation & Running

Install dependencies and run:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt; streamlit run app.py
```

Or simply:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Usage

1. **Select Privacy Technique**: Choose from k-Anonymity, l-Diversity, t-Closeness, or Differential Privacy
2. **Configure Parameters**: 
   - For k-Anonymity: Set the k value (minimum group size)
   - For l-Diversity: Set k and l values (minimum distinct sensitive values)
   - For t-Closeness: Set k and t values (maximum distribution distance)
   - For Differential Privacy: Set epsilon (privacy budget)
3. **Adjust Dataset**: Control sample size and random seed
4. **Compare Results**: View side-by-side comparison of original vs anonymized data
5. **Analyze Risk**: Review privacy metrics and information loss

## Features

- Interactive parameter tuning
- Real-time anonymization
- Risk analysis and metrics
- Detailed explanations of each technique
- Side-by-side data comparison
- Educational information about pros/cons of each method

## Dataset

The app generates synthetic healthcare data including:
- Patient demographics (age, gender, location)
- Medical information (disease, treatment date)
- Identifiers (patient ID, name, ZIP code)

All data is synthetic and generated randomly for demonstration purposes.