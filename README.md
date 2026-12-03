# ĪstāCena — dzīvokļa cenas pārbaude

## Problēma
Pērkot dzīvokli, cilvēks ss.lv redz cenu, ko vēlas pārdevējs, bet nezina,
par cik līdzīgi dzīvokļi patiesībā tiek pārdoti. Tāpēc ir viegli pārmaksāt.

## Lietotājs
Cilvēks, kurš meklē dzīvokli Rīgā sludinājumu portālā ss.lv.

## Kāpēc mašīnmācīšanās
Dzīvokļa cena vienlaikus ir atkarīga no daudziem faktoriem: atrašanās vietas,
platības, stāva, mājas vecuma, materiāla un nolietojuma. Šādu likumsakarību
nevar uzrakstīt ar roku, bet modelis to var iemācīties no desmitiem tūkstošu
reālu darījumu.

## Dati
Valsts zemes dienesta (VZD) Nekustamā īpašuma tirgus datu bāzes atvērtie dati
(data.gov.lv) — reāli reģistrēti dzīvokļu pirkuma darījumi.
Datu faili repozitorijā netiek glabāti (sk. `data/raw/`).

## Uzdevuma veids
Regresija — prognozēt dzīvokļa darījuma cenu (vai cenu par m²).

## Plānotais rezultāts
Chrome paplašinājums, kas ss.lv dzīvokļa sludinājumā parāda prognozēto
reālo cenu un to, cik sludinājuma cena atšķiras no tās.

## Projekta struktūra
- `docs/` — projekta dokumentācija
- `data/` — dati (netiek glabāti Git)
- `src/` — programmas kods
- `results/` — rezultāti un metrikas

## Datu avots un licence
Valsts zemes dienests, „Nekustamā īpašuma tirgus datu bāzes atvērtie dati”,
https://data.gov.lv/dati/lv/dataset/nekustama-ipasuma-tirgus-datu-bazes-atvertie-dati
Licence: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
Dati ir apstrādāti (atlasīti, attīrīti un pārveidoti) šī projekta vajadzībām.

## Kā palaist
1. Lejupielādēt NITIS_CSV arhīvus (2022–2026), TG failus ielikt `data/raw/` kā `TG_2022.csv` … `TG_2026.csv`.
2. `python -m pip install -r requirements.txt`
3. `python src/prepare_data.py` — datu sagatavošana
4. `python src/train.py` — modeļa apmācība un pārbaude
5. `python src/predict.py --indekss 1084 --platiba 48 --istabas 2 --stavs 5 --stavi 9 --gads 1985 --materials betons --cena 75000` — prognoze vienam dzīvoklim
