# PostOpCare

**PostOpCare** to aplikacja napisana w języku Python, której celem jest wspieranie monitorowania pacjenta po zabiegu chirurgicznym. System umożliwia dodawanie pacjentów, rejestrowanie dziennych wpisów kontrolnych, automatyczną ocenę ryzyka, generowanie alertów, analizę trendu stanu pacjenta oraz tworzenie raportu PDF dla lekarza.

Aplikacja została przygotowana w ramach przedmiotu 

**Architektura aplikacji w Pythonie**.

---

## Cel projektu

Celem projektu było stworzenie aplikacji medycznej wspierającej kontrolę stanu pacjenta po zabiegu. Pacjent może codziennie uzupełniać formularz obejmujący temperaturę, poziom bólu, stan rany, obrzęk, zaczerwienienie, wydzielinę z rany, samopoczucie oraz objawy alarmowe.

Na podstawie wprowadzonych danych system automatycznie określa poziom ryzyka:

- niskie,
- średnie,
- wysokie.

W przypadku wykrycia średniego lub wysokiego ryzyka aplikacja generuje alert widoczny w panelu lekarza. Lekarz może przeanalizować alert, dodać notatkę i oznaczyć go jako sprawdzony.

---

## Najważniejsze funkcjonalności

Aplikacja umożliwia:

1. Logowanie użytkownika.
2. Obsługę dwóch ról: pacjent i lekarz.
3. Dodawanie pacjentów przez lekarza.
4. Dodawanie dziennych wpisów kontrolnych.
5. Automatyczną ocenę poziomu ryzyka.
6. Wyświetlanie kolorowych oznaczeń ryzyka.
7. Przeglądanie historii wpisów.
8. Filtrowanie historii po pacjencie i zakresie dat.
9. Generowanie alertów dla wpisów średniego i wysokiego ryzyka.
10. Oznaczanie alertów jako sprawdzone.
11. Dodawanie notatki lekarza do sprawdzanego alertu.
12. Automatyczne podsumowanie stanu pacjenta.
13. Automatyczną analizę trendu stanu pacjenta.
14. Wykres temperatury i poziomu bólu w czasie.
15. Ranking pacjentów wymagających uwagi lekarza.
16. Profil pacjenta z podsumowaniem, ostatnim wpisem, alertami i wykresami.
17. Eksport raportu do pliku PDF.
18. Profesjonalny interfejs użytkownika oparty o własną paletę kolorów.

---

## Technologie

W projekcie wykorzystano:

- Python,
- Streamlit,
- SQLite,
- Pandas,
- Matplotlib,
- ReportLab,
- HTML/CSS do stylizacji interfejsu,
- Pytest do testów jednostkowych.

---

## Architektura aplikacji

Projekt został zaprojektowany w oparciu o architekturę warstwową. Kod został podzielony na kilka logicznych części, aby oddzielić interfejs użytkownika, logikę biznesową, dostęp do danych oraz konfigurację bazy danych.

```text
postopcare/
│
├── app.py
│
├── database/
│   ├── __init__.py
│   └── db.py
│
├── repositories/
│   ├── __init__.py
│   ├── user_repository.py
│   ├── patient_repository.py
│   ├── checkup_repository.py
│   └── alert_repository.py
│
├── services/
│   ├── __init__.py
│   ├── auth_service.py
│   ├── patient_service.py
│   ├── checkup_service.py
│   ├── risk_service.py
│   ├── alert_service.py
│   ├── summary_service.py
│   └── report_service.py
│
├── assets/
│   ├── logo_postopcare.png
│   └── style.css
│
├── reports/
│   └── generated/
│
├── tests/
│   ├── __init__.py
│   └── test_risk_service.py
│
├── postopcare.db
├── requirements.txt
└── README.md
```

---

## Opis warstw aplikacji

### Warstwa interfejsu użytkownika

Za warstwę interfejsu odpowiada główny plik aplikacji:

```text
app.py
```

W tym pliku znajdują się widoki aplikacji przygotowane w Streamlit, między innymi:

- ekran logowania,
- panel lekarza,
- panel pacjenta,
- formularz dodawania pacjenta,
- formularz dziennego wpisu kontrolnego,
- historia wpisów,
- panel alertów,
- profil pacjenta,
- widok automatycznego podsumowania pacjenta,
- widok generowania raportu PDF.

Warstwa interfejsu odpowiada za prezentowanie danych użytkownikowi oraz pobieranie informacji z formularzy. Nie wykonuje bezpośrednio operacji na bazie danych, tylko korzysta z funkcji przygotowanych w warstwie serwisów.

