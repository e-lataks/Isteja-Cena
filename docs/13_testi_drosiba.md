# 13. Testēšana un drošība (Gold)

Testēta versija: paplašinājums v0.3 ar modeli E4 (17.12.2026).
Kategorijas: **N** — normāls gadījums, **S** — sarežģīts gadījums, **K** — kļūdains gadījums.

## 1. Automātiskie testi

Fails `tests/test_istacena.py`, palaišana:
```
py -m unittest discover -s tests -v
```
Rezultāts: **15 testi, visi izdevās.**

| Grupa | Ko pārbauda |
|---|---|
| Ielu nosaukumi | „Ilūkstes iela” un „Ilūkstes” dod vienu atslēgu; garumzīmes un „iela/gatve” tiek noņemtas |
| Metrikas un modeļi | Bāzes modelis, MAE un MdAPE uz zināma piemēra, nezināms indekss, labākā modeļa izvēle pie vienāda MdAPE |
| `predict.py` ievade | Pareiza ievade dod prognozi; negatīva vai pārāk liela platība, stāvs 0, stāvs > stāvu skaits, burti indeksā, 1500. gads — saprotams kļūdas paziņojums |
| Dati | Testa kopa ir vēlāka par apmācības kopu, nav pagrabu, platība 15–250 m², ielas cenai nav tukšu vērtību |
| Paplašinājuma drošība | Nav papildu atļauju, darbojas tikai ss.lv/ss.com dzīvokļu lapās, nav tīkla pieprasījumu, lapas teksts tiek drošs (escape) |

## 2. Testos atrastās kļūdas

| Kļūda | Kā atrasta | Labojums |
|---|---|---|
| **XSS ievainojamība:** ielas nosaukums no sludinājuma tika ievietots lodziņā kā HTML. Ja ielas laukā ieraksta `<img src=x onerror=…>`, kods izpildītos lietotāja pārlūkā | Drošības pārskats, pārbaudīts ar testa lapu: vecā versija — nedroši, jaunā — droši | Funkcija `escapeHtml()` pārvērš `< > & " '` par drošiem simboliem (`extension/content.js`) |
| **Kodējuma kļūda:** ja `predict.py` izvadi novirza uz failu vai citu programmu, Windows izmanto veco kodējumu un programma avarē uz „€”, „ļ”, „ū” | Automātiskie testi (`test_normal_input` avarēja) | `predict.py` vienmēr izvada UTF-8 |
| Mājas tips „Mūra” netika atpazīts (zināmā problēma no Alpha) | Alpha testi | „Mūra” tiek uzskatīts par ķieģeļu māju |

## 3. Manuālie testi uz reāliem sludinājumiem (pirms un pēc)

| Nr. | Ievade | Sagaidāmais | Alpha (E1) | Gold (E4) | Rezultāts |
|---|---|---|---|---|---|
| N1 | Ilūkstes 103, Purvciems, 3 ist., 83 m², 5/5, 103., 88 498 € | Cena un vērtējums bez ⚠ | 90 741 €, −2 % — atbilst tirgum | 96 588 €, −8 % — atbilst tirgum | ✅ ([N1_beta](testi/N1_beta.png)) |
| N2 | Bieziņa 9, Zolitūde, 2 ist., 58 m², 5/9/lifts, 119., 76 000 € | Cena un vērtējums bez ⚠ | 70 633 €, +8 % — atbilst tirgum | 66 493 €, +14 % — dārgāk par tirgu | ✅ ([N2_beta](testi/N2_beta.png)) |
| S1 | Ausekļa 4, centrs, 3 ist., 80 m², 4/7, Jaun., Mūra, 215 500 € | Cena ar ⚠ par dārgu dzīvokli | 250 334 €, −14 % | 283 884 €, −24 % — lētāk par tirgu, ⚠ „dārgiem dzīvokļiem prognoze var būt par zemu” | ✅ ([S1_beta](testi/S1_beta.png)) |
| S2 | Melngaiļa 2, centrs, 4 ist., 155 m², 5/7, Jaun., 570 000 €* | Cena ar ⚠ par dārgu un lielu dzīvokli | 468 743 € (3 064 €/m²) | 504 064 € (3 252 €/m²), +13 % — dārgāk par tirgu, abi ⚠ | ✅ ([S2_beta](testi/S2_beta.png)) |
| S3 | N1 sludinājums krievu valodā (Илукстес 103) | Tāds pats rezultāts kā N1 | 90 741 € (pēc labojuma) | 96 588 €, −8 % — atbilst tirgum | ✅ ([S3_beta](testi/S3_beta.png)) |
| K1 | Īres sludinājums: Alauksta 5, centrs, 350 €/mēn. | Lodziņš neparādās | Neparādās | Neparādās | ✅ ([K1_beta](testi/K1_beta.png)) |
| K2 | Pārdošana Jūrmalā: Perkona 3, Bulduri, 215 000 € | „Modelis darbojas tikai Rīgas dzīvokļiem” | Parādās | Parādās | ✅ ([K2_beta](testi/K2_beta.png)) |

\* S2 sludinājums kopš Alpha testa ir mainīts (agrāk 153 m², 3/7, 829 000 €), tāpēc salīdzināma ir tikai cena par m².

**Kopā:** 7 manuālās pārbaudes, visas izdevās. Regresiju nav: īres, ārpus Rīgas un krievu valodas gadījumi strādā tāpat kā Alpha.

### Secinājumi
- **Dārgie dzīvokļi (S1, S2):** E4 prognozē augstāku cenu par m² nekā E1, tātad premium segmenta problēma ir mazāka, bet brīdinājums joprojām ir vajadzīgs.
- **N2:** vērtējums mainījās no „atbilst” uz „dārgāk par tirgu” (+14 %). Sludinājumā minēts svaigs remonts, bet dzīvokļa stāvoklis datos nav zināms — tas ir modeļa ierobežojums, nevis kļūda.
- **S3:** latviešu un krievu versija dod identisku rezultātu.

## 4. Drošības un privātuma pārskats

| Joma | Stāvoklis |
|---|---|
| Atļaujas | `manifest.json` nav `permissions` un `host_permissions`; skripts darbojas tikai ss.lv/ss.com dzīvokļu sludinājumos |
| Tīkls | Paplašinājums nesūta pieprasījumus (nav `fetch`, `XMLHttpRequest`); modelis ir iekļauts failā `model.js` |
| Personas dati | Nekas netiek saglabāts vai nosūtīts; tiek nolasīti tikai sludinājuma lauki atvērtajā lapā |
| Lapas saturs | Teksts no lapas pirms ievietošanas tiek drošs (`escapeHtml`) |
| Datu kopa | Repozitorijā nav atsevišķu darījumu; `model.js` satur tikai koku parametrus un ielu vidējās cenas |
| Licence | VZD dati CC BY 4.0, avots norādīts README un lodziņā |
