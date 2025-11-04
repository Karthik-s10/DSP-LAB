import re
from typing import Dict, List, Tuple
from .data_types import DataType, DataState, PIIType

class PIIClassifier:
    def __init__(self):
        self.patterns = {
            PIIType.EMAIL: r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            PIIType.PHONE: r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            PIIType.SSN: r'\b\d{3}-\d{2}-\d{4}\b',
            PIIType.CREDIT_CARD: r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b'
        }

    def classify_data_type(self, data: any) -> DataType:
        """Determine if data is structured or unstructured"""
        if isinstance(data, (dict, list)) or hasattr(data, 'columns'):
            return DataType.STRUCTURED
        return DataType.UNSTRUCTURED

    def detect_pii(self, text: str) -> List[Tuple[PIIType, str]]:
        """Detect PII elements in the given text"""
        pii_found = []
        
        # Check for each PII pattern
        for pii_type, pattern in self.patterns.items():
            matches = re.finditer(pattern, text)
            for match in matches:
                pii_found.append((pii_type, match.group()))
        
        # Add basic name detection (assuming capitalized words are names)
        name_pattern = r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b'
        names = re.finditer(name_pattern, text)
        for name in names:
            pii_found.append((PIIType.NAME, name.group()))
        
        return pii_found

    def determine_data_state(self, context: str) -> DataState:
        """Determine the state of the data based on context"""
        context = context.lower()
        
        if any(word in context for word in ['send', 'transmit', 'transfer']):
            return DataState.IN_TRANSIT
        elif any(word in context for word in ['store', 'save', 'database']):
            return DataState.AT_REST
        else:
            return DataState.IN_USE