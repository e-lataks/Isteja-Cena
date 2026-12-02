# Prasības un veiksmes kritēriji

## Ko dara sistēma
Kad cilvēks ss.lv atver dzīvokļa pārdošanas sludinājumu, paplašinājums parāda,
par cik līdzīgi dzīvokļi Rīgā patiesībā tika pārdoti, un vai sludinājuma cena
ir lētāka, līdzīga vai dārgāka.

## Kas sistēmai jāprot
| Nr. | Prasība |
|-----|---------|
| 1 | Atpazīt ss.lv dzīvokļa pārdošanas sludinājumu. |
| 2 | Nolasīt cenu, platību, istabas, stāvu, sēriju un adresi. |
| 3 | Aprēķināt aptuveno reālo cenu. |
| 4 | Parādīt rezultātu: „lētāk”, „atbilst tirgum” vai „dārgāk”. |
| 5 | Ja trūkst datu, parādīt paziņojumu un neaizvērties. |
| 6 | Strādāt ātri (līdz 1 sekundei) un nesūtīt datus uz citiem serveriem. |

## Ierobežojumi
- Tikai Rīga un tikai dzīvokļi.
- Sludinājuma cena parasti ir augstāka nekā reālā pārdošanas cena.
- Retiem dzīvokļiem (jaunie projekti, Vecrīga) rezultāts būs mazāk precīzs.
- Tas nav profesionāls vērtējums.

## Kā sapratīsim, ka modelis strādā labi
Salīdzināsim modeli ar vienkāršu aprēķinu bez mašīnmācīšanās:
vidējā cena par m² tajā pašā rajonā × dzīvokļa platība.

| Ko mēra | Mērķis |
|---------|--------|
| Vidējā kļūda eiro | Vismaz par 20 % mazāka nekā vienkāršajam aprēķinam |
| Kļūda procentos | Pusei dzīvokļu ne vairāk kā 20 % |

Pārbaudīsim uz jaunākajiem darījumiem, kurus modelis mācoties nav redzējis.
Mērķus varēs precizēt pēc pirmajiem rezultātiem.

## Pārbaudes
| Situācija | Ko sagaidām |
|-----------|-------------|
| Parasts sludinājums | Parāda cenu un vērtējumu |
| Rets dzīvoklis (jaunais projekts centrā) | Parāda rezultātu ar brīdinājumu |
| Nav norādīta platība | Paziņojums „Trūkst datu” |
| Īres sludinājums | Neko nerāda |