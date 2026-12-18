# Mogelijke vragen bij de CGI-presentatie

Per rubriconderdeel. Elk antwoord: kort zeggen, dan het getal of de plek in het notebook noemen.
Tip: geef een zwak punt zelf toe voordat de docent het aanwijst.

---

## Business Understanding & Data Collection (15)

**Wat is het probleem precies, en voor wie?**
Mbo- en NT2-studenten vinden het lastig leesmateriaal te kiezen dat past bij hun interesse én niveau. Docenten hebben geen tijd voor persoonlijk leesadvies. Een te moeilijke tekst ontmoedigt juist deze groep.

**Waarom is dit maatschappelijk relevant?**
Leesvaardigheid is belangrijk voor meedoen in de samenleving (werk, inburgering). Lezen wat je interesseert, op het goede niveau, maakt het waarschijnlijker dat studenten blijven lezen.

**Hoe zit het met privacy?** (notebook 12.3)
- Het prototype gebruikt alleen wat de student op dat moment invult en slaat niets op. Geen naam, ID of account.
- De interactiedata (`student_id`, wat iemand las) zijn wel persoonsgegevens. Die gebruiken we alleen voor de evaluatie, niet in het prototype.
- Een interesse kan gevoelig zijn (gezondheid, geloof, verblijfsstatus). Bij echt gebruik: niet opslaan, studenten informeren, AVG: doelbinding, dataminimalisatie, bewaartermijn.

**Valt dit onder de EU AI Act? Is het hoog-risico?** ⚠️ staat niet in het notebook, dus goed voorbereiden
- Onderwijs staat in bijlage III als hoog-risicogebied, maar dan gaat het om: toelating, beoordelen van leerresultaten, bepalen welk onderwijsniveau iemand krijgt, en toezicht bij toetsen.
- Ons systeem *stelt alleen leesmateriaal voor*, op basis van een niveau dat de student *zelf* kiest. Het neemt geen beslissing over de student. Dus waarschijnlijk **niet hoog-risico** (minimaal risico).
- Het wordt **wel** hoog-risico als het systeem zelf het niveau van een student gaat bepalen of resultaten gaat beoordelen.
- Wat we toch doen tegen risico's: onbekend niveau nooit aanraden, 3F en 3F+ gescheiden, uitleg bij elke aanbeveling, geen persoonsgegevens, docent blijft verantwoordelijk.
- Sinds februari 2025 geldt ook de AI-geletterdheidsplicht (art. 4): gebruikers (docenten) moeten begrijpen wat het systeem wel en niet kan.

**Welke ethische risico's zien jullie?**
- Een te moeilijke tekst kan een NT2-student ontmoedigen. Daarom zijn niveaus een harde filter.
- Bias in de catalogus: vooral fictieboeken. Artikelen en blogs worden bijna nooit aangeraden.
- Een filterbubbel: de student krijgt alleen wat lijkt op wat hij al invult.

**Waar komt de data vandaan? Is die betrouwbaar?**
Een aangeleverde catalogus (283 teksten na opschonen) en 2.000 interacties van 100 studenten. De niveaus komen uit de catalogus en hebben we niet zelf gecontroleerd. De interacties hebben een sterke populariteitsbias.

---

## EDA & Dataprocessing (35)

**Waarom de mediaan en niet het gemiddelde voor de leestijd?** (1.5)
De mediaan is minder gevoelig voor uitschieters. En per materiaaltype, want een artikel duurt geen 400 minuten. Met de vlag `leestijd_geschat` blijft zichtbaar dat het een schatting is.

**Waarom vullen jullie het niveau niet in?** (1.7)
"Weet niet" mag niet tellen als "geschikt". Een verkeerd ingevuld niveau kan een te moeilijke tekst opleveren. Het gaat maar om 6 rijen (tijdschriften, kranten, 2 artikelen).

**Waarom zijn 3F en 3F+ apart gehouden?**
3F+ is moeilijker dan 3F. Een 3F-lezer moet geen 3F+ krijgen.

**Wat doen jullie met 2F-3F?**
Nu exact vergelijken: alleen wie "2F-3F" kiest ziet ze. Een regel als "2F-3F ook tonen aan 3F" kan, maar moet onderbouwd worden. Dat staat in de verbeterpunten.

**Waarom staat bij Libello en De Startkrant genre "fictie"?** ⚠️
Eerlijk antwoord: dat kwam zo uit de bron. We vullen alleen *lege* genres aan op basis van het materiaaltype, bestaande waarden hebben we niet gecorrigeerd. Terecht punt: kranten zijn geen fictie. Een volgende stap is controleren of genre en materiaaltype bij elkaar passen.

