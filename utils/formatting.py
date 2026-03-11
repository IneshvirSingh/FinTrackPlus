def format_inr(amount: float) -> str:
    """Format number as Indian Rupees with lakh/crore pattern"""
    if amount is None:
        return "₹0"
    amount = float(amount)
    
    # Split into integer and decimal
    integer_part, _, decimal_part = f"{amount:.2f}".partition(".")
    
    # Indian digit grouping
    if len(integer_part) > 3:
        last3 = integer_part[-3:]
        rest = integer_part[:-3]
        groups = []
        while len(rest) > 2:
            groups.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.insert(0, rest)
        integer_part = ",".join(groups) + "," + last3
    
    return f"₹{integer_part}.{decimal_part}"

