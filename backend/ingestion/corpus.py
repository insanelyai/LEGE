
RUNS: dict[str, str] = {
    "BNS": "bns/pdf16-112",
    "BNSS": "bnss/pdf18-175",
    "BSA": "bsa/pdf10-52",
    "LSA": "lsa/pdf3-19",
    "COI": "constitution/pdf32-283",  # the full run, not the pdf32-41 sample
}

AI_DOCS = frozenset({"BNS", "BNSS", "BSA", "LSA"})
AI_ARTICLES = frozenset({"19", "20", "21", "22", "32", "39A", "226"})

SECTION_KINDS = frozenset({"section", "article"})

def citation_key(citation: str) -> str:
    return " ".join(citation.split()).casefold()

def in_ai(doc: str, section: dict | None) -> bool:
    if doc in AI_DOCS:
        return True
    return doc == "COI" and section is not None and section["kind"] == "article" and section["number"] in AI_ARTICLES