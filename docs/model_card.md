# Model Card — Bank Marketing

## Model

LightGBM trenowany przez AutoGluon Tabular. Wersja `v0` artefaktu `bstefaniuk-pjatk/asi-bank-marketing/bank-marketing-model` ma alias `production`. Pakiet zawiera predyktor i `metadata.json` z kontraktem wejścia i pochodzeniem modelu. [Projekt W&B](https://forge.coreweave.com/wandb/bstefaniuk-pjatk/asi-bank-marketing/workspace)

## Przeznaczenie

Model szacuje, czy klient odpowie `yes` w kampanii Bank Marketing. Predykcja korzysta z 15 dozwolonych cech dostępnych przed poznaniem wyniku bieżącego kontaktu. Target to `y`, a klasa pozytywna `yes` jest kodowana jako `1`. Próg decyzji wynosi około `0,05` i został dobrany na walidacji pod F1.

## Dane

Zbiór `bank_marketing` (`bank-full.csv`). Podział `time_ordered` pozostawił 9043 najpóźniejsze rekordy na test i 36 168 rekordów w części treningowej. Z tej części wydzielono ostatnie 7234 rekordy na walidację, a na pozostałych 28 934 dopasowano model.

Fingerprint SHA-256 danych treningowych `d1513ec63b385506f7cfce9f2c5caa9fe99e7ba4e8c3fa264b3aaf0f849ed32d`.

## Metryki na zbiorze testowym

| Metryka | Wynik |
|---|---:|
| F1 dla `yes` | 0,420 |
| Precision dla `yes` | 0,442 |
| Recall dla `yes` | 0,399 |
| Accuracy | 0,651 |

Macierz pomyłek obejmuje 4750 prawdziwie negatywnych i 1140 prawdziwie pozytywnych wyników oraz 1437 fałszywych alarmów i 1716 pominiętych przypadków pozytywnych. Dla porównania F1 wyniosło `0,000` dla DummyClassifier i `0,224` dla regresji logistycznej. [Wybór modelu i benchmark](adr/0002-wybor-modelu-prod.md)

## Ograniczenia

Wyniki pochodzą z jednego chronologicznego testu na danych z konkretnej kampanii. W kolejnej kampanii rozkład danych i jakość predykcji mogą się zmienić. Przy zapisanym progu model wykrywa około 40% rzeczywistych przypadków `yes` i generuje fałszywe alarmy. Wynik może wspierać priorytetyzację kontaktów.

## Pochodzenie i weryfikacja

- Run treningowy Bartosza Stefaniuka `oti69xp7` z 3 grudnia 2026.
- Git SHA treningu `4d8b4913e6b26774e961d4ec659727da5fc0a489`.
- Środowisko treningowe obejmowało Python `3.11.17`, AutoGluon Tabular `1.6.3`, LightGBM `4.7.0`, pandas `2.3.3`, NumPy `2.2.6` i scikit-learn `1.7.2`.
- Smoke test pobrał `production` jako `v0`, wczytał model w świeżym procesie i sprawdził pięć odpowiedzi z polami `label`, `positive_probability` i `model_version`.
