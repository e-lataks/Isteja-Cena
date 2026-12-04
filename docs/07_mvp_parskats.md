# MVP pārskats un Alpha prioritāte

## Novērojumi pēc MVP
| Veids | Novērojums | Rīcība |
|---|---|---|
| Kļūda | Pagraba telpām (stāvs −1) prognoze bija ~7 reizes par augstu | Datu tīrīšanā izņemti stāvi < 1 |
| Kļūda | Modeļa fails GitHub bija bojāts (atvērts kā teksts) | Pievienots `.gitattributes`, modelis pārapmācīts |
| Uzlabojums | `predict.py` nepārbauda ievadi (piem., negatīva platība, nezināms indekss) | Ievades pārbaude Alpha versijā |
| Jauna funkcija | Dati jāievada komandrindā, nav ērtas saskarnes | Chrome paplašinājums ss.lv |

## Pirms → pēc (pagraba stāvu izņemšana)
| | Pirms | Pēc |
|---|---|---|
| Izņemti pagraba stāvi | — | 286 |
| Darījumi pēc tīrīšanas | 48 523 | 48 289 |
| E1 MAE | 20 933 € | 20 857 € |
| E1 MdAPE | 22,8 % | 22,7 % |

Vidēji uzlabojums ir neliels, jo pagraba telpu bija mazāk par 1 %, bet ir novērstas
lielākās kļūdas (prognoze 6–7 reizes par augstu). Mērķis MdAPE ≤ 20 % vēl nav sasniegts —
vajadzīgs spēcīgāks modelis (E2–E3).

## Alpha prioritāte
Lietotājs atver ss.lv dzīvokļa sludinājumu un redz prognozēto cenu bez komandrindas.

**Gatavs, kad:** paplašinājums parāda cenu parastam sludinājumam, brīdina retam gadījumam
un neaizveras, ja sludinājumā trūkst datu (3 testi).
