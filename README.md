# Vents / Blauberg A21 – integracja Home Assistant

Integracja dla central wentylacyjnych z automatyką **Vents / Blauberg A21** (np. VUT 550, seria VUT/VUE EC), komunikacja lokalna UDP (port 4000).

## Instalacja (HACS)
1. HACS → ⋮ → **Niestandardowe repozytoria**.
2. Dodaj URL `https://github.com/duzy5859/ha-vents-a21`, typ **Integracja**.
3. Znajdź „Vents / Blauberg A21”, kliknij **Pobierz** i zrestartuj Home Assistant.
4. **Ustawienia → Urządzenia oraz usługi → Dodaj integrację** → „Vents / Blauberg A21”.
5. Podaj IP centrali, port `4000` i hasło (domyślnie `1111`).

## Encje
- **Wentylator** – włącz/wyłącz, biegi 1–3
- **Czujniki** – temperatury (zewnętrzna, nawiew, wywiew, wyrzut), sprawność odzysku, dni do wymiany filtra
- **Przełączniki** – Boost, Kominek
- **Sensory binarne** – alarm filtra, by-pass

## Licencja
MIT
