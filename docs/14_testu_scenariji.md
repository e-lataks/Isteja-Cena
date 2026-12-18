# 14. Testu scenāriji

Vide: Google Chrome, paplašinājums ĪstāCena v1.0 (ielādēts no mapes `extension`), modelis E4.

## T1. Pārdošanas sludinājums Rīgā

| | |
|---|---|
| Mērķis | Pārbaudīt, ka paplašinājums parāda prognozi |
| Soļi | 1. Atvērt ss.lv dzīvokļa pārdošanas sludinājumu Rīgā. 2. Apskatīt laukumu zem cenas. |
| Ievade | Ilūkstes 103, Purvciems, 3 ist., 83 m², 5/5, 103. sērija, 88 498 € |
| Gaidītais rezultāts | Zem cenas ir lodziņš ar vērtējumu, cenu skalu un diapazonu, bez brīdinājuma |
| Faktiskais rezultāts | 96 588 €, sludinājumā 8 % lētāk — atbilst tirgum ([N1_gold](testi/N1_gold.png)) |
| Statuss | ✅ |

## T2. Īres sludinājums

| | |
|---|---|
| Mērķis | Pārbaudīt, ka īres sludinājumos prognoze netiek rādīta |
| Soļi | 1. Atvērt ss.lv dzīvokļa īres sludinājumu Rīgā. 2. Apskatīt laukumu zem cenas. |
| Ievade | Alauksta 5, centrs, 350 €/mēn. |
| Gaidītais rezultāts | ĪstāCena lodziņš neparādās |
| Faktiskais rezultāts | Lodziņš neparādās ([K1_beta](testi/K1_beta.png)) |
| Statuss | ✅ |

## T3. Sludinājums ārpus Rīgas

| | |
|---|---|
| Mērķis | Pārbaudīt, ka lietotājs saprot, kāpēc prognozes nav |
| Soļi | 1. Atvērt ss.lv dzīvokļa pārdošanas sludinājumu Jūrmalā. 2. Apskatīt laukumu zem cenas. |
| Ievade | Perkona 3, Bulduri, 215 000 € |
| Gaidītais rezultāts | Lodziņš ar paskaidrojumu, ka cena tiek novērtēta tikai Rīgas dzīvokļiem |
| Faktiskais rezultāts | Paziņojums parādās ([K2_beta](testi/K2_beta.png)); pēc dizaina maiņas teksts: „Cenu novērtējam tikai Rīgas dzīvokļiem.” |
| Statuss | ✅ |

## Secinājums

Visi trīs scenāriji izdevās: normāls gadījums, gadījums, kad prognoze nav vajadzīga (īre), un gadījums ārpus modeļa darbības jomas (ne-Rīga). Pilns testu pārskats: [`13_testi_drosiba.md`](13_testi_drosiba.md).
