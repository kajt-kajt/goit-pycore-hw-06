"""
Contact book internals realisation
"""

from collections import UserDict
from re import fullmatch

############ Field classes hierarchy

class Field:
    """
    Base class for fields in AddressBook. 
    "value" attribute is protected for better control of changes.
    """

    def validate_value(self, value: str) -> str:
        """
        Method for validation and/or normalization of field values.
        General rule - value should be convertible to string.
        It would be a rare situation, but let's check it anyway.
        Subclasses should override it for their type of value.
        Returns sanitized normalized value. Raises ValueError if it is not possible.
        """
        try:
            value_str = str(value)
            return value_str
        except Exception as e:
            input_type = type(value).__name__
            error_msg = f"Field of type {input_type} is not convertible to str, error:\n {e}"
            raise ValueError(error_msg) from e

    def __init__(self, value):
        self._value = self.validate_value(value)

    def __str__(self):
        return str(self._value)

    def __repr__(self):
        return f"{self.__class__.__name__}({str(self._value)})"

    def update(self, new_value):
        """
        Update value of field, but validate it first
        """
        self._value = self.validate_value(new_value)


class Name(Field):
    """
    Class for name entity. Is a mandatory field, so may not be empty.
    """

    def validate_value(self, value: str) -> str:
        value_str = super().validate_value(value)
        if not value or not value_str:
            raise ValueError(f"Name value should not be empty: \"{value}\"")
        return value_str


class Phone(Field):
    """
    Class for phone number entity. Value must be 10 numbers.
    """

    def validate_value(self, value: str) -> str:
        """
        Phone numbers must be 10 numbers
        """
        value_str = super().validate_value(value)
        if not fullmatch(r"\d{10}",value_str):
            error_msg = f"Phone number must be strictly 10 digits, got \"{value_str}\" instead."
            raise ValueError(error_msg)
        return value_str


############ Classes-aggregators for records

class Record:
    """
    Class representing a single record in address book with name and a list of phone numbers.
    """
    def __init__(self, name: str):
        self.name = Name(name)
        self.phones = []

    def __str__(self):
        return f"Contact name: {self.name}, phones: {'; '.join(str(p) for p in self.phones)}"

    def __repr__(self):
        return f"Record({str(self)})"

    def add_phone(self, phone: str):
        """
        Add phone number to list for this record
        """
        self.phones.append(Phone(phone))

    def remove_phone(self, phone: str):
        """
        Remove phone number from list for this record
        """
        self.phones = [phone_record for phone_record in self.phones if str(phone_record) != phone]

    def edit_phone(self, old_phone: str, new_phone: str):
        """
        Find phone number record in the list and update it with new value
        """
        for phone_record in self.phones:
            if str(phone_record) == old_phone:
                phone_record.update(new_phone)

    def find_phone(self, phone: str) -> Phone:
        """
        Find phone number in the list
        """
        result = None
        for phone_record in self.phones:
            if str(phone_record) == phone:
                result = phone_record
                break
        return result


class AddressBook(UserDict):
    """
    Class for address book entity, extends dict, so has its main object in data field.
    Key for the dictionary would be name as str for easier search.
    """
    def add_record(self, record: Record):
        """
        Add record to address book. If such name already exists, record will be rewritten.
        """
        if not isinstance(record, Record):
            error_msg = f"Expecting object of type Record, but got {type(record).__name__} instead."
            raise ValueError(error_msg)
        self.data[str(record.name)] = record

    def find(self, name: str) -> Record:
        """
        Get record by name. Return None if record with such name does not exist.
        """
        return self.data.get(name)

    def delete(self, name:str) -> Record:
        """
        Delete record from address book by name and return it back. 
        Return None if record was not found.
        """
        return self.data.pop(name, None)

