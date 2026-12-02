# Pazīmes, modelis un eksperimentu plāns

## Ko prognozējam
Cenu par m² (galīgā cena = cena par m² × platība), lai varētu salīdzināt dažāda lieluma dzīvokļus.

## Pazīmes
Pasta indekss, platība, istabas, stāvs, mājas stāvu skaits, pirmais/pēdējais stāvs,
būvniecības gads, rekonstrukcija, sienu materiāls un mēneši kopš 2021. gada (cenu pieaugums).
Ielu neizmantojam — pārāk daudz dažādu vērtību.

## Eksperimenti
| Nr. | Modelis | Kāpēc |
|-----|---------|-------|
| E0 | Bāzes: mediānā cena par m² pasta indeksā × platība | Salīdzinājums bez ML |
| E1 | Lineārā regresija | Vienkāršs un izskaidrojams |
| E2 | Gadījuma mežs | Atrod sarežģītākas sakarības |
| E3 | Gradientu boostings | Bieži precīzākais tabulu datiem |
| E4 | Labākais modelis ar/bez laika pazīmes | Vai cenu pieauguma ņemšana vērā palīdz |

E0–E1 veiksim 6. modulī (MVP), E2–E4 — 10. modulī.

## Godīgs salīdzinājums
Visiem eksperimentiem tie paši dati (testa kopa — jaunākie darījumi), tās pašas metrikas
(MAE eiro un MdAPE %), vienā eksperimentā mainām tikai vienu lietu, nejaušības vērtība 42.
Rezultāti tiek saglabāti `results/eksperimenti.csv`.

## Veiksmes kritērijs
MAE vismaz par 20 % mazāka nekā E0 un MdAPE ne vairāk kā 20 % (no 2. moduļa).