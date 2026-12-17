
import re

# Each rule is a tuple (category, keywords). The rules are checked in
# order, so more specific categories must come before general ones.
DEFAULT_RULES = [
    ("salary", ["salary", "payroll", "wage", "wages", "bonus",
                "paycheck"]),
    ("rent", ["rent", "landlord", "mortgage"]),
    ("groceries", ["grocery", "groceries", "supermarket", "bakery",
                   "aldi", "lidl", "rewe", "edeka", "tesco"]),
    ("eating out", ["restaurant", "cafe", "coffee", "lunch", "dinner",
                    "pizza", "burger", "takeaway"]),
    ("entertainment", ["cinema", "movie", "movies", "netflix",
                       "spotify", "concert", "game", "games"]),
    ("transport", ["bus", "tram", "metro", "train", "taxi", "uber",
                   "fuel", "petrol", "ticket", "tickets"]),
    ("utilities", ["electricity", "water", "internet", "phone",
                   "utilities"]),
    ("health", ["pharmacy", "doctor", "dentist", "clinic", "medicine"]),
    ("shopping", ["clothes", "clothing", "shoes", "amazon"]),
]
FALLBACK_CATEGORY = "other"


class Categoriser:
    

    def __init__(self, rules=None) -> None:
        if rules is None:
            rules = DEFAULT_RULES
        self.compiled = []
        for category, keywords in rules:
            pattern = (r"(^|[^a-z])(" + "|".join(keywords)
                       + r")([^a-z]|$)")
            self.compiled.append((category, re.compile(pattern, re.I)))

    def suggest(self, description: str) -> str:
        """Return the first matching category, or "other"."""
        for category, pattern in self.compiled:
            if pattern.search(description):
                return category
        return FALLBACK_CATEGORY

    def categories(self) -> list:
        """Return all category names (used to fill the GUI dropdown)."""
        names = []
        for category, pattern in self.compiled:
            names.append(category)
        names.append(FALLBACK_CATEGORY)
        return names
