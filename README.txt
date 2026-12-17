HOP MUSHROOM - Command Prompt Games   (v2.0, gra platformowa 2D, tylko Windows PC)
================================================================================

URUCHOMIENIE (tryb developerski)
  1. python -m pip install -r requirements.txt
  2. run_game.bat        (gra)      lub:  python main.py
  3. run_settings.bat    (ustawienia) lub: python hm_setting.py
BUDOWANIE EXE:  build.bat  ->  dist\HopMushroom\HopMushroom.exe + HMSetting.exe

STEROWANIE
  Strzalki (lub A/D)         ruch lewo / prawo
  Spacja / Strzalka w gore   skok (przytrzymaj = wyzej, puszczenie = nizej)
  Esc                        pauza
  Menu: strzalki + Enter / mysz

ROZGRYWKA
  - 100 roznych poziomow w 10 swiatach (po 10): Las, Pustynia, Jaskinie, Gory,
    Lodowiec, Bagno, Wulkan, Nocny las, Plaza, Niebo. Trudnosc rosnie stopniowo.
  - Brazowy grzyb = trampolina. Muchomor (czerwony w biale kropki) i kolce = smierc.
  - Kruszace sie platformy, kolce czasowe, chodzace muchomory, tunele z kolcami.
  - Sekrety: fałszywe (ledwo ciemniejsze) kafelki podlogi prowadza do ukrytych komor
    z monetami i premia +10.
  - Punkty kontrolne (flagi), licznik smierci, moneta = 1 $.
  - Sklep: 6 postaci + dodatkowe zycie (chroni przed jedna smiercia).
  - Postep, monety i zakupy zapisuja sie na PC:
    %APPDATA%\CommandPromptGames\HopMushroom\  (progress.json, settings.json)

HMSetting.exe (osobny program)
  13 jezykow, rozdzielczosc / pelny ekran, dzwiek, glosnosc, reset pamieci
  (zadanie matematyczne + 10 s odliczania) oraz przycisk "Odinstaluj lub napraw gre",
  ktory BEZ potwierdzenia uruchamia setup.exe z folderu gry.
  Zmiany ustawien gra wczytuje sama po powrocie do jej okna.

PLIKI
  main.py, hm_setting.py   gra i ustawienia          hm\       kod (fizyka, render, i18n)
  assets\levels            100 poziomow (zwykle pliki tekstowe, mozna edytowac)
  assets\sounds            dzwieki (jump, bounce, coin, death, win ...)
  tools\gen_levels.py      generator + walidator poziomow (symulacja tej samej fizyki)
  tools\make_assets.py     generator dzwiekow i ikony
  Ikona.ico, LICENSE.txt

NA POZNIEJ: installer (Inno Setup: RISHM / USHM / setup.exe).
Prywatnosc: brak zbierania danych, brak logowania, brak reklam i zakupow. Wiek 4+.