Wygląd aplikacji został dodatkowo dostosowany za pomocą pliku:

```text
assets/style.css
```

Kolorystyka aplikacji została oparta na palecie:

```text
#ede5cf
#d39c83
#a65461
#541f3f
```

---

### Warstwa bazy danych

Za konfigurację i inicjalizację bazy danych odpowiada plik:

```text
database/db.py
```

Aplikacja korzysta z lokalnej bazy danych SQLite. Po uruchomieniu aplikacji system sprawdza, czy odpowiednie tabele już istnieją. Jeśli nie, tworzy je automatycznie.

W bazie danych znajdują się cztery główne tabele:

```text
users
patients
checkups
alerts
```

Tabela `users` przechowuje dane użytkowników potrzebne do logowania, w tym login, hasło oraz rolę użytkownika.

Tabela `patients` przechowuje dane pacjentów, takie jak imię, nazwisko, wiek, płeć, typ zabiegu, data zabiegu oraz lekarz prowadzący.

Tabela `checkups` przechowuje dzienne wpisy kontrolne pacjentów. Zawiera między innymi temperaturę, poziom bólu, opis stanu rany, informację o obrzęku, zaczerwienieniu, wydzielinie, samopoczuciu, objawach alarmowych, poziomie ryzyka oraz rekomendacji.

Tabela `alerts` przechowuje alerty wygenerowane automatycznie przez system w przypadku wpisów o średnim lub wysokim poziomie ryzyka. Alert może mieć status sprawdzony albo niesprawdzony. Dodatkowo w tabeli zapisywana jest notatka lekarza oraz data sprawdzenia alertu.

---

### Warstwa repozytoriów

Warstwa repozytoriów znajduje się w folderze:

```text
repositories/
```

Repozytoria odpowiadają za bezpośrednią komunikację z bazą danych. To w tej warstwie znajdują się zapytania SQL odpowiedzialne za dodawanie, pobieranie i aktualizowanie danych.

W projekcie znajdują się następujące repozytoria:

```text
user_repository.py
patient_repository.py
checkup_repository.py
alert_repository.py
```

Plik `user_repository.py` odpowiada za pobieranie danych użytkownika z bazy, na przykład podczas logowania.

Plik `patient_repository.py` odpowiada za dodawanie pacjentów, pobieranie listy pacjentów oraz pobieranie konkretnego pacjenta po identyfikatorze.

Plik `checkup_repository.py` odpowiada za zapisywanie dziennych wpisów kontrolnych, pobieranie historii wpisów pacjentów oraz pobieranie najnowszego wpisu danego pacjenta.

Plik `alert_repository.py` odpowiada za tworzenie alertów, pobieranie alertów, zliczanie alertów oraz oznaczanie alertu jako sprawdzonego wraz z notatką lekarza.

Oddzielenie repozytoriów od reszty aplikacji sprawia, że zapytania SQL nie są umieszczane bezpośrednio w interfejsie użytkownika ani w logice biznesowej.

---

### Warstwa serwisów

Warstwa serwisów znajduje się w folderze:

```text
services/
```

Serwisy odpowiadają za logikę biznesową aplikacji. To właśnie w tej warstwie wykonywane są najważniejsze operacje systemowe, takie jak walidacja danych, ocena ryzyka, generowanie alertów, przygotowywanie podsumowań oraz tworzenie raportów.

Najważniejsze serwisy:

```text
auth_service.py
```

Odpowiada za logowanie użytkownika i sprawdzanie poprawności danych logowania.

```text
patient_service.py
```

Odpowiada za walidację i obsługę danych pacjentów.

```text
checkup_service.py
```

Odpowiada za dodawanie dziennych wpisów kontrolnych, walidację danych, zapis wpisu oraz pobieranie historii wpisów.

```text
risk_service.py
```

Odpowiada za automatyczną ocenę poziomu ryzyka na podstawie temperatury, poziomu bólu, stanu rany, objawów alarmowych i samopoczucia pacjenta.

```text
alert_service.py
```

Odpowiada za obsługę alertów, ich zliczanie, pobieranie oraz oznaczanie jako sprawdzone wraz z notatką lekarza.

```text
summary_service.py
```

Odpowiada za automatyczne generowanie podsumowania stanu pacjenta oraz analizę trendu, czyli ocenę, czy stan pacjenta się poprawia, jest stabilny, czy może się pogarszać.

```text
report_service.py
```

Odpowiada za generowanie raportu PDF z danymi pacjenta, historią wpisów, poziomem ryzyka, podsumowaniem, trendem i rekomendacją.

