# Tester Zhaga / D4i: 16 V (DALI) i 24 V (AUX)

## Przed pierwszym podłączeniem

1. **Sprawdź pinout** na karcie katalogowej swojego gniazda i zasilacza, potem multimetrem.
   Typowo dla Zhaga Book 18: pin 1 = +24 V, pin 2 = DALI- / GND, pin 3 = DALI+ (16 V),
   pin 4 = LSI (niepodłączony). Piny 1-3 potwierdza karta jednego producenta, nie sam standard.
2. **Użyj izolatora USB.** Oprawa jest zasilana z 230 V, a wyjście DALI nie musi być SELV.
   Izolator ma chronić komputer i operatora. Nie zastępuje osłon i zabezpieczeń stanowiska.
3. Stanowisko i tester powinien sprawdzić elektryk z uprawnieniami przed użyciem w produkcji.

## Lista części (ceny orientacyjne, niesprawdzone w sklepach)

| Część | Ilość | ok. PLN |
|---|---|---|
| Arduino Nano (klon) | 1 | 25-40 |
| Moduł ADS1115 | 1 | 15-30 |
| Płytka uniwersalna 70x50 mm + listwy goldpin | 1 | 10-15 |
| R1, R3: 100k 1% (lepiej 0,1%); R2, R4: 15k 1% | 4 | 5 |
| C1, C2: 100 nF | 2 | 2 |
| Q1, Q2: MOSFET IRLZ44N | 2 | 10 |
| R5: 1k 1 W; R6: 220R 5 W | 2 | 5 |
| 220R (bramki) x2, 100k (bramka-GND) x2, 330R (LED) x2 | 6 | 2 |
| Przycisk chwilowy, otwór 12 mm | 1 | 6 |
| LED 5 mm zielona i czerwona | 2 | 2 |
| Dławik PG7 + przewód 3x0,5 mm² | 1 | 10 |
| Złącze Zhaga Book 18 (część pasująca do gniazda oprawy) | 1 | 20-50 |
| Wkręty M3x10 stożkowe (4), M2,5x6 (4) | 8 | 5 |
| Filament PETG (ok. 90 g) | | 10 |
| Kabel USB | 1 | 10 |
| **Razem** | | **ok. 155-200** |
| Izolator USB (np. na ADuM3160), zalecany | 1 | 40-90 |

## Montaż

- Schemat: `schemat/schemat.png`. Wszystkie masy to jeden wspólny minus.
- Nano na listwach, przy krawędzi płytki od strony otworu USB.
- R5 i R6 zamontuj z odstępem od płytki i ścianek (R6 oddaje ok. 2,6 W podczas pomiaru).
- Obudowa: `obudowa/obudowa.3mf` albo `podstawa.stl` + `pokrywa.stl`. PETG, warstwa 0,2 mm.
- Źródła modelu (język Partdown, edytowalne w 3D Builds): `obudowa/zrodla/`.
- Zanim wydrukujesz, zmierz rozstaw otworów płytki (przyjęte 66 x 46 mm) i wysokość gniazda USB.

## Uruchomienie

1. Arduino IDE: zainstaluj bibliotekę **Adafruit ADS1X15**, wgraj `arduino/zhaga_tester`.
2. Komputer: `pip install pyserial`
3. `python pc/tester.py A` (16 V), `B` (24 V), `ALL`, albo `ALL --loop` (skanowanie numerów).

Wyniki trafiają do `wyniki.csv` w bieżącym katalogu.

## Limity i kalibracja

| Tor | Domyślnie | Uwagi |
|---|---|---|
| A, DALI | 12,0-20,5 V | zakres dla zasilania szyny DALI; zawęź wg karty zasilacza |
| B, AUX | 21,6-26,4 V | przyjęte 24 V ±10 %, potwierdź w karcie zasilacza |

- Limity dla komputera zmienisz w `tester.py` (`LIMITS`). Przycisk START używa ostatnio
  wysłanych, a po restarcie Arduino tych z pliku `.ino`.
- Kalibracja: porównaj z multimetrem i wpisz `cal = multimetr / tester` dla każdego toru.
- Obciążenie: ok. 16 mA na DALI, ok. 110 mA na AUX, przez ułamek sekundy. Sprawdź, czy Twój
  zasilacz to dopuszcza. Wyłączysz je przez `USE_LOAD = False`; po restarcie Arduino sam przycisk
  znów mierzy z obciążeniem, chyba że zmienisz `useLoad` w `.ino`.
- Przed produkcją sprawdź tester na sztuce dobrej i celowo złej (odłączony przewód).
