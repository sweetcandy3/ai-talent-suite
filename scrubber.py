import re

def scrub_data(text):
    """Ensures merit-based hiring by removing personal identifiers."""
    # Removes names
    text = re.sub(r'\b[A-Z][a-z]+ [A-Z][a-z]+\b', '[ANONYMOUS_CANDIDATE]', text)
    # Removes email addresses
    text = re.sub(r'\S+@\S+', '[CONTACT_HIDDEN]', text)
    return text