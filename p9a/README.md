# PII Data Classification Project

This project provides tools for identifying and classifying Personally Identifiable Information (PII) in datasets. It can analyze both structured and unstructured data, determine the state of the data (in-transit, at-rest, or in-use), and identify various types of PII elements.

## Features

- Classification of data types (structured/unstructured)
- Detection of data states (in-transit, at-rest, in-use)
- Identification of PII elements including:
  - Names
  - Email addresses
  - Phone numbers
  - Social Security Numbers (SSN)
  - Credit Card numbers
  - Addresses
  - Dates of Birth

## Project Structure

```
project/
├── src/
│   ├── data_processor.py     # Main data processing logic
│   ├── pii_classifier.py     # PII classification implementation
│   ├── data_types.py        # Data type and state definitions
│   └── utils.py             # Utility functions
├── data/
│   └── sample_data.csv      # Sample dataset for testing
├── tests/
│   ├── test_pii_classifier.py
│   └── test_data_processor.py
└── requirements.txt         # Project dependencies
```

## Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Here's a basic example of how to use the PII classifier:

```python
from src.data_processor import DataProcessor

# Initialize the processor
processor = DataProcessor()

# Process a file
results = processor.process_file(
    'path/to/your/data.csv',
    context="Data being processed from database"
)

# Generate and print report
report = processor.generate_report(results)
print(report)
```

## Testing

To run the tests:

```bash
python -m unittest discover tests
```

## License

This project is licensed under the MIT License - see the LICENSE file for details.