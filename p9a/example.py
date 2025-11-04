from src.data_processor import DataProcessor
import os
import pandas as pd

def main():
    # Initialize the data processor
    processor = DataProcessor()
    
    # Get the absolute path to the sample data
    sample_data_path = os.path.join(os.path.dirname(__file__), 'data', 'sample_data.csv')
    
    print(f"Analyzing file: {sample_data_path}\n")
    
    # Process the file with a context
    results = processor.process_file(
        file_path=sample_data_path,
        context="Data stored in the database"
    )
    
    # Generate and print the report
    report = processor.generate_report(results)
    print(report)
    
    # Display some example masked PII data
    if results.get('pii_found'):
        print("\nExample of masked PII data:")
        df = pd.read_csv(sample_data_path, comment='#')
        for column_info in results['pii_found']:
            column = column_info['column']
            print(f"\nColumn: {column}")
            print(f"First few values (masked):")
            for value in df[column].head():
                from src.utils import mask_pii
                print(f"  Original: {value}")
                print(f"  Masked  : {mask_pii(str(value))}")

if __name__ == "__main__":
    main()