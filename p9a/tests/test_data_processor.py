import unittest
import os
from src.data_processor import DataProcessor
from src.data_types import DataType, DataState

class TestDataProcessor(unittest.TestCase):
    def setUp(self):
        self.processor = DataProcessor()
        self.sample_data_path = os.path.join('data', 'sample_data.csv')
        
    def test_file_processing(self):
        # Test processing of sample data file
        results = self.processor.process_file(
            self.sample_data_path,
            context="Data being processed from the database"
        )
        
        # Check basic structure of results
        self.assertIn('data_type', results)
        self.assertIn('data_state', results)
        self.assertIn('pii_found', results)
        self.assertIn('total_records', results)
        self.assertIn('columns_analyzed', results)
        
        # Verify data classification
        self.assertEqual(results['data_type'], DataType.STRUCTURED)
        self.assertEqual(results['data_state'], DataState.IN_USE)
        
        # Check if PII was detected
        self.assertTrue(len(results['pii_found']) > 0)
        
    def test_report_generation(self):
        # Process sample data
        results = self.processor.process_file(
            self.sample_data_path,
            context="Data stored in the database"
        )
        
        # Generate report
        report = self.processor.generate_report(results)
        
        # Verify report content
        self.assertIsInstance(report, str)
        self.assertIn("PII Data Classification Report", report)
        self.assertIn("Data Type:", report)
        self.assertIn("Data State:", report)
        self.assertIn("Total Records:", report)
        self.assertIn("PII Information", report)
        
    def test_error_handling(self):
        # Test with non-existent file
        results = self.processor.process_file(
            "non_existent_file.csv",
            context="Data being processed"
        )
        
        # Verify error handling
        self.assertIn('error', results)
        self.assertEqual(results['status'], 'failed')

if __name__ == '__main__':
    unittest.main()