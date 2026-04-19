RULES = {
    "uber": "Travel",
    "lyft": "Travel",
    "mcdonalds": "Food",
    "starbucks": "Food",
    "walmart": "Shopping",
    "amazon": "Shopping",
    "electric": "Bills",
    "water": "Bills",
    "internet": "Bills",
    "netflix": "Entertainment"
}

def auto_categorize(description):
    if not description:
        return "Other"
    
    desc_lower = description.lower()
    for keyword, category in RULES.items():
        if keyword in desc_lower:
            return category
    
    return "Other"
