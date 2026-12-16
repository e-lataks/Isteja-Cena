# 11. Kļūdu analīze (Beta)

## Mērķis
Saprast, kur labākais modelis E3 kļūdās visvairāk un kāpēc, lai zinātu, ko uzlabot.

## Metode
Skripts `src/analyze_errors.py` aprēķina E1 un E3 kļūdas uz testa kopas (9 658 darījumi) un sagrupē tās pēc cenas, būvniecības gada, platības un pasta indeksa. Pilna atskaite: `results/kludu_analize.md`, grafiki: `results/grafiki/`.

- **MdAPE** — mediānā kļūda procentos.
- **Nobīde** — kļūdas virziens: + modelis prognozē par augstu, − par zemu.

## Galvenie rezultāti

### Pēc cenas

| Cenas grupa | Darījumi | E1 MdAPE | E3 MdAPE | E3 nobīde |
|---|---|---|---|---|
| < 50k € | 3 805 | 28,3 % | 19,5 % | **+9,7 %** |
| 50–100k € | 3 264 | 18,5 % | 16,7 % | −9,5 % |
| 100–150k € | 1 296 | 23,3 % | 10,3 % | −5,6 % |
| 150–250k € | 1 064 | 22,1 % | 9,0 % | −6,5 % |
| > 250k € | 229 | 24,2 % | 19,4 % | **−19,2 %** |

![Cena](../results/grafiki/kluda_1.png)

### Pēc būvniecības gada

| Gads | Darījumi | E1 MdAPE | E3 MdAPE | E3 nobīde |
|---|---|---|---|---|
| līdz 1945 | 2 150 | 31,5 % | **25,5 %** | −2,4 % |
| 1945–1959 | 357 | 24,6 % | 19,7 % | +3,9 % |
| 1960–1992 | 5 122 | 19,7 % | 16,5 % | −3,5 % |
| 1993–2014 | 824 | 18,7 % | 10,7 % | −4,1 % |
| 2015+ | 1 158 | 23,9 % | **6,3 %** | −3,1 % |

![Gads](../results/grafiki/kluda_2.png)

### Pēc platības
Lielākā kļūda ir mazākajiem (< 40 m², 19,5 %) un lielākajiem (> 120 m², 20,2 %, nobīde −9,4 %) dzīvokļiem.

![Platība](../results/grafiki/kluda_3.png)

### Pasta indeksi ar lielāko kļūdu (≥ 30 darījumi)

| Indekss | Darījumi | E3 MdAPE | E3 nobīde |
|---|---|---|---|
| 1003 | 258 | 28,3 % | −13,4 % |
| 1050 | 218 | 23,7 % | −12,3 % |
| 1012 | 245 | 23,5 % | +12,9 % |
| 1009 | 314 | 23,2 % | +0,2 % |
| 1005 | 259 | 21,2 % | +0,9 % |

## Secinājumi

1. **E3 ir labāks par E1 visās grupās.** Lielākais uzlabojums ir jaunajām mājām (2015+): kļūda samazinājās no 23,9 % līdz 6,3 %.
2. **Vecās mājas (līdz 1945) ir grūtākās (25,5 %).** Vienā mājā var būt gan pilnībā renovēts, gan sliktā stāvoklī esošs dzīvoklis. Dzīvokļa stāvokļa datos nav, tāpēc modelis to nevar zināt.
3. **Lētiem dzīvokļiem prognoze ir par augstu (+9,7 %),** dārgiem — par zemu (−19,2 %). Modelis „velk” cenas uz vidu: ekstrēmus gadījumus (sliktā stāvoklī vai premium) tas neatšķir.
4. **Daži pasta indeksi ir neviendabīgi.** Vienā indeksā ir gan dārgas, gan lētas ielas, tāpēc viena indeksa vērtība par to neko daudz nepasaka.
5. **Ietekme uz lietotāju:** dārgiem un ļoti lētiem dzīvokļiem vērtējums „dārgāk/lētāk par tirgu” jāuztver uzmanīgāk. Paplašinājumā jārāda brīdinājums, ja prognoze ir > 250 000 € vai māja būvēta pirms 1945. gada.

## Nākamais solis — E4
Pievienot pazīmi, kas precīzāk raksturo vietu nekā pasta indekss: **ielas mediānā cena par m²** (aprēķināta tikai no apmācības kopas, lai tests paliktu godīgs). Pārbaude: vai E4 samazina kļūdu indeksos 1003, 1050 un 1012 un kopējo MdAPE zem 15,7 %.
