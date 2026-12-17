# 10. Eksperimenti E2 un E3 (Beta)

## Mērķis
Pārbaudīt, vai sarežģītāki modeļi sasniedz mērķi **MdAPE ≤ 20 %**, ko lineārā regresija (E1) nesasniedza.

## Kas mainīts
Pateicoties 9. moduļa arhitektūrai, jauni modeļi pievienoti ar vienu rindu funkcijā `experiments()` (`src/models.py`):

| Eksperiments | Modelis | Iestatījumi |
|---|---|---|
| E2 | `RandomForestRegressor` | 200 koki, `min_samples_leaf=3` |
| E3 | `HistGradientBoostingRegressor` | 500 iterācijas, `learning_rate=0.05` |

Dati, pazīmes un testa kopa ir tie paši, kas E0 un E1 (9 658 jaunākie darījumi), tāpēc rezultāti ir salīdzināmi.

## Rezultāti

| Eksperiments | MAE € | MdAPE % | Kļūda ≤ 20 % | Apmācība, s |
|---|---|---|---|---|
| E0 Bāzes modelis | 27 479 | 26,6 | 39,9 % | 0,0 |
| E1 Lineārā regresija | 20 857 | 22,7 | 44,5 % | 0,2 |
| E2 Gadījuma mežs | 15 448 | 15,9 | 58,9 % | 9,8 |
| **E3 Gradientu boostings** | **15 034** | **15,7** | **60,1 %** | 2,5 |

## Secinājumi
- **Mērķis sasniegts:** E3 MdAPE ir 15,7 % (mērķis ≤ 20 %).
- E3 ir par **28 %** precīzāks nekā E1 un par **45 %** precīzāks nekā E0 (pēc MAE).
- Prognožu daļa ar kļūdu līdz 20 % pieauga no 44,5 % līdz 60,1 %.
- Koku modeļi labāk uztver sarežģītas sakarības, piemēram, ka jauna māja centrā maksā daudz vairāk nekā jauna māja nomalē. Lineārā regresija katru pazīmi skaita atsevišķi.
- E2 un E3 rezultāti ir līdzīgi, bet E3 apmācās 4 reizes ātrāk un ir nedaudz precīzāks, tāpēc **izvēlēts E3**.

## E4 — pēc kļūdu analīzes

**Hipotēze** (no `docs/11_kludu_analize.md`): pasta indekss ir pārāk rupjš, jo vienā indeksā ir gan dārgas, gan lētas ielas. Ja modelim pievieno ielas tipisko cenu, kļūda problemātiskajos indeksos samazināsies.

**Jaunā pazīme `street_m2`** — ielas mediānā cena par m²:
- aprēķināta tikai no apmācības kopas, lai tests paliktu godīgs;
- apmācības kopā aprēķināta pa 5 daļām: katrs darījums saņem ielas cenu, kas aprēķināta bez tā paša;
- ielām ar maz darījumiem vērtība tiek tuvināta pasta indeksa mediānai, nezināmām ielām izmanto indeksa mediānu.

Modelis: tas pats E3 + pazīme `street_m2`.

Ielu nosaukumi tiek normalizēti tāpat kā paplašinājumā (bez „iela/gatve”, bez garumzīmēm), lai apmācībā un pārlūkā ielas cena tiktu atrasta vienādi.

### Kopējie rezultāti

| Eksperiments | MAE € | MdAPE % | Kļūda ≤ 20 % |
|---|---|---|---|
| E3 Gradientu boostings | 15 034 | 15,7 | 60,1 % |
| **E4 Boostings + ielas cena** | **14 787** | **15,7** | 59,9 % |

### Problemātiskās grupas (MdAPE)

| Grupa | E3 | E4 |
|---|---|---|
| Indekss 1003 | 28,3 % | **24,2 %** |
| Indekss 1050 | 23,7 % | **22,9 %** |
| Indekss 1012 | 23,5 % | vairs nav 5 sliktāko vidū |
| Cena > 250k € | 19,4 % (nobīde −19,2 %) | **17,7 %** (nobīde −16,9 %) |
| Būvēts līdz 1945 | 25,5 % | **24,8 %** |

### Secinājums
- Kopējā mediānā kļūda nemainījās (15,7 %), vidējā kļūda samazinājās par 1,6 % (MAE −247 €).
- **Hipotēze daļēji apstiprinājās:** tur, kur modelis kļūdījās visvairāk, kļūda samazinājās — visvairāk indeksā 1003 (−4,1 procentpunkti) un dārgiem dzīvokļiem.
- Indeksā 1005 kļūda nedaudz pieauga (21,2 → 22,0 %), un indekss 1001 parādījās sliktāko sarakstā (23,5 %).
- **Izvēlēts E4.** Labākā modeļa izvēles noteikums: mazākais MdAPE, ja tas vienāds — mazākais MAE (funkcija `best_name()` `src/models.py`).

## Nākamais solis
12. modulis: E4 iebūvēšana paplašinājumā — sk. `docs/12_integracija.md`.