**Waarom hebben jullie trefwoorden weggelaten?** (3)
Na het verwijderen van de URL's was `trefwoorden` in 100 van de 100 gevulde rijen gelijk aan `Themas_boek`. Anders telt elk thema twee keer.

**Waarom zitten niveau en leestijd niet in de tekstkolom?**
Dan zou "3F" invloed hebben op de similarity, terwijl het een harde voorwaarde moet zijn.

**Wat heeft de regressie/clustering opgeleverd?** (2)
Regressie: MAE 73.3 pagina's tegen 109.0 voor de baseline, R² 0.48. K-Means (k = 3) vond lengtegroepen die samenvallen met artikel vs. boek. Het zegt niets over inhoud, dus het zit niet in de recommender. Het was verkenning, gemaakt voordat we NLP hadden behandeld.

**Waarom k = 3?**
De grootste knik in de elbow (inertia 219 → 127). k = 5–6 had een iets hogere silhouette (0.51 vs. 0.48), maar 3 groepen (kort/middel/lang) zijn veel beter uit te leggen.

**Eerder was jullie MAE 50.4, waarom nu slechter?**
Toen trainden we ook op rijen waarvan wíj de leestijd hadden ingevuld met de mediaan. Die lagen precies op de lijn en maakten het model mooier dan het is. Die rijen zijn eruit.

**Waarom geen stemming?**
Lemmatisering en stemming doen hetzelfde. Lemmatisering geeft echte woorden (`relaties → relatie`), dus één van de twee is genoeg.

**Waarom verwijderen jullie niet alle cijfers?** (5.1)
"WO2" zou dan "wo" worden. Daarom eerst een synoniemenlijst (WO2/WOII → wereldoorlog), daarna alleen losse getallen weg.

**Er staan cellen die niets doen (1.9 "VERHALEN", 1.10 "[Oo]nline").** ⚠️
Klopt, die stammen van vóór we alles naar kleine letters zetten. Ze zijn overbodig geworden, maar het resultaat is hetzelfde.

---

## Model Training & Evaluation (35)

**Waarom content-based en geen collaborative filtering?**
Nieuwe studenten hebben geen geschiedenis (cold start). Onze recommender werkt vanuit een opgegeven interesse. En de interactiedata heeft een sterke populariteitsbias.

**Waarom TF-IDF en cosine similarity?**
TF-IDF geeft woorden die in veel teksten voorkomen minder gewicht. Cosine similarity kijkt naar de richting van de vector, niet naar de lengte, dus lange en korte teksten zijn eerlijk te vergelijken.

**Populariteit scoort beter (HitRate 0.22 vs. 0.09). Waarom gebruiken jullie dat niet?** (7.1)
- Populariteit negeert de interesse: "sport" en "liefde" krijgen dezelfde lijst.
- Het raadt steeds dezelfde ~24 teksten aan (coverage 8.5%, wij 69%).
- De opzet (laatste positieve interactie verbergen) beloont vooral wat iedereen toch al kiest. Het meet dus deels de bias in de data.
- Het kan hooguit een tie-breaker worden in een hybride model.

**Wat betekenen HitRate, NDCG, Precision, Recall?**
- HitRate@10: staat het verborgen item in de top 10? (ja/nee, gemiddeld)
- NDCG: telt ook de plek. Plek 1 telt het zwaarst. 1.0 = de relevante teksten staan zo hoog mogelijk.
- Precision@5: welk deel van de 5 is relevant.
- Recall@5: welk deel van alle relevante kandidaten staat in de top 5 (alleen binnen de gelabelde pool).

**Precision op test is maar 0.60. Waarom?** (8.4)
Profiel p05 (werk en geld, 2F, max 120 min) heeft door de filters maar 1 resultaat, en dat ene resultaat klopt. We delen altijd door 5, dus dat profiel krijgt 0.2. Het komt door de catalogus, niet door het model. p06 scoort 5 van 5.

**Hoe was het labelen "blind"?** (8.2)
De kandidaten waren geschud en zonder modelnaam. Er zaten ook willekeurige teksten tussen die door dezelfde filters komen.
⚠️ Zwak punt, zelf noemen: één persoon (Hamid) heeft gelabeld, dus geen tweede beoordelaar en geen interrater-agreement.

