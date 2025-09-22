import re
def dealer_showroom(complainant_dealership,complainant_showroom,complainee_dealership):
    warnings = []      
    if complainant_dealership == "Select Complainant Dealership":
        warnings.append("Please Select Your Dealership.")
    if complainant_showroom == "Select Complainant Showroom":
        warnings.append("Please Select Your Showroom.")
    if complainee_dealership == "Select Complainee Dealership":
        warnings.append("Select a Valid Dealership, if Unknown, Select X.")
    return warnings

def is_valid_pan(pan: str):
    """Basic validation for Indian PAN card format (5 letters, 4 digits, 1 letter)."""
    return bool(re.fullmatch(r"[A-Z]{5}[0-9]{4}[A-Z]{1}", pan.upper()))

def is_valid_aadhar(aadhar: str):
    """Basic validation for Indian Aadhar number format (12 digits)."""
    return bool(re.fullmatch(r"^\d{12}$",aadhar))

def is_valid_contact_number(contact_number):
    """Basic validation for contact number (10-15 digits, optional +)."""
    return  bool(re.fullmatch(r"^\+?\d{10}",contact_number))
def is_valid_pin(code):
    """Basic validation for PIN code(6 digit)."""
    return  bool(re.fullmatch(r"^\d{6}",code))

def parse_float(input_str: str) -> float | None:
    """Convert input string to float, return None if empty or invalid."""
    try:
        return float(input_str)
    except (ValueError, TypeError):
        return None
