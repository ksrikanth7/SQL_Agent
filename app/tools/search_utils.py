"""
Search pattern utilities for flexible database searching.
Generates multiple variations of search terms to handle case sensitivity,
spacing, and formatting differences.
"""

import re
import logging

logger = logging.getLogger(__name__)


def generate_search_patterns(value: str) -> list[str]:
    """
    Generate all possible search pattern variations for a value.
    
    Single word (e.g., "Arjun"):
    - arjun, Arjun, ARJUN, %arjun%, %Arjun%
    
    Multiple words (e.g., "Arjun Smith"):
    - arjun smith, Arjun Smith, ARJUN SMITH
    - arjun-smith, Arjun-Smith
    - arjun_smith, Arjun_Smith
    - arjunsmith, ArjunSmith
    - %arjun%, %smith%
    """
    patterns = set()
    value = value.strip()
    
    if not value:
        return []
    
    words = value.split()
    
    # Basic case variations
    patterns.add(value.lower())
    patterns.add(value.upper())
    patterns.add(value.title())
    patterns.add(value.capitalize())
    
    # LIKE patterns for partial matching
    patterns.add(f"%{value.lower()}%")
    patterns.add(f"%{value.title()}%")
    patterns.add(f"%{value.upper()}%")
    
    if len(words) > 1:
        # Multi-word variations
        lower_words = [w.lower() for w in words]
        title_words = [w.title() for w in words]
        upper_words = [w.upper() for w in words]
        
        # Hyphen separated
        patterns.add("-".join(lower_words))
        patterns.add("-".join(title_words))
        patterns.add("-".join(upper_words))
        
        # Underscore separated
        patterns.add("_".join(lower_words))
        patterns.add("_".join(title_words))
        patterns.add("_".join(upper_words))
        
        # No separator (concatenated)
        patterns.add("".join(lower_words))
        patterns.add("".join(title_words))  # camelCase-like
        patterns.add("".join(upper_words))
        
        # CamelCase variations
        camel = words[0].lower() + "".join(w.title() for w in words[1:])
        patterns.add(camel)
        
        # PascalCase
        pascal = "".join(w.title() for w in words)
        patterns.add(pascal)
        
        # Individual word LIKE patterns
        for word in words:
            patterns.add(f"%{word.lower()}%")
            patterns.add(f"%{word.title()}%")
    else:
        # Single word - add more LIKE variations
        patterns.add(f"{value.lower()}%")
        patterns.add(f"%{value.lower()}")
    
    return list(patterns)


def extract_search_values(query: str) -> list[str]:
    """
    Extract potential search values from a user query.
    Looks for quoted strings, proper nouns, and capitalized words.
    """
    values = []
    
    # Extract quoted strings
    quoted = re.findall(r'["\']([^"\']+)["\']', query)
    values.extend(quoted)
    
    # Extract capitalized words that might be names/values
    # Skip common words
    skip_words = {
        'what', 'where', 'who', 'when', 'how', 'which', 'find', 'show',
        'get', 'list', 'display', 'give', 'tell', 'from', 'the', 'all',
        'are', 'is', 'was', 'were', 'has', 'have', 'had', 'for', 'with',
        'and', 'or', 'but', 'not', 'this', 'that', 'these', 'those',
        'products', 'orders', 'customers', 'sales', 'items', 'ordered',
        'bought', 'purchased', 'sold', 'by', 'to', 'of', 'in', 'on'
    }
    
    # Find capitalized words that aren't at sentence start
    words = query.split()
    for i, word in enumerate(words):
        # Clean the word
        clean_word = re.sub(r'[^\w]', '', word)
        if clean_word and clean_word[0].isupper() and clean_word.lower() not in skip_words:
            # Check if it's not the first word (sentence start)
            if i > 0 or len(clean_word) > 2:
                values.append(clean_word)
    
    return list(set(values))


def build_flexible_where_clause(column: str, value: str) -> str:
    """
    Build a flexible WHERE clause that handles case sensitivity.
    Uses LOWER() for case-insensitive matching.
    """
    patterns = generate_search_patterns(value)
    
    # Build OR conditions with LIKE for flexibility
    conditions = []
    
    # Exact match with LOWER
    conditions.append(f"LOWER({column}) = '{value.lower()}'")
    
    # LIKE patterns
    for pattern in patterns:
        if '%' in pattern:
            conditions.append(f"LOWER({column}) LIKE '{pattern.lower()}'")
    
    return " OR ".join(conditions)


def get_search_hints(query: str) -> str:
    """
    Generate search hints for the SQL agent based on the user query.
    Returns a string with flexible matching suggestions.
    """
    values = extract_search_values(query)
    
    if not values:
        return ""
    
    hints = []
    hints.append("Search Flexibility Hints:")
    hints.append("- Use LOWER() for case-insensitive matching: LOWER(column) = LOWER('value')")
    hints.append("- Use LIKE for partial matching: LOWER(column) LIKE '%value%'")
    
    for value in values:
        patterns = generate_search_patterns(value)[:5]  # Top 5 patterns
        hints.append(f"- For '{value}', consider patterns: {', '.join(patterns[:3])}")
    
    return "\n".join(hints)