**Zijn 6 profielen niet veel te weinig?**
Ja, en dat zeggen we ook in de conclusie. Met 4 dev-profielen van 2-3 woorden is de evaluatie te makkelijk om modellen te onderscheiden. Eerste verbeterpunt: meer en lastigere profielen.

**Wat zegt 96% vs. 6%?** (8.3)
Van de teksten die het model aanraadt is 96% relevant (26 van 27). Van andere teksten die door dezelfde filters komen 6% (1 van 18). De filters alleen zijn dus niet genoeg; de tekstvergelijking maakt het verschil.

**Waarom zijn de cosine-scores zo laag (0.2–0.6)?**
De interesse is 2-3 woorden, de teksten zijn kort. Dan delen ze maar een paar woorden. Voor rangschikken maakt de absolute hoogte niet uit, alleen de volgorde.

**Waarom `transform` en niet `fit_transform` voor de invoer?**
De vectorizer is alleen op de catalogus getraind. De invoer van een student mag het vocabulaire niet veranderen. Hier is ook een test voor.

**Is er data leakage?**
- Interactie-evaluatie: populariteit telt alleen interacties vóór de testdatum.
- Profielevaluatie: model gekozen op dev, test pas daarna bekeken.
- Regressie: scaler alleen op de trainset gefit.

**Is de matchscore een kans?**
Nee. Het is een vergelijkingsgetal ten opzichte van de andere teksten. Dat staat er ook bij in het prototype.

---

## Model Optimization & Performance Tuning (15)

**Wat hebben jullie geoptimaliseerd?** (7.2, 8.3, 9.1)
- 8 vectorizer-varianten, elk met precies één verschil: weging (BoW/TF-IDF), min_df, bigrams, sublinear_tf.
- Het gewicht van de zachte voorkeuren, getest op 270 scenario's.

**Wat was de verbetering?**
- TF-IDF min_df=2: features van 769 naar 377, coverage van 0.69 naar 0.76, zonder verlies in prestaties.
- Eerlijk: de verschillen in HitRate zijn ruis (9 vs. 10 hits van 98). Bij gelijke prestaties kiezen we het eenvoudigste model.
- Woorden die in maar één tekst staan kunnen nooit twee teksten verbinden, dus weglaten kost niets.

**Waarom werkt "alleen bigrams" niet?**
De interesse wordt na preprocessing 2-3 losse woorden (bijv. `liefde relatie`). Dat woordpaar komt nergens in de catalogus voor, dus 0 resultaten. Ook krijgen 39 teksten een lege vector.

**Waarom w = 0.1 voor de voorkeuren?**
Een bonus van 0.1 weegt even zwaar als 0.125 similarity. Genoeg om bij twee ongeveer even goede teksten de gewenste te laten winnen, maar kleiner dan het verschil tussen een sterke (0.5–0.7) en zwakke (0.2–0.3) match. Hogere gewichten gaven nauwelijks meer voorkeur-treffers.

**Hebben jullie hyperparameters systematisch getest, bijv. met een grid search?**
Niet met GridSearchCV, want er is geen gelabelde trainingsset die groot genoeg is. Wel systematisch: één instelling tegelijk, gemeten met dezelfde testgevallen en dezelfde metrics.

**Waarom geen word embeddings?**
Goede volgende stap: dan vindt "ruimtevaart" ook "sterrenkunde". Voor nu wilden we een uitlegbaar model: bij TF-IDF kun je precies zien welke woorden de score bepalen.

---

## Algemeen

**Wat hebben jullie zelf gedaan en wat heeft AI gedaan?**
In het notebook staat "Samen met claude gemaakt" (sectie 7) en "Jarno (AI) suggestie" (5.3). Wees eerlijk over welke delen met AI zijn gemaakt, en zorg dat jullie allebei `evaluate()`, `metrics_at5()` en `recommend()` regel voor regel kunnen uitleggen.

**Wat zouden jullie anders doen met meer tijd?**
1. Meer en lastigere profielen, twee labelaars.
2. Embeddings voor betekenis.
3. Rijkere omschrijvingen voor artikelen.
4. Onderbouwde regel voor 2F-3F.
5. Populariteit als tie-breaker.

**Hoe weten jullie dat de filters echt werken?** (10)
14 technische tests, allemaal geslaagd. Elke test controleert eerst dat er echt resultaten zijn (een test op een lege uitkomst slaagt anders altijd). De tests falen als we het niveau- of leestijdfilter bewust kapotmaken.
