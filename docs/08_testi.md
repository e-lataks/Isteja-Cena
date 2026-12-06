# Alpha versijas testēšana

Testēts Chrome paplašinājums ĪstāCena uz reāliem ss.lv / ss.com sludinājumiem (06.12.2026).
Kategorijas: **N** — normāls gadījums, **S** — sarežģīts gadījums, **K** — kļūdains gadījums
(rezultātam nav jāparādās vai programmai saprotami jāatsaka).
Sagaidāmais rezultāts pierakstīts pirms pārbaudes. Ekrānattēli: mape [`testi/`](testi/).

## Rezultāti

| Nr. | Ievade | Sagaidāmais | Faktiskais | Secinājums |
|---|---|---|---|---|
| N1 | [Ilūkstes 103](https://www.ss.com/msg/lv/real-estate/flats/riga/purvciems/ebcok.html), Purvciems, 3 ist., 83 m², 5/5, 103., 88 498 € | Cena un vērtējums bez ⚠ | 90 741 € (1 093 €/m²), −2 % — atbilst tirgum, bez ⚠ | ✅ ([N1](testi/N1.png)) |
| N2 | [Bieziņa 9](https://www.ss.com/msg/lv/real-estate/flats/riga/zolitude/bdplim.html), Zolitūde, 2 ist., 58 m², 5/9/lifts, 119., 76 000 € | Cena un vērtējums bez ⚠ | 70 633 € (1 218 €/m²), +8 % — atbilst tirgum, bez ⚠. Stāvs „5/9/lifts” nolasīts pareizi | ✅ ([N2](testi/N2.png)) |
| S1 | Ausekļa 4, centrs, 3 ist., 80 m², 4/7/lifts, Jaun., mūra, 215 500 € | Cena ar ⚠ „jaunajiem projektiem datu ir maz” | 250 334 € (3 129 €/m²), −14 % — lētāk par tirgu, ⚠ parādās | ✅ ([S1](testi/S1.png)) |
| S2 | [Melngaiļa 2](https://www.ss.lv/msg/lv/real-estate/flats/riga/centre/bcfmb.html), centrs, 4 ist., 153 m², 3/7/lifts, Jaun., 829 000 € | Cena ar ⚠ „ļoti liels dzīvoklis” | 468 743 € (3 064 €/m²), +77 % — dārgāk par tirgu, ⚠ abi brīdinājumi | ✅ brīdinājums ([S2](testi/S2.png)), bet prognoze premium segmentam par zemu |
| S3 | N1 sludinājums krievu valodā (Илукстес 103) | Tāds pats rezultāts kā N1 | **Pirms labojuma:** 104 886 €, −16 %, ⚠ „iela „Илукстес” nav atpazīta” | ❌ ([S3](testi/S3.png)) |
| S3 atkārtoti | Tas pats pēc labojuma | Tāds pats rezultāts kā N1 | 90 741 € (1 093 €/m²), −2 % — atbilst tirgum, bez ⚠ | ✅ ([S3_pec](testi/S3_pec.png)) |
| K1 | Īres sludinājums: Alauksta 5, centrs, 350 €/mēn. | Bloks neparādās | Bloks neparādās | ✅ ([K1](testi/K1.png)) |
| K2 | Pārdošana Jūrmalā: Perkona 3, Bulduri, 215 000 € | „Modelis darbojas tikai Rīgas dzīvokļiem” | Parādās tieši šis paziņojums | ✅ ([K2](testi/K2.png)) |


**Kopā:** 8 pārbaudes, 7 izdevās pirmajā reizē, 1 kļūda (S3) atrasta, izlabota un atkārtoti pārbaudīta.

## Atrastā kļūda un labojums (S3)
- **Problēma:** krievu valodas versijā iela rakstīta kirilicā („Илукстес”), bet ielu tabula no VZD datiem
  ir latīņu burtiem („Ilūkstes”). Iela netika atrasta, un modelis rēķināja bez atrašanās vietas.
- **Risinājums:** ielas nosaukumu pirms meklēšanas pārvērš vienādā formā — kirilicu latīņu burtos un bez
  garumzīmēm („Илукстес” un „Ilūkstes” → *ilukstes*). Mainīti `extension/content.js` un `src/export_model.py`.
- **Rezultāts:** latviešu un krievu versija dod vienādu prognozi.

## Zināmie ierobežojumi
- **Premium dzīvokļi (S2):** lineārā regresija dārgiem jaunajiem projektiem centrā prognozē krietni par zemu.
  Brīdinājums parādās, bet vērtējums „dārgāk par tirgu” šeit nav uzticams.
- **Mājas tips:** „Mūra” netiek atpazīts (tiek uzskatīts par „cits”), bet „Ķieģeļu-paneļu” tiek uzskatīts par ķieģeļu māju.
- **Sērija → gads** ir aptuvena (piem., 103. sērija → ~1980. g.).