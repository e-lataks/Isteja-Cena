# 12. Labākā modeļa integrācija paplašinājumā (Beta)

## Mērķis
Aizstāt paplašinājumā lineāro regresiju E1 (MdAPE 22,7 %) ar labāko modeli E4 (MdAPE 15,7 %), lai lietotājs saņemtu precīzāku prognozi.

## Kā tas strādā
Lineārā regresija ir viena formula, bet E4 ir 401 lēmumu koks. Pārlūkā Python nedarbojas, tāpēc:

1. `src/export_model.py` saglabā failā `extension/model.js`:
   - visus kokus: katram mezglam pazīmi, slieksni, kreiso un labo zaru un lapas vērtību;
   - datu sagatavošanas iestatījumus (kategorijas, aizpildīšanas vērtības);
   - ielu cenu tabulu (1 008 ielas) un pasta indeksu mediānas.
2. `extension/content.js` (funkcija `predictM2`) iet cauri katram kokam: ja pazīme ≤ slieksnis — pa kreisi, citādi — pa labi, līdz lapai. Lapu vērtības saskaita.
3. Ielas cenu meklē pēc pasta indeksa un normalizēta ielas nosaukuma. Ja iela nav zināma, izmanto indeksa mediānu.

Faila izmērs: 623 KB (Alpha: 34 KB). Prognoze aizņem mazāk nekā sekundi.

## Pārbaude

| Pārbaude | Rezultāts |
|---|---|
| 200 prognozes: eksportētais modelis pret oriģinālo | sakrīt (maks. starpība 8,2·10⁻⁶ €/m²) |
| Ielas cena eksportā pret apmācību | sakrīt 100 % gadījumu |
| JavaScript prognozes pret Python (300 darījumi) | sakrīt (maks. starpība < 0,0001 €/m²) |

## Integrācijas laikā atrastās kļūdas

| Kļūda | Labojums |
|---|---|
| Ielas cena sakrita tikai 94 % gadījumu: apmācībā „Brīvības iela” un „Brīvības gatve” bija dažādas ielas, bet ss.lv sludinājumā redzams tikai „Brīvības” | Apmācībā ielas tiek normalizētas tāpat kā paplašinājumā → 100 % |
| E3 un E4 MdAPE bija vienāds (15,7 %): `train.py` saglabāja E3, bet `export_model.py` to nosauca par E4 | Viena funkcija `best_name()` abām programmām; vienādam MdAPE izšķir MAE |

## Tests N1 — pirms un pēc

Sludinājums: Ilūkstes 103, Purvciems, 3 ist., 83 m², 5/5, 103. sērija, cena 88 498 €.

| | Alpha (E1) | Beta (E4) |
|---|---|---|
| Prognoze | 90 741 € (1 093 €/m²) | 96 588 € (1 164 €/m²) |
| Diapazons | ±22,7 % | 81 424 € – 111 752 € (±15,7 %) |
| Vērtējums | −2 % — atbilst tirgum | −8 % — atbilst tirgum |

Ekrānuzņēmums: `docs/testi/N1_beta.png`.

Vērtējums nemainījās, bet diapazons kļuva šaurāks, jo modelis ir precīzāks.

## Citas izmaiņas paplašinājumā (v0.3.0)
- Brīdinājumi atjaunoti pēc kļūdu analīzes:
  - noņemts „jaunajiem projektiem datu ir maz” (E4 kļūda 2015+ mājām ir 5,9 %);
  - pievienots „pirmskara mājām precizitāte zemāka” (pirms 1945. g.);
  - pievienots „dārgiem dzīvokļiem prognoze var būt par zemu” (prognoze > 250 000 €).

## Ierobežojums
Komandrindas rīks `predict.py` joprojām izmanto E1, jo tam nav ielas ievades. Galvenais produkts ir paplašinājums, kas izmanto E4.
