# ĪstāCena - dzīvokļa cenas pārbaude

Chrome paplašinājums, kas ss.lv dzīvokļa pārdošanas sludinājumā parāda, par cik līdzīgi dzīvokļi Rīgā
**reāli tiek pārdoti**, un vai sludinājuma cena ir zem tirgus, atbilst tirgum vai ir dārgāka par to.
Pašreizējā versija: **Gold (v1.0-gold)** — semestra noslēguma versija.

## Problēma
Pērkot dzīvokli, cilvēks ss.lv redz cenu, ko vēlas pārdevējs, bet nezina,
par cik līdzīgi dzīvokļi patiesībā tiek pārdoti. Tāpēc ir viegli pārmaksāt.

## Lietotājs
Cilvēks, kurš meklē dzīvokli Rīgā sludinājumu portālā ss.lv.

## Kāpēc mašīnmācīšanās
Dzīvokļa cena vienlaikus ir atkarīga no daudziem faktoriem: atrašanās vietas,
platības, stāva, mājas vecuma un materiāla. Šādu likumsakarību nevar uzrakstīt
ar roku, bet modelis to var iemācīties no desmitiem tūkstošu reālu darījumu.

## Ko Gold versija prot
- ss.lv / ss.com dzīvokļa **pārdošanas** sludinājumā (latviešu un krievu versijā) zem cenas parāda:
  vērtējumu („lētāk par tirgu” / „atbilst tirgum” / „dārgāk par tirgu”, robeža ±10 %),
  cenu skalu (sludinājuma cena pret prognozi un zaļo zonu ±10 %) un ticamo diapazonu.
- Prognozi aprēķina gradientu boostinga modelis (E4) ar ielas tipisko cenu par m²; viss aprēķins notiek pārlūkā.
- Brīdina par zemāku precizitāti: nezināma iela, nezināma sērija, māja būvēta pirms 1945. g., prognoze > 250 000 €, dzīvoklis > 150 m².
- Saprotami atsakās novērtēt, ja trūkst datu, ja tas ir pagraba stāvs vai ja dzīvoklis nav Rīgā.
- Īres sludinājumus nevērtē.
- Darbojas bez interneta pieprasījumiem: modelis ir iekļauts paplašinājumā, dati netiek sūtīti.
- Teksts no lapas tiek drošs (aizsardzība pret XSS).

## Prasības
- Paplašinājumam: Google Chrome (dati un Python nav vajadzīgi).
- Komandrindai un apmācībai: Python 3.13, `pip install -r requirements.txt` (scikit-learn **1.9.1** — ar citu versiju saglabātais modelis var neielādēties).
- Windows: ja `python` nedarbojas, lietojiet `py`.

## Paplašinājuma uzstādīšana (dati nav vajadzīgi)
1. `git clone https://github.com/e-lataks/Isteja-Cena.git`
2. Chrome atvērt `chrome://extensions`, ieslēgt **Developer mode** (izstrādātāja režīms).
3. **Load unpacked** (ielādēt neiepakotu) → izvēlēties mapi `Isteja-Cena/extension`.
4. Atvērt jebkuru Rīgas dzīvokļa pārdošanas sludinājumu ss.lv — novērtējums parādās zem cenas.

![Paplašinājums ss.lv lapā](docs/testi/N1_gold.png)

## Modeļa lietošana komandrindā
Komandrindas rīks izmanto vienkāršāko modeli E1 (lineārā regresija), jo tam nav vajadzīga iela. Paplašinājums izmanto precīzāko modeli E4.
```
python -m pip install -r requirements.txt
python src/predict.py --indekss 1084 --platiba 48 --istabas 2 --stavs 5 --stavi 9 --gads 1985 --materials betons --cena 75000
```
Rezultāts:
```
Prognozētā darījuma cena: 68 315 € (1 423 €/m²)
Sludinājuma cena 75 000 € ir par +10 % — atbilst tirgum
```
Parametri: `--indekss` pasta indekss bez „LV-”, `--platiba` m², `--istabas`, `--stavs`, `--stavi` (mājas stāvu skaits),
`--gads` (būvniecības gads), `--materials` (`betons`, `kiegelis`, `vieglbetons`, `koks`, `cits`), `--cena` (nav obligāta).
Nepareizai ievadei (piem., negatīva platība, stāvs lielāks par stāvu skaitu) programma parāda kļūdas paziņojumu.
Ja `python` nedarbojas, izmantojiet `py`.

