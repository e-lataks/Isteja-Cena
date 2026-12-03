# Bāzes modelis un MVP

## Kas izdarīts
- `src/train.py` apmāca modeli uz 38 818 darījumiem (2021–2025) un pārbauda uz 9 705 jaunākajiem
  darījumiem (27.11.2025–05.11.2026), kurus modelis nav redzējis.
- `src/predict.py` prognozē cenu vienam dzīvoklim un salīdzina to ar sludinājuma cenu.

## Rezultāti
| Eksperiments | Vidējā kļūda (MAE) | Mediānā kļūda (MdAPE) | Kļūda līdz 20 % |
|---|---|---|---|
| E0 Bāzes modelis | 27 522 € | 26,7 % | 39,8 % dzīvokļu |
| E1 Lineārā regresija | 20 933 € | 22,8 % | 44,4 % dzīvokļu |

## Vai mērķi sasniegti
- ✅ MAE par 23,9 % mazāka nekā bāzes modelim (mērķis — vismaz 20 %).
- ❌ MdAPE 22,8 % (mērķis — ne vairāk kā 20 %).
  Lineārā regresija pieņem, ka katra pazīme visur ietekmē cenu vienādi,
  bet patiesībā, piemēram, platības ietekme centrā un nomalē atšķiras.

## Piemērs
2 istabas, 48 m², 5./9. stāvs, 1985. g., paneļu māja, LV-1084, sludinājuma cena 75 000 €
→ prognoze 68 245 € (1 422 €/m²), starpība +10 % — atbilst tirgum.

## Nākamais solis
Izmēģināt sarežģītākus modeļus (gadījuma mežs, gradientu boostings) un laika pazīmes ietekmi
(E2–E4, 10. modulis).
