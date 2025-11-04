import re
import logging
import hashlib
from typing import List, Tuple

def setup_logging():
    """Set up logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def validate_ssn(ssn: str) -> bool:
    """Validate Social Security Number format"""
    pattern = r'^\d{3}-\d{2}-\d{4}$'
    return bool(re.match(pattern, ssn))

def mask_pii(text: str, start_chars: int = 4, end_chars: int = 4) -> str:
    """Mask PII data by keeping only start and end characters"""
    if len(text) <= start_chars + end_chars:
        return '*' * len(text)
    
    visible_start = text[:start_chars]
    visible_end = text[-end_chars:]
    masked_length = len(text) - start_chars - end_chars
    
    return f"{visible_start}{'*' * masked_length}{visible_end}"

def hash_pii(text: str, algorithm: str = 'sha256', truncate: int = 16) -> str:
    """
    Hash PII data using cryptographic hash function
    
    Args:
        text: The text to hash
        algorithm: Hash algorithm to use ('sha256', 'sha512', 'md5')
        truncate: Number of characters to show from hash (default: 16)
    
    Returns:
        Truncated hash string with algorithm prefix
    """
    if not text:
        return ''
    
    # Create hash object based on algorithm
    if algorithm == 'sha256':
        hash_obj = hashlib.sha256()
    elif algorithm == 'sha512':
        hash_obj = hashlib.sha512()
    elif algorithm == 'md5':
        hash_obj = hashlib.md5()
    else:
        hash_obj = hashlib.sha256()  # default
    
    # Hash the text
    hash_obj.update(text.encode('utf-8'))
    hash_hex = hash_obj.hexdigest()
    
    # Return truncated hash with prefix
    return f"{algorithm.upper()}:{hash_hex[:truncate]}"

def hash_pii_full(text: str, algorithm: str = 'sha256') -> str:
    """
    Hash PII data and return full hash (useful for data matching/deduplication)
    
    Args:
        text: The text to hash
        algorithm: Hash algorithm to use ('sha256', 'sha512', 'md5')
    
    Returns:
        Full hash string
    """
    if not text:
        return ''
    
    if algorithm == 'sha256':
        hash_obj = hashlib.sha256()
    elif algorithm == 'sha512':
        hash_obj = hashlib.sha512()
    elif algorithm == 'md5':
        hash_obj = hashlib.md5()
    else:
        hash_obj = hashlib.sha256()
    
    hash_obj.update(text.encode('utf-8'))
    return hash_obj.hexdigest()

def chunk_text(text: str, chunk_size: int = 1000) -> List[str]:
    """Split text into chunks for processing large documents"""
    return [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]

def extract_dates(text: str) -> List[Tuple[str, str]]:
    """Extract dates in various formats from text"""
    patterns = [
        (r'\d{2}/\d{2}/\d{4}', 'MM/DD/YYYY'),
        (r'\d{4}-\d{2}-\d{2}', 'YYYY-MM-DD'),
        (r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}\b', 'Month DD, YYYY')
    ]
    
    dates_found = []
    for pattern, format_desc in patterns:
        matches = re.finditer(pattern, text)
        dates_found.extend([(match.group(), format_desc) for match in matches])
    
    return dates_found