from enum import Enum

class DataType(Enum):
    STRUCTURED = "structured"
    UNSTRUCTURED = "unstructured"

class DataState(Enum):
    IN_TRANSIT = "in-transit"
    AT_REST = "at-rest"
    IN_USE = "in-use"

class PIIType(Enum):
    NAME = "name"
    EMAIL = "email"
    PHONE = "phone"
    SSN = "ssn"
    ADDRESS = "address"
    DOB = "date_of_birth"
    CREDIT_CARD = "credit_card"
    OTHER = "other"