## Modeļa apmācība no jauna (vajadzīgi dati)
1. Lejupielādēt NITIS_CSV arhīvus (2022–2026) no data.gov.lv, TG failus ielikt `data/raw/` kā `TG_2022.csv` … `TG_2026.csv`.
2. `python src/prepare_data.py` — datu sagatavošana (`data/processed/`, atskaite `results/datu_atskaite.md`)
3. `python src/train.py` — eksperimentu E0–E4 apmācība un salīdzināšana (`results/eksperimenti.csv`, labākais modelis `models/best_model.joblib`)
4. `python src/export_model.py` — labākā modeļa eksports paplašinājumam (`extension/model.js`) ar automātisku pārbaudi
5. `python src/analyze_errors.py` — kļūdu analīze pa grupām (`results/kludu_analize.md`, `results/grafiki/`)

## Modeļa kvalitāte
Pārbaudīts uz 9 658 jaunākajiem darījumiem (27.11.2025–05.11.2026), kurus modelis nav redzējis:

| Modelis | Vidējā kļūda (MAE) | Mediānā kļūda (MdAPE) |
|---|---|---|
| E0 Bāzes modelis (mediānā cena par m² pasta indeksā) | 27 479 € | 26,6 % |
| E1 Lineārā regresija | 20 857 € | 22,7 % |
| E2 Gadījuma mežs | 15 448 € | 15,9 % |
| E3 Gradientu boostings | 15 034 € | 15,7 % |
| **E4 Boostings + ielas cena (paplašinājumā)** | **14 787 €** | **15,7 %** |

Mērķis MdAPE ≤ 20 % ir sasniegts. Sīkāk: [`docs/10_eksperimenti_beta.md`](docs/10_eksperimenti_beta.md), [`docs/11_kludu_analize.md`](docs/11_kludu_analize.md).

## Testēšana
- **Automātiskie testi** (15): `py -m unittest discover -s tests -v` — ielu nosaukumi, metrikas, `predict.py` ievades pārbaude, dati, paplašinājuma drošība. Datu testi tiek izlaisti, ja nav mapes `data/processed`.
- **Manuālie testi** uz reāliem ss.lv sludinājumiem: [`docs/08_testi.md`](docs/08_testi.md) (Alpha), [`docs/13_testi_drosiba.md`](docs/13_testi_drosiba.md) (Gold, pirms/pēc salīdzinājums).
- Testos atrastas un izlabotas kļūdas: krievu valodas ielas (S3), XSS ievainojamība, kodējuma kļūda Windows, ielu cenu nesakritība (sk. `docs/12_integracija.md`, `docs/13_testi_drosiba.md`).

## Zināmās problēmas
- Dārgiem dzīvokļiem (> 250 000 €) prognoze vidēji ir par zemu (~17 %).
- Pirmskara mājām kļūda ir lielāka (~25 %), jo dzīvokļa stāvoklis datos nav zināms.
- Mājas gads tiek noteikts aptuveni pēc sērijas (piem., 103. → ~1980. g.).
- „Ķieģeļu-paneļu” mājas tips tiek uzskatīts par ķieģeļu māju.
- Dzīvokļa stāvoklis (remonts) datos nav zināms, tāpēc renovētiem dzīvokļiem prognoze var būt par zemu.
- Ja ielas nav VZD datos, prognoze tiek rēķināta bez atrašanās vietas (parādās brīdinājums).
- Sludinājuma cena parasti ir augstāka par darījuma cenu, tāpēc neliela starpība nenozīmē pārmaksu.
- Rezultāts nav profesionāls nekustamā īpašuma vērtējums.

## Projekta struktūra
- `src/` — programmas kods: `models.py` (klases), datu sagatavošana, apmācība, kļūdu analīze, prognoze, eksports
- `extension/` — Chrome paplašinājums
- `models/` — apmācītais modelis
- `results/` — rezultāti un metrikas
- `tests/` — automātiskie testi
- `docs/` — projekta dokumentācija un testi (`docs/testi/` — ekrānuzņēmumi)
- `data/` — dati (netiek glabāti Git)

## Datu avots un licence
Valsts zemes dienests, „Nekustamā īpašuma tirgus datu bāzes atvērtie dati”,
https://data.gov.lv/dati/lv/dataset/nekustama-ipasuma-tirgus-datu-bazes-atvertie-dati
Licence: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
Dati ir apstrādāti (atlasīti, attīrīti un pārveidoti) šī projekta vajadzībām.

## Versijas
- **v0.1-mvp** — lineārās regresijas modelis, prognoze komandrindā (`predict.py`).
- **v0.2-alpha** — Chrome paplašinājums ss.lv (LV un RU), izņemti pagraba stāvi, ievades pārbaude, testi.
- **v0.3-beta** — OOP arhitektūra, eksperimenti E2–E4, kļūdu analīze, paplašinājumā modelis E4 (MdAPE 15,7 %).
- **v1.0-gold** — 15 automātiskie testi, XSS un kodējuma labojumi, jauns dizains ar cenu skalu, testi pirms/pēc.
