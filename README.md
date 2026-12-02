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