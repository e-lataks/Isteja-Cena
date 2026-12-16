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

## Nākamie soļi
- 11. modulis: kļūdu analīze — kur E3 kļūdās visvairāk (rajoni, mājas vecums, dārgie projekti).
- 12. modulis: E3 iebūvēšana paplašinājumā. Pagaidām paplašinājums izmanto E1 (`linear_regression.joblib`), E3 saglabāts `models/best_model.joblib`.
