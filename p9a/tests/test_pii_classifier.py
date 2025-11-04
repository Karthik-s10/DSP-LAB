import unittest
import pandas as pd
from src.pii_classifier import PIIClassifier
from src.data_types import DataType, DataState, PIIType

class TestPIIClassifier(unittest.TestCase):
    def setUp(self):
        self.classifier = PIIClassifier()
        
    def test_data_type_classification(self):
        # Test structured data
        structured_data = pd.DataFrame({'col1': [1, 2, 3]})
        self.assertEqual(self.classifier.classify_data_type(structured_data), DataType.STRUCTURED)
        
        # Test unstructured data
        unstructured_data = "This is some text data"
        self.assertEqual(self.classifier.classify_data_type(unstructured_data), DataType.UNSTRUCTURED)
        
    def test_pii_detection(self):
        test_text = """
        Contact John Doe at john.doe@email.com or 123-456-7890.
        SSN: 123-45-6789
        Credit Card: 4111-1111-1111-1111
        """
        
        pii_found = self.classifier.detect_pii(test_text)
        pii_types = [pii[0] for pii in pii_found]
        
        # Check if all expected PII types are found
        self.assertIn(PIIType.NAME, pii_types)
        self.assertIn(PIIType.EMAIL, pii_types)
        self.assertIn(PIIType.PHONE, pii_types)
        self.assertIn(PIIType.SSN, pii_types)
        self.assertIn(PIIType.CREDIT_CARD, pii_types)
        
    def test_data_state_determination(self):
        # Test in-transit state
        transit_context = "Data being sent to the server"
        self.assertEqual(
            self.classifier.determine_data_state(transit_context),
            DataState.IN_TRANSIT
        )
        
        # Test at-rest state
        rest_context = "Data stored in the database"
        self.assertEqual(
            self.classifier.determine_data_state(rest_context),
            DataState.AT_REST
        )
        
        # Test in-use state
        use_context = "Data being processed"
        self.assertEqual(
            self.classifier.determine_data_state(use_context),
            DataState.IN_USE
        )

if __name__ == '__main__':
    unittest.main()