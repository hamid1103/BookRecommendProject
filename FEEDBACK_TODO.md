# Feedback TODO — `LeesmaterialFEEDBACKVANILIAS.ipynb`

Docentfeedback uit het notebook, omgezet naar een checklist. Secties volgen de volgorde van het notebook (celnummer tussen haakjes).

**Prioriteit (volgens docent):** eerst cleaning en join herstellen → persoonlijke aanbevelingsfunctie bouwen → filters testen → modellen vergelijken → evaluatie en interface afronden. Je hoeft niet opnieuw te beginnen.

---

## 1. Duplicaten & laden (cel 3)

- [x] Controleer duplicaten op de unieke sleutel `cataloguscode`, niet alleen op volledig identieke rijen
  ```python
  print(LD['cataloguscode'].duplicated().sum())
  print(LD.isna().sum())
  ```
- [x] Onderbouw de keuze om een ontbrekend materiaaltype als "boek" in te vullen (is niet automatisch een boek)
- [x] Bewaar de oorspronkelijke titels voor de interface
- [x] Controleer de bestandslocaties zodat iemand anders het notebook kan uitvoeren

## 2. Taal (cel 6)

- [x] Vervang de regex `^.*` → Nederlands door een expliciete mapping (de regex overschrijft ook eventuele andere talen)
  ```python
  LD['taal'] = LD['taal'].replace({'ned':'nederlands', 'nl':'nederlands'})
  print(LD['taal'].value_counts(dropna=False))
  ```
- [x] Controleer de waarden vóór en na de wijziging

## 3. Geschatte leestijd (cel 14)

- [x] Pas het commentaar aan: je gebruikt de **mediaan**, niet het gemiddelde
- [x] Maak vóór het vullen een indicatorkolom voor geïmputeerde leestijd (zodat je later kunt tonen dat de leestijd geschat is)
- [x] Controleer ook op nulwaarden
- [x] Gebruik `plt.show()` in plaats van `plt.show`

## 4. Genre & doelgroep invullen (cel 19)

- [x] **Belangrijk:** fix de `ChainedAssignmentError` — genre-aanpassingen worden nu niet betrouwbaar opgeslagen. Gebruik `.loc`:
  ```python
  informatief = ['blogpost', 'online artikel', 'krant (papier)', 'digitale krant', 'tijdschrift']
  mask = LD['Type materiaal'].isin(informatief) & LD['genre'].isna()
  LD.loc[mask, 'genre'] = 'informatief'
  LD.loc[LD['Type materiaal'].eq('dichtbundel') & LD['genre'].isna(), 'genre'] = 'poëzie'
  print(LD['genre'].value_counts(dropna=False))
  ```
- [x] Onderbouw de aannames over genre en doelgroep (materiaaltype alleen bewijst niet dat een tekst geschikt is voor NT2)

## 5. Thema's & leesniveau (cel 25)

- [x] Behandel ontbrekende/onbekende leesniveaus niet automatisch als geschikt
- [x] Controleer `LD['Niveau'].value_counts(dropna=False)` en bepaal welke niveaus je accepteert
- [x] Houd 3F en 3F+ apart, tenzij je een bewuste niveauregel hebt

## 6. Regressie & K-Means (cel 46)

