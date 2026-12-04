<p align="center"><img src="icon.png" width="128" alt="ikona"></p>

# YT MP3 Downloader

**Autor: MatiMajefffa**

Prosta aplikacja okienkowa w Pythonie do pobierania z YouTube muzyki (MP3)
albo teledysków (MP4). Wklejasz link, wybierasz folder i format, klikasz **Pobierz** – gotowe.

## Funkcje

- wybór formatu: **MP3** (sama muzyka) lub **MP4** (z teledyskiem),
- pobieranie pojedynczego utworu lub całej playlisty,
- MP3 w najlepszej jakości, z okładką i tagami (tytuł, wykonawca),
- MP4 w formacie H.264 + AAC – otworzy się na każdym telefonie, telewizorze i odtwarzaczu,
- wybór folderu docelowego (zapamiętywany między uruchomieniami),
- pasek postępu i komunikat po zakończeniu pobierania,
- błąd jednego utworu nie przerywa pobierania całej playlisty.

---

## Instrukcja krok po kroku (Windows 10 / 11)

Nie musisz znać się na programowaniu ani niczego instalować ręcznie –
aplikacja sama pobierze wszystko, czego potrzebuje.

### Krok 1. Pobierz aplikację

1. Na tej stronie kliknij zielony przycisk **Code** → **Download ZIP**.
2. Otwórz folder **Pobrane**, kliknij pobrany plik ZIP prawym przyciskiem
   → **Wyodrębnij wszystkie…** → **Wyodrębnij**.
3. Możesz przenieść rozpakowany folder w dowolne miejsce, np. na pulpit.

### Krok 2. Uruchom

1. Wejdź do rozpakowanego folderu i kliknij dwa razy **`uruchom.bat`**.
2. Przy **pierwszym** uruchomieniu pojawi się czarne okno – program sam
   sprawdzi komputer i doinstaluje brakujące elementy:
   - **Python** – język, w którym napisana jest aplikacja,
   - **FFmpeg** – zamienia pobrany dźwięk na MP3 / łączy obraz z dźwiękiem w MP4,
   - **Deno** – pomaga w poprawnym pobieraniu z YouTube,
   - **yt-dlp** – biblioteka do pobierania.

   Może to potrwać kilka minut. Jeśli Windows zapyta o zgodę na zmiany – kliknij **Tak**.
3. Gdy wszystko będzie gotowe, otworzy się aplikacja. Kolejne uruchomienia
   trwają kilka sekund (program przy okazji sam aktualizuje bibliotekę do pobierania).

> Jeśli Windows wyświetli „System Windows ochronił ten komputer”, kliknij
> **Więcej informacji** → **Uruchom mimo to**.

> Jeśli czarne okno napisze, że trzeba uruchomić komputer ponownie – zrób to
> i kliknij `uruchom.bat` jeszcze raz.

### Krok 3. Pobierz muzykę

1. Skopiuj link z YouTube (z paska adresu przeglądarki) i wklej go w pole **Link**
   (Ctrl+V albo prawy przycisk myszy → Wklej).
2. Kliknij **Wybierz…** i wskaż folder, do którego ma trafić muzyka.
3. Wybierz format: **MP3 – sama muzyka** albo **MP4 – z teledyskiem**.
4. Kliknij **Pobierz**.
5. Gdy u góry pojawi się zielony napis **„✔ Piosenka została pobrana”**
   (lub „Teledysk został pobrany”) – gotowe, plik jest w wybranym folderze.

### Najczęstsze problemy

| Problem | Rozwiązanie |
|---|---|
| Czarne okno pisze „Brak programu winget” | Zaktualizuj aplikację **Instalator aplikacji** w Sklepie Microsoft i uruchom `uruchom.bat` ponownie. |
| Aplikacja pisze „Nie znaleziono FFmpeg” | Uruchom komputer ponownie i kliknij `uruchom.bat` jeszcze raz. |
| Nic się nie pobiera z playlisty | Playlista jest **prywatna** – zmień ją na „Niepubliczna” lub „Publiczna”. |
| Pobiera się cała playlista, a chciałem jeden utwór | Odznacz opcję „pobierz całą playlistę”. |
| Pobieranie nagle przestało działać | YouTube coś zmienił – uruchom ponownie `uruchom.bat`, sam zaktualizuje biblioteki. |

---

## Dla programistów

Wymagania: Python 3.10+, FFmpeg, zalecane Deno.

```
git clone https://github.com/<twoj-login>/yt-mp3-downloader.git
cd yt-mp3-downloader
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Budowanie pliku `.exe`:

```
pip install pyinstaller
pyinstaller --onefile --windowed --name "YT MP3 Downloader" --icon icon.ico --add-data "icon.ico;." --add-data "icon.png;." main.py
```

Gotowy plik pojawi się w folderze `dist/` (FFmpeg nadal musi być zainstalowany w systemie).

Zbudowane na [yt-dlp](https://github.com/yt-dlp/yt-dlp) i tkinter.

## Autor

**MatiMajefffa** – © 2026. Projekt udostępniony na licencji MIT (szczegóły w pliku `LICENSE`).

## Uwaga

Aplikacja służy do pobierania materiałów, do których masz prawa (własne nagrania,
treści na licencji Creative Commons itp.). Pobieranie treści chronionych prawem
autorskim może naruszać regulamin YouTube.
