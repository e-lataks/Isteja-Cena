# 9. Programmas arhitektūra (OOP)

## Mērķis
Pārveidot apmācības kodu klasēs, lai jaunu modeli (E2, E3, E4) varētu pievienot ar vienu rindu un visus modeļus salīdzinātu vienādi.

## Klases (`src/models.py`)

| Klase | Uzdevums |
|---|---|
| `Dataset` | Ielādē `train.csv` un `test.csv`, aprēķina pazīmi `months` |
| `PriceModel` | Bāzes klase visiem modeļiem: `fit()`, `predict_m2()`, `predict()` |
| `MedianBaseline` | E0 — mediānā €/m² pasta indeksā |
| `SklearnModel` | Jebkurš scikit-learn modelis ar vienādu datu sagatavošanu (E1, vēlāk E2–E4) |
| `Evaluator` | Aprēķina MAE, MdAPE un daļu prognožu ar kļūdu līdz 20 % |

Funkcija `experiments()` satur visu eksperimentu sarakstu.

## Saistības

```
Dataset ──► experiments() ──► PriceModel.fit()
                                   │
                    MedianBaseline ┤ (mantošana)
                    SklearnModel  ─┘
                                   ▼
                     Evaluator.score() ──► results/eksperimenti.csv
                                   ▼
               labākais SklearnModel ──► models/linear_regression.joblib
```

## Kā pievienot jaunu eksperimentu
Funkcijā `experiments()` pievieno vienu rindu, piemēram:

```python
SklearnModel("E2 Gadījuma mežs", RandomForestRegressor(), scale=False),
```

`train.py` automātiski to apmāca, novērtē un saglabā, ja tas ir labākais.

## Pārbaude
Pēc pārveidošanas `train.py` dod tos pašus rezultātus kā pirms tās:

| Eksperiments | MAE € | MdAPE % | ≤ 20 % |
|---|---|---|---|
| E0 Bāzes modelis | 27 479 | 26,6 | 39,9 |
| E1 Lineārā regresija | 20 857 | 22,7 | 44,5 |

`predict.py` un `export_model.py` strādā bez izmaiņām.
