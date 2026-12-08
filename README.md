# Lidl Food Waste Analysis

Proiect demonstrativ pentru explorarea risipei alimentare și a pierderilor asociate, cu agregări, vizualizări și modele statistice. Datele sunt sintetice și nu reprezintă operațiuni reale Lidl.

## Date și analiză

`lidl_food_waste_dataset.csv` conține aproximativ 3.050 de înregistrări sintetice, cu magazin, țară, categorie de produs, cantități, prețuri, program de gestionare a risipei și economii estimate de CO₂.

Aplicația Streamlit (`app.py`) include:

- agregări pe categorii, țări și programe;
- vizualizări și hartă coropletă pentru Europa;
- corelații și clustering K-Means;
- clasificarea nivelului de risipă și regresie pentru estimarea pierderilor;
- un formular simplu pentru explorarea predicțiilor.

`analysis.sas` reproduce o parte din import, curățare, agregare, analiză statistică și vizualizare în SAS.

## Rulare

Necesită Python 3.10 sau mai nou și SAS pentru scriptul `.sas`.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Scriptul SAS caută CSV-ul în directorul de lucru curent; deschide SAS în directorul proiectului sau setează acolo directorul de lucru înainte de execuție.

## Capturi de ecran

![Prezentare generală și date](screenshots/01-overview.png)
![Analiza pe categorii și țări](screenshots/02-category-country.png)
![Harta și graficul alternativ](screenshots/03-map-fallback.png)
![Rezultate de modelare](screenshots/04-models.png)

## Hartă

Harta folosește un shapefile Natural Earth citit de pe un URL public. Este necesară conexiunea la internet; dacă încărcarea shapefile-ului eșuează, aplicația afișează un grafic alternativ cu primele 10 țări, iar motivul tehnic este disponibil în detaliile de diagnostic. Fișierul Natural Earth nu este inclus în repository.

## Limitări

- Datele sunt sintetice: tiparele și relațiile nu pot fi generalizate la magazine reale și nu susțin concluzii despre Lidl.
- Valorile țintă și predictorii pot avea relații construite în date; scorurile modelelor sunt demonstrative, nu o validare pentru utilizare operațională.
- Evaluarea folosește o singură împărțire train/test, fără validare încrucișată sau analiză a stabilității.
- Codificarea numerică a categoriilor (`LabelEncoder`) introduce o ordine artificială pentru categoriile nominale.
- ID-urile K-Means sunt arbitrare; nu trebuie interpretate automat ca niveluri ordonate de performanță.
- Curățarea elimină rândurile cu valori lipsă și valorile din percentila superioară a cantității risipite; rezultatele depind de aceste alegeri.
- Harta depinde de disponibilitatea serviciului Natural Earth extern și de potrivirea numelor țărilor.

## Autori și utilizarea AI

Proiect realizat în colaborare, cu contribuție egală. Numele autorilor nu sunt publicate în acest repository.

AI a fost folosit pentru comentarii și verificarea codului. La pregătirea acestei versiuni de portofoliu, AI a asistat și la documentare și revizuirea tehnică; rezultatele au fost verificate de autori.
