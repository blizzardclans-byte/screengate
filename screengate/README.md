# ScreenGate (Access Screen Gate)

ScreenGate, açık kaynaklı uzak masaüstü programı **RustDesk** tabanlı bir sürümdür.
Ad, simge, logo, renkler ve "Hakkında" ekranı ScreenGate'e göre değiştirilmiştir;
uzaktan bağlanma, dosya aktarımı, pano paylaşımı ve sohbet RustDesk'ten gelir.

- Lisans: GNU AGPL-3.0 (bkz. depo kökündeki `LICENCE`)
- RustDesk: https://github.com/rustdesk/rustdesk, Copyright © Purslane Tech Pte. Ltd.

## Bu klasörde ne var

| Dosya | Görevi |
|---|---|
| `apply_branding.py` | Derlemeden önce RustDesk kodunu ScreenGate'e çevirir (ad, exe adı, simgeler, renk, Hakkında ekranı) |
| `assets/` | Simge (`icon.ico`, `tray-icon.ico`, PNG'ler, `icon.svg`) ve logo (`logo_light.png`, `logo_dark.png`) |
| `../.github/workflows/screengate-windows.yml` | GitHub'ın sunucularında `ScreenGate.exe` üreten derleme |

RustDesk'in kendi dosyaları depoda **değiştirilmez**; değişiklikler yalnızca derleme
sırasında uygulanır. Bu sayede RustDesk'in yeni sürümleri fork'a kolayca alınabilir.

## ScreenGate.exe nasıl üretilir

1. GitHub'da `rustdesk/rustdesk` deposunu kendi hesabına **fork**la (adını `screengate` yapabilirsin).
2. Bu `screengate/` klasörünü ve `.github/workflows/screengate-windows.yml` dosyasını fork'una ekle.
3. Fork'unda **Actions** sekmesine gir, "I understand my workflows, go ahead and enable them" düğmesine bas.
4. Soldan **ScreenGate Windows**'u seç, **Run workflow** düğmesine bas.
5. Derleme yaklaşık 1–1,5 saat sürer. Bitince deponun **Releases** sayfasında `ScreenGate.exe` hazır olur.

`ScreenGate.exe` tek dosyadır, kurulum gerektirmez. Çift tıklayınca açılır; istenirse
program içinden bilgisayara kurulabilir.

## Sık değiştirilecek ayarlar

`apply_branding.py` dosyasının en üstünde:

- `APP_NAME`, `FULL_NAME`: programın adı
- `ACCENT_RGB`: arayüzün vurgu rengi (butonlar vb.)
- `ABOUT_BOX_RGB`: Hakkında ekranındaki kutunun rengi

Simgeyi değiştirmek için `assets/` içindeki dosyaları aynı adlarla değiştirmen yeterli.

## Kendi sunucun olursa

Program varsayılan olarak RustDesk'in herkese açık sunucularını kullanır. Kendi sunucunu
(ör. ücretsiz bir VPS üzerinde `rustdesk-server`) kurduğunda adresini ve anahtarını
programın **Ayarlar > Ağ > ID/Relay sunucusu** bölümüne girebilir ya da bu betiğe
ekleyip exe'nin içine gömebilirsin.

## RustDesk güncellenince

Fork'unda GitHub'ın **Sync fork** düğmesine bas, sonra derlemeyi yeniden çalıştır.
Derleme `apply_branding.py` adımında hata verirse RustDesk ilgili dosyayı değiştirmiş
demektir; hata mesajı hangi dosyada hangi satırın bulunamadığını yazar.