- [x] Leg uit wat regressie en clustering bijdragen aan de recommender (regressie voorspelt pagina's, niet voorkeur; clusters beschrijven lengte, niet inhoud)
- [x] Als je regressie houdt: rapporteer MAE op de testset
- [x] Controleer of leestijd zelf uit het aantal pagina's is afgeleid
- [x] Gebruik clustering hooguit als extra lengtekenmerk, niet als voorwaarde voor content-based filtering

## 7. Combinatiekolom (cel 53)

- [x] Noem het feature engineering, niet dimensionality reduction (ook in cel 26)
- [x] Controleer of `trefwoorden` echt overal dezelfde info bevat als `Themas_boek`, ook bij ontbrekende waarden
- [x] Gebruik een robuuste combinatie:
  ```python
  kolommen = ['Korte omschrijving','onderwerp','genre','Themas_boek']
  LD['Combine'] = LD[kolommen].fillna('').astype(str).agg(' '.join, axis=1)
  print(LD['Combine'].str.strip().eq('').sum())
  ```
- [x] Voer daarna NLP en vectorisatie opnieuw uit
- [x] Houd Niveau, taal en leestijd afzonderlijk voor filtering (niet in de tekst)

## 8. Interacties merge (cel 57)

- [x] Normaliseer `cataloguscode` in **beide** tabellen (LD is lowercase, RI uppercase) en valideer de join:
  ```python
  for tabel in (RI, LD):
      tabel['cataloguscode'] = tabel['cataloguscode'].str.strip().str.lower()
  merged = RI.merge(LD, on='cataloguscode', how='left', indicator=True, validate='many_to_one')
  print(merged['_merge'].value_counts())
  ```
- [x] Los dubbele cataloguscodes eerst op als de validatie faalt
- [x] (Note: voor het content-based model is deze merge niet noodzakelijk; nuttig voor collaborative/hybrid of gedragsevaluatie)

## 9. NLP preprocessing (cel 71)

- [x] Maak één herbruikbare `preprocess`-functie voor zowel catalogus als gebruikersinvoer:
  ```python
  import re
  def preprocess(text):
      text = re.sub(r'[^\w\s]|\d+', ' ', str(text).lower())
      text = ' '.join(w for w in text.split() if w not in stop_words)
      return ' '.join(t.lemma_.lower() for t in nlp(text))
  ```
- [x] Test de functie op een omschrijving en op een interesse
- [x] Gebruik haar voor `LD['processed_text']` en train de vectorizer opnieuw
- [x] Onderzoek of cijfers verwijderen wenselijk is (bijv. "WO2")

## 10. BoW vs TF-IDF (cel 81)

- [x] Bewaar BoW (283 × 382) én TF-IDF (283 × 770) als modelvarianten — TF-IDF is niet automatisch beter
- [x] Vergelijk ze later met dezelfde preprocessing, filters en testprofielen
- [x] Test TF-IDF met `ngram_range=(1,2)` en `min_df=2`
- [x] Verander één instelling tegelijk en noteer de resultaten

## 11. Persoonlijke aanbevelingsfunctie (cel 86, stap 1)

- [x] Bouw student-naar-boek `recommend()` (gebruik `transform`, niet `fit_transform`, voor gebruikersinvoer):
  ```python
  def recommend(interesse, niveau, taal='nederlands', max_minuten=None, top_n=5):
      profiel_vector = vectorizer.transform([preprocess(interesse)])
      scores = cosine_similarity(profiel_vector, tfidf_matrix).ravel()
      kandidaten = LD.copy()
      kandidaten['similarity'] = scores
      mask = kandidaten['Niveau'].str.strip().str.lower().eq(niveau.strip().lower())
      mask &= kandidaten['taal'].str.strip().str.lower().eq(taal.strip().lower())
      if max_minuten is not None:
          mask &= kandidaten['geschatte_leestijd_min'].le(max_minuten)
      kandidaten = kandidaten.loc[mask.fillna(False)].copy()
      kandidaten = kandidaten[kandidaten['similarity'] > 0]
      # TODO: voeg optionele genre- en materiaaltypevoorkeuren toe
      return kandidaten.sort_values('similarity', ascending=False).head(top_n)

  advies = recommend('liefde', '2F')
  display(advies[['Titel','cataloguscode','Niveau','similarity']])
  ```
- [x] Controleer dat de matrix en LD dezelfde rijvolgorde hebben
- [x] Bij geen resultaten: geef een begrijpelijke melding (harde voorwaarden niet stilzwijgend versoepelen)
- [x] Optioneel: genre/type als zachte bonus, bijv. `0.8 × similarity + 0.1 × genre_match + 0.1 × type_match` — test en onderbouw de gewichten

## 12. Modelvergelijking & evaluatie (cel 86, stap 2)

- [x] Maak ontwikkelprofielen en aparte eindtestprofielen
- [x] Vergelijk BoW, TF-IDF unigram en TF-IDF bigram met dezelfde filters en relevantielabels
- [x] Verzamel per profiel de gezamenlijke top 5 van alle modellen + andere kandidaten; beoordeel **blind**
- [x] Maak een labeltabel: `student_id`, `cataloguscode`, `relevantie` (0/1) — beoordeel alle kandidaten (ontbrekend ≠ 0)
- [x] Gebruik `metrics_at5`:
  ```python
  import numpy as np
  def metrics_at5(top, relevant):
      top = list(dict.fromkeys(top))[:5]
      relevant = set(relevant)
      hits = np.array([int(x in relevant) for x in top])
      p = hits.sum()/5
      r = hits.sum()/len(relevant) if relevant else np.nan
      f = 2*p*r/(p+r) if relevant and p+r else (0.0 if relevant else np.nan)
      dcg = sum(hits / np.log2(np.arange(2, len(hits)+2)))
      idcg = sum(1/np.log2(np.arange(2, min(5,len(relevant))+2)))
      return {'Precision@5':p,'Recall@5':r,'F1@5':f,'NDCG@5':dcg/idcg if idcg else np.nan}
  ```
  (Recall/F1/NDCG gelden voor de beoordeelde kandidatenpool, niet de hele catalogus)
- [x] Vergelijkingstabel per model: gemiddelde metrics + aantal features
- [x] Kies model op ontwikkelprofielen, evalueer op nieuwe profielen
- [x] Leg uit wat je vindt (een optimalisatie hoeft niet beter te zijn)

## 13. Technische tests (cel 86, stap 3)

- [x] Basistests:
  ```python
  advies = recommend('sport', '2F')
  assert len(advies) <= 5
  assert advies['Niveau'].str.lower().eq('2f').all()
  assert advies['similarity'].gt(0).all()
  assert advies['cataloguscode'].is_unique
  assert recommend('sport', 'onbekend').empty
  ```
- [x] Tests toevoegen voor: taal, maximale leestijd, lege invoer, onbekende interesse
- [x] Test ook een profiel waarvoor je daadwerkelijk resultaten verwacht (lege resultaten laten sommige asserts vals slagen)

## 14. Eindprototype & verslag (cel 86, stap 3)

- [x] Gebruikersinvoer voor: interesse, niveau, taal, genre, materiaaltype, maximale leestijd
- [x] Toon max. 5 titels met niveau, leestijd, score en begrijpelijke uitleg
- [x] Uitleg via gedeelde TF-IDF-termen tussen profiel en materiaal + de toegepaste filters
- [x] Presenteer similarityscore **niet** als kans
- [x] Bespreek: beperkte catalogusdekking, onbekende niveaus, privacy
- [x] Sluit af met modelkeuze, testresultaten en verbeterpunten
