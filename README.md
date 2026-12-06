<p align="center">
  <img src="assets/hero.png" alt="GhostPrompter: teleprompter window and editor" width="100%">
</p>

<h1 align="center">GhostPrompter</h1>

<p align="center">
  <b>A voice-activated teleprompter for Windows that follows your speech word by word and stays invisible to screen recorders.</b><br>
  <i>Sesle takip eden, ekran kaydında görünmeyen Windows teleprompter'ı.</i>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/platform-Windows%2010%20%2F%2011-0078D6" alt="Platform">
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB" alt="Python">
  <img src="https://img.shields.io/badge/languages-English%20%2F%20T%C3%BCrk%C3%A7e-00F0FF" alt="Languages">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
</p>

<p align="center">
  Ulusoy Digital · Developer: Muzaffer Ulusoy · <a href="https://ulusoydigital.com">ulusoydigital.com</a>
</p>

---

## English

### Version 2.0 — What's new

- **Screen-recording invisibility** through the Windows `SetWindowDisplayAffinity` API. You see the prompter, OBS, Zoom, Teams, Loom and the Windows recorder do not.
- **Offline voice tracking** with the Vosk engine (English and Turkish). The next word is highlighted as you speak.
- **Click-through mode** (F8, or Ctrl+Shift+F8 as a fallback). Click the apps behind the prompter while it keeps tracking your voice. The hotkey can be changed in the editor.
- **Settings are saved** between launches: theme, font, size, speed, opacity, mirror mode, window position and last script.
- **Look & feel options**: font family, line spacing, side margin, and a custom highlight colour.
- **Microphone level meter** in the control bar, so you can see whether your voice is being picked up.
- **System tray**: closing the window hides it next to the clock. Use the tray menu to show it, restart from the top, or toggle click-through.
- **Auto-hide controls**: the header and control bar fade out while the script scrolls, and come back when you move the mouse or press a key.
- **Single instance**: a second copy cannot start and fight over the global hotkey.
- **Welcome guide**: a one-time list of shortcuts on first launch.
- **Vector icons** and a clean interface with no emoji.

### Requirements

- Windows 10 (version 2004 or later) or Windows 11
- Python 3.10 or newer
- A microphone

Install the dependencies:

```powershell
pip install -r requirements.txt
```

The first time you choose a language, Vosk downloads its speech model. This needs an internet connection once.

### Running

Double-click `run.bat`. To close the running prompter, use `kapat.bat`.

Or run it from a console to see any error messages:

```powershell
python main.py
```

### Keyboard shortcuts

| Key | Action |
| :--- | :--- |
| Space | Play / pause |
| F8 (or Ctrl+Shift+F8) | Toggle click-through mode |
| R | Reset to the beginning |
| G | Toggle stealth (screen-recording invisibility) |
| M | Mirror (for beam-splitter glass) |
| Up / Down | Increase / decrease font size |
| Left / Right | Step one word back / forward |
| Click a word | Jump to that word |
| Esc | Minimize |
| F11 | Maximize / restore |
| Ctrl+0 | Restore a comfortable window size |

### Settings and data

Settings are stored in `%APPDATA%\GhostPrompter\settings.json`. Delete this file to return to the defaults.

### License

MIT. See [LICENSE](LICENSE).

---

## Türkçe

### Sürüm 2.0 — Yenilikler

- **Ekran kaydında görünmezlik**: Windows `SetWindowDisplayAffinity` API'si ile prompter ekranda sizin için görünür kalır, OBS, Zoom, Teams, Loom ve Windows kayıt aracında ise görünmez.
- **Çevrimdışı ses takibi**: Vosk motoru ile Türkçe ve İngilizce. Konuştukça sıradaki kelime vurgulanır.
- **Tıklama modu** (F8, yedek olarak Ctrl+Shift+F8): Prompter açıkken arkadaki uygulamalara tıklayabilirsiniz, ses takibi çalışmaya devam eder. Kısayol editörden değiştirilebilir.
- **Ayarlar kaydedilir**: tema, yazı tipi, boyut, hız, opaklık, ayna modu, pencere konumu ve son metin bir sonraki açılışta hazırdır.
- **Görünüm seçenekleri**: yazı tipi, satır aralığı, kenar boşluğu ve kendi vurgu renginiz.
- **Mikrofon seviye göstergesi**: Ses algılanıyor mu, alt çubuktan görebilirsiniz.
- **Sistem tepsisi**: Pencereyi kapattığınızda saatin yanındaki tepsiye iner. Tepsi menüsünden göstererek, başa sararak veya tıklama modunu açıp kapatarak kontrol edebilirsiniz.
- **Otomatik gizlenen kontroller**: Metin akarken üst ve alt çubuk gizlenir, fareyi oynatınca veya bir tuşa basınca geri gelir.
- **Tek kopya**: İkinci bir kopya açılamaz, böylece genel kısayolu başka bir kopya ele geçiremez.
- **Karşılama rehberi**: İlk açılışta kısayolları anlatan tek seferlik bir pencere.
- **Vektör ikonlar** ve emojisiz, sade arayüz.

### Gereksinimler

- Windows 10 (2004 sürümü veya sonrası) ya da Windows 11
- Python 3.10 veya üzeri
- Bir mikrofon

Bağımlılıkları kurun:

```powershell
pip install -r requirements.txt
```

Dili ilk kez seçtiğinizde Vosk konuşma modelini indirir. Bunun için bir kez internet bağlantısı gerekir.

### Çalıştırma

`run.bat` dosyasına çift tıklayın. Açık prompteri kapatmak için `kapat.bat` kullanın.

Hata mesajlarını görmek için konsoldan çalıştırabilirsiniz:

```powershell
python main.py
```

### Klavye kısayolları

| Tuş | İşlev |
| :--- | :--- |
| Boşluk | Oynat / duraklat |
| F8 (veya Ctrl+Shift+F8) | Tıklama modunu aç / kapat |
| R | Başa sar |
| G | Gizlilik modunu aç / kapat (ekran kaydında görünmezlik) |
| M | Ayna modu (prompter camı için) |
| Yukarı / Aşağı | Yazı boyutunu büyüt / küçült |
| Sol / Sağ | Bir kelime geri / ileri |
| Kelimeye tıklama | O kelimeye atla |
| Esc | Küçült |
| F11 | Büyüt / eski boyuta dön |
| Ctrl+0 | Rahat pencere boyutuna dön |

### Ayarlar ve veriler

Ayarlar `%APPDATA%\GhostPrompter\settings.json` dosyasında saklanır. Varsayılanlara dönmek için bu dosyayı silin.

### Lisans

MIT. Ayrıntılar için [LICENSE](LICENSE).