---

## Reguły oceny ryzyka

System przypisuje poziom ryzyka na podstawie danych z formularza dziennego wpisu.

### Ryzyko niskie

Ryzyko niskie jest przypisywane, gdy nie występują istotne objawy alarmowe, temperatura jest prawidłowa, poziom bólu jest niski, a rana nie wykazuje niepokojących cech.

### Ryzyko średnie

Ryzyko średnie może zostać przypisane, gdy występują objawy wymagające obserwacji, na przykład:

- temperatura w zakresie 37.5–37.9°C,
- poziom bólu 5–7,
- obrzęk,
- zaczerwienienie,
- pogorszone samopoczucie.

### Ryzyko wysokie

Ryzyko wysokie jest przypisywane, gdy występują objawy alarmowe, na przykład:

- temperatura 38°C lub więcej,
- poziom bólu 8–10,
- wydzielina z rany,
- krwawienie,
- duszność,
- omdlenie,
- silne objawy alarmowe.

W przypadku średniego lub wysokiego ryzyka system automatycznie tworzy alert.

---

## Automatyczna analiza trendu

Aplikacja analizuje ostatnie wpisy kontrolne pacjenta i określa trend stanu zdrowia. System może zwrócić jeden z komunikatów:

- poprawa stanu,
- stan stabilny,
- możliwe pogorszenie,
- za mało danych,
- brak danych.

Trend jest obliczany na podstawie zmian temperatury, poziomu bólu oraz poziomu ryzyka w ostatnich wpisach kontrolnych. Dzięki temu lekarz może szybciej zauważyć, czy stan pacjenta wymaga większej uwagi.

---

## Dashboard lekarza

Panel główny lekarza został zaprojektowany jako centrum monitorowania pacjentów. Zawiera:

- liczbę pacjentów,
- liczbę wpisów kontrolnych,
- liczbę alertów wysokiego ryzyka,
- liczbę alertów do sprawdzenia,
- rozkład aktualnego ryzyka,
- ranking pacjentów wymagających uwagi,
- ostatnie alerty wygenerowane przez system.

Ranking pacjentów tworzony jest na podstawie najnowszego wpisu kontrolnego, poziomu ryzyka, temperatury, poziomu bólu oraz objawów alarmowych.

---

## Profil pacjenta

Aplikacja zawiera osobny widok profilu pacjenta. Lekarz po wyborze pacjenta może zobaczyć:

- dane osobowe pacjenta,
- typ i datę zabiegu,
- liczbę dni od zabiegu,
- liczbę wpisów kontrolnych,
- liczbę alertów pacjenta,
- liczbę alertów do sprawdzenia,
- ostatni poziom ryzyka,
- ostatni wpis kontrolny,
- automatyczne podsumowanie stanu pacjenta,
- analizę trendu,
- wykres temperatury,
- wykres poziomu bólu,
- historię wpisów,
- ostatnie alerty pacjenta.

Ten widok pełni rolę centrum informacji o konkretnym pacjencie.

---

## Panel alertów

Panel alertów prezentuje alerty wygenerowane przez system dla wpisów o średnim i wysokim poziomie ryzyka.

Lekarz może:

- filtrować alerty według statusu,
- filtrować alerty według poziomu ryzyka,
- przeanalizować treść alertu,
- wpisać notatkę lekarza,
- oznaczyć alert jako sprawdzony.

Przykładowa notatka lekarza:

```text
Skontaktowano się z pacjentem. Zalecono kontrolę rany i ponowny wpis następnego dnia.
```

Po oznaczeniu alertu jako sprawdzony system zapisuje notatkę oraz datę sprawdzenia.

---

## Wykresy i analiza danych

Aplikacja wyświetla wykresy na podstawie wpisów kontrolnych pacjenta:

- wykres temperatury w czasie,
- wykres poziomu bólu w czasie.

Na wykresach zaznaczone są wartości alarmowe, na przykład 38°C dla temperatury oraz 8/10 dla poziomu bólu. Dzięki temu łatwiej zauważyć pogorszenie lub poprawę stanu pacjenta.

---

## Role użytkowników

Aplikacja obsługuje dwie role:

### Lekarz

Lekarz może:

- dodawać pacjentów,
- przeglądać listę pacjentów,
- otworzyć profil pacjenta,
- dodawać dzienne wpisy kontrolne,
- przeglądać historię wpisów,
- filtrować historię po dacie i pacjencie,
- sprawdzać alerty,
- oznaczać alerty jako sprawdzone,
- dodawać notatki lekarza do alertów,
- generować automatyczne podsumowanie pacjenta,
- analizować trend stanu pacjenta,
- przeglądać wykresy temperatury i bólu,
- generować raport PDF.

