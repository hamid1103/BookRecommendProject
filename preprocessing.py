"""NLP-preprocessing voor de leesmateriaal-recommender.

Eén plek voor de tekstbewerking, zodat het notebook (catalogus) en een geladen
model (gebruikersinvoer) precies dezelfde stappen uitvoeren. Anders matchen de
woorden niet met de woorden waarop de vectorizer getraind is.

Vereist: `python -m spacy download nl_core_news_sm`
"""
import re

import nltk
import spacy
from nltk.corpus import stopwords

nltk.download("stopwords", quiet=True)
stop_words = set(stopwords.words("dutch"))
nlp = spacy.load("nl_core_news_sm", disable=["parser", "ner"])

# Varianten van hetzelfde begrip naar één woord (toegepast na lowercase)
SYNONIEMEN = {
    r"\b(wo|ww)\s?(2|ii)\b": "wereldoorlog",   # wo2, wo ii, woii, ww2, wwii
}


def normaliseer(text):
    text = str(text).lower()
    for patroon, vervanging in SYNONIEMEN.items():
        text = re.sub(patroon, vervanging, text)
    text = re.sub(r"\b\d+\b", " ", text)        # alleen losse getallen weg
    text = re.sub(r"[^\w\s]", " ", text)         # leestekens weg
    return " ".join(text.split())                  # dubbele/voor- en naloop-spaties weg


def verwijder_stopwoorden(text):
    return " ".join(w for w in text.split() if w not in stop_words)


def lemmas(doc):
    return [t.lemma_.lower() for t in doc]


def preprocess(text):
    """Volledige preprocessing voor catalogus én gebruikersinvoer."""
    return " ".join(lemmas(nlp(verwijder_stopwoorden(normaliseer(text)))))
