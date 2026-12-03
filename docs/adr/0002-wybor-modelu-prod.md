# ADR-2: Wybór modelu produkcyjnego i postać artefaktu

- **Status:** przyjęty
- **Sprint:** S3
- **Autor:** Bartosz Stefaniuk
- **Recenzentka:** Gabriela Anioł

## Kontekst

Model Bank Marketing przewiduje klase `yes` przed poznaniem wyniku bieżącego kontaktu. Porównaliśmy regresję logistyczną ze Sprintu 2 oraz warianty LightGBM i CatBoost z AutoGluona na tych samych rekordach testowych, wydzielonych chronologicznie.

## Rozważone opcje i wyniki

| Model | F1 dla `yes` | Precision | Recall | Mediana dla 100 rekordów [ms] | Rozmiar [KiB] | RSS po załadowaniu [MiB] | Przyrost RSS [MiB] |
|---|---:|---:|---:|---:|---:|---:|---:|
| Regresja logistyczna | 0,224 | 0,504 | 0,144 | 1,196 | 4,47 | 189,70 | 0,06 |
| LightGBM | 0,420 | 0,442 | 0,399 | 1,879 | 27,78 | 208,70 | 19,22 |
| CatBoost | 0,353 | 0,480 | 0,280 | 3,092 | 64,01 | 217,55 | 28,83 |

Benchmark wykonaliśmy na jednym Macbooku Air z procesorem M4, w trzech świeżych procesach na model. W każdym procesie wykonaliśmy rozgrzewkę i 30 pomiarów predykcji tej samej partii 100 rekordów. W tabeli podajemy medianę z trzech median czasu. RSS mierzyliśmy przed i po załadowaniu modelu, przed wczytaniem danych testowych. Rozmiar dotyczy plików potrzebnych do predykcji, przed dodaniem `metadata.json`.

Runy dodane w projekcie `bstefaniuk-pjatk/asi-bank-marketing`na W&B: regresja logistyczna, LightGBM, CatBoost.

## Decyzja

Proponujemy LightGBM. Osiągnął najwyższe F1 i wykrył 1140 z 2856 pozytywnych przypadków. Regresja logistyczna wykryła 411. Przewaga LightGBM w recall wiąże się z niższą Precision i większą liczbą fałszywych alarmów. Próg decyzji około 0,05 dobraliśmy na zbiorze walidacyjnym i zachowaliśmy w zapisanym modelu.

## Odrzucone alternatywy

- Regresja logistyczna była najszybsza i najmniejsza, ale miała F1 0,224 wobec 0,420 dla LightGBM.
- CatBoost osiągnął wyższą Precision, ale miał niższe F1 i Recall od LightGBM. Jego predykcja trwała dłużej, a kopia modelu zajmowała więcej miejsca.

## Konsekwencje

Pakiet do Sprintu 4 ma zawierać sprawdzoną kopię LightGBM do predykcji i `metadata.json` z kontraktem wejścia oraz pochodzeniem modelu. Po publikacji z aliasem `production` zweryfikujemy pobranie artefaktu, wczytanie w świeżym procesie oraz predykcję i schemat odpowiedzi dla pięciu wierszy.

## Historia

| Data | Zmiana |
|---|---|
| 2026-12-03 | Propozycja wyboru LightGBM po porównaniu trzech modeli. |
