# ĪstāCena - dzīvokļa cenas pārbaude

Chrome paplašinājums, kas ss.lv dzīvokļa pārdošanas sludinājumā parāda, par cik līdzīgi dzīvokļi Rīgā
**reāli tiek pārdoti**, un vai sludinājuma cena ir zem tirgus, atbilst tirgum vai ir dārgāka par to.
Pašreizējā versija: **Alpha (v0.2-alpha)**.

## Problēma
Pērkot dzīvokli, cilvēks ss.lv redz cenu, ko vēlas pārdevējs, bet nezina,
par cik līdzīgi dzīvokļi patiesībā tiek pārdoti. Tāpēc ir viegli pārmaksāt.

## Lietotājs
Cilvēks, kurš meklē dzīvokli Rīgā sludinājumu portālā ss.lv.

## Kāpēc mašīnmācīšanās
Dzīvokļa cena vienlaikus ir atkarīga no daudziem faktoriem: atrašanās vietas,
platības, stāva, mājas vecuma un materiāla. Šādu likumsakarību nevar uzrakstīt
ar roku, bet modelis to var iemācīties no desmitiem tūkstošu reālu darījumu.

## Ko Alpha versija prot
- ss.lv / ss.com dzīvokļa **pārdošanas** sludinājumā (latviešu un krievu versijā) zem cenas parāda:
  prognozēto darījuma cenu, cenu par m², aptuveno diapazonu un vērtējumu
  („lētāk par tirgu” / „atbilst tirgum” / „dārgāk par tirgu”, robeža ±10 %).
- Brīdina par zemāku precizitāti: nezināma iela, nezināma sērija, jaunais projekts, dzīvoklis > 150 m².
- Saprotami atsakās novērtēt, ja trūkst datu, ja tas ir pagraba stāvs vai ja dzīvoklis nav Rīgā.
- Īres sludinājumus nevērtē.
- Darbojas bez interneta pieprasījumiem: modelis ir iekļauts paplašinājumā.

## Paplašinājuma uzstādīšana (dati nav vajadzīgi)
1. `git clone https://github.com/e-lataks/Isteja-Cena.git`
2. Chrome atvērt `chrome://extensions`, ieslēgt **Developer mode** (izstrādātāja režīms).
3. **Load unpacked** (ielādēt neiepakotu) → izvēlēties mapi `Isteja-Cena/extension`.
4. Atvērt jebkuru Rīgas dzīvokļa pārdošanas sludinājumu ss.lv — novērtējums parādās zem cenas.

## Modeļa lietošana komandrindā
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
3. `python src/train.py` — modeļa apmācība un pārbaude (`results/eksperimenti.csv`, `models/`)
4. `python src/export_model.py` — modeļa eksports paplašinājumam (`extension/model.js`) ar automātisku pārbaudi

## Modeļa kvalitāte
Pārbaudīts uz 9 658 jaunākajiem darījumiem (27.11.2025–05.11.2026), kurus modelis nav redzējis:

| Modelis | Vidējā kļūda (MAE) | Mediānā kļūda (MdAPE) |
|---|---|---|
| Bāzes modelis (mediānā cena par m² pasta indeksā) | 27 479 € | 26,6 % |
| Lineārā regresija | 20 857 € | 22,7 % |

Paplašinājuma testi: [`docs/08_testi.md`](docs/08_testi.md) (8 pārbaudes uz reāliem sludinājumiem).

## Zināmās problēmas
- Mērķis MdAPE ≤ 20 % vēl nav sasniegts (22,7 %).
- Dārgiem jaunajiem projektiem centrā (premium segmentā) prognoze ir krietni par zemu.
- Mājas gads tiek noteikts aptuveni pēc sērijas (piem., 103. → ~1980. g.).
- Mājas tips „Mūra” netiek atpazīts, „Ķieģeļu-paneļu” tiek uzskatīts par ķieģeļu māju.
- Ja ielas nav VZD datos, prognoze tiek rēķināta bez atrašanās vietas (parādās brīdinājums).
- Sludinājuma cena parasti ir augstāka par darījuma cenu, tāpēc neliela starpība nenozīmē pārmaksu.
- Rezultāts nav profesionāls nekustamā īpašuma vērtējums.

## Projekta struktūra
- `src/` — programmas kods (datu sagatavošana, apmācība, prognoze, eksports)
- `extension/` — Chrome paplašinājums
- `models/` — apmācītais modelis
- `results/` — rezultāti un metrikas
- `docs/` — projekta dokumentācija un testi
- `data/` — dati (netiek glabāti Git)

## Datu avots un licence
Valsts zemes dienests, „Nekustamā īpašuma tirgus datu bāzes atvērtie dati”,
https://data.gov.lv/dati/lv/dataset/nekustama-ipasuma-tirgus-datu-bazes-atvertie-dati
Licence: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
Dati ir apstrādāti (atlasīti, attīrīti un pārveidoti) šī projekta vajadzībām.

## Versijas
- **v0.1-mvp** — lineārās regresijas modelis, prognoze komandrindā (`predict.py`).
- **v0.2-alpha** — Chrome paplašinājums ss.lv (LV un RU), izņemti pagraba stāvi, ievades pārbaude, testi.