### Pacjent

Pacjent może:

- dodawać dzienne wpisy kontrolne,
- przeglądać swoją historię,
- zobaczyć automatyczne podsumowanie,
- zobaczyć trend stanu,
- przeglądać wykres temperatury i bólu,
- wygenerować raport PDF.

W wersji demonstracyjnej pacjent wybiera profil pacjenta z listy. W wersji produkcyjnej pacjent powinien mieć dostęp wyłącznie do własnego profilu.

---

## Domyślni użytkownicy testowi

Po pierwszym uruchomieniu aplikacji tworzeni są domyślni użytkownicy:

```text
Lekarz:
login: doctor
hasło: doctor123

Pacjent:
login: patient
hasło: patient123
```

Hasła są zapisane w formie jawnej wyłącznie na potrzeby projektu demonstracyjnego. W aplikacji produkcyjnej należałoby zastosować bezpieczne hashowanie haseł.

---

## Generowanie raportu PDF

Aplikacja umożliwia wygenerowanie raportu PDF dla wybranego pacjenta.

Raport zawiera:

- dane pacjenta,
- typ zabiegu,
- datę zabiegu,
- lekarza prowadzącego,
- automatyczne podsumowanie,
- poziom ryzyka,
- statystyki temperatury i bólu,
- analizę trendu,
- historię wpisów kontrolnych,
- rekomendację,
- informację, że raport ma charakter pomocniczy.

Raporty zapisywane są w folderze:

```text
reports/generated/
```

---

## Testy jednostkowe

W projekcie przygotowano testy jednostkowe dla najważniejszej części logiki biznesowej, czyli automatycznej oceny ryzyka pacjenta.

Testy znajdują się w folderze:

```text
tests/
```

Uruchomienie testów:

```bash
python3 -m pytest
```

Testy sprawdzają między innymi:

- przypisanie niskiego ryzyka dla prawidłowych parametrów,
- przypisanie średniego ryzyka dla podwyższonej temperatury,
- przypisanie średniego ryzyka dla umiarkowanego bólu,
- przypisanie wysokiego ryzyka dla gorączki,
- przypisanie wysokiego ryzyka dla bardzo wysokiego bólu,
- przypisanie wysokiego ryzyka dla wydzieliny z rany,
- przypisanie wysokiego ryzyka dla objawów alarmowych.

---

## Sposób uruchomienia aplikacji

### 1. Utworzenie środowiska wirtualnego

```bash
python3 -m venv venv
```

### 2. Aktywacja środowiska

Na macOS/Linux:

```bash
source venv/bin/activate
```

Na Windows:

```bash
venv\Scripts\activate
```

### 3. Instalacja bibliotek

```bash
pip install -r requirements.txt
```

### 4. Uruchomienie aplikacji

```bash
python3 -m streamlit run app.py
```

---

## Plik requirements.txt

Projekt korzysta z następujących bibliotek:

```text
streamlit
pandas
matplotlib
reportlab
pytest
```

---

## Ograniczenia projektu

Aplikacja ma charakter edukacyjny i demonstracyjny. Nie jest wyrobem medycznym i nie powinna być używana jako narzędzie diagnostyczne.

System nie zastępuje lekarza, nie stawia diagnozy i nie podejmuje decyzji medycznych. Jego celem jest uporządkowanie informacji o stanie pacjenta po zabiegu oraz wskazanie potencjalnych objawów wymagających uwagi.

W wersji produkcyjnej należałoby rozbudować aplikację między innymi o:

- bezpieczne hashowanie haseł,
- lepsze powiązanie pacjenta z kontem użytkownika,
- autoryzację dostępu do danych,
- szyfrowanie danych wrażliwych,
- kopie zapasowe bazy danych,
- dokładniejsze reguły medyczne konsultowane ze specjalistą,
- wdrożenie na serwerze,
- zgodność z wymaganiami ochrony danych medycznych.

---

## Podsumowanie

PostOpCare jest aplikacją wspierającą monitorowanie pacjenta po zabiegu chirurgicznym. Projekt pokazuje wykorzystanie języka Python do stworzenia aplikacji z bazą danych, logowaniem, rolami użytkowników, logiką biznesową, automatyczną oceną ryzyka, generowaniem alertów, analizą trendu, wizualizacją danych i eksportem raportu PDF.

Dzięki zastosowaniu architektury warstwowej kod jest czytelny, uporządkowany i możliwy do dalszej rozbudowy.
