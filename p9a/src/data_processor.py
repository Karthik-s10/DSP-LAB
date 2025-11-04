import pandas as pd
from typing import Dict, List
from .pii_classifier import PIIClassifier
from .data_types import DataType, DataState, PIIType

class DataProcessor:
    def __init__(self):
        self.classifier = PIIClassifier()

    def process_file(self, file_path: str, context: str = "") -> Dict:
        """Process a data file and return classification results"""
        try:
            # Read the file (assuming CSV for this example)
            df = pd.read_csv(file_path, comment='#')
            
            # Initialize results
            results = {
                "data_type": self.classifier.classify_data_type(df),
                "data_state": self.classifier.determine_data_state(context),
                "pii_found": [],
                "total_records": len(df),
                "columns_analyzed": list(df.columns)
            }
            
            # Analyze each column for PII
            for column in df.columns:
                # Convert column to string and concatenate all values
                text_data = " ".join(df[column].astype(str))
                pii_detected = self.classifier.detect_pii(text_data)
                
                if pii_detected:
                    results["pii_found"].append({
                        "column": column,
                        "pii_types": [{"type": pii[0].value, "example": pii[1]} 
                                    for pii in pii_detected]
                    })
            
            return results
            
        except Exception as e:
            return {
                "error": str(e),
                "status": "failed"
            }

    def generate_report(self, results: Dict) -> str:
        """Generate a human-readable report from the results"""
        report = []
        report.append("=== PII Data Classification Report ===\n")
        
        # Basic Information
        report.append(f"Data Type: {results.get('data_type', 'Unknown').value}")
        report.append(f"Data State: {results.get('data_state', 'Unknown').value}")
        report.append(f"Total Records: {results.get('total_records', 0)}")
        report.append(f"\nColumns Analyzed: {', '.join(results.get('columns_analyzed', []))}\n")
        
        # PII Information
        report.append("=== PII Information ===")
        if results.get("pii_found"):
            for pii_info in results["pii_found"]:
                report.append(f"\nColumn: {pii_info['column']}")
                report.append("PII Types Found:")
                for pii_type in pii_info["pii_types"]:
                    report.append(f"  - {pii_type['type']}")
        else:
            report.append("\nNo PII detected in the analyzed data.")
        
        return "\n".join(report)