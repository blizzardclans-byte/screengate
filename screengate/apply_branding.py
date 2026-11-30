#!/usr/bin/env python3
"""
ScreenGate (Access Screen Gate) - markalasma betigi.

RustDesk kaynak kodunu ScreenGate'e donusturur: uygulama adi, exe adi,
simgeler, logo, renkler ve "Hakkinda" ekrani.

Tum ScreenGate degisiklikleri bu klasorde durur; RustDesk'in kendi dosyalari
ancak derleme sirasinda degistirilir. Boylece RustDesk'in yeni surumlerini
fork'a almak kolay olur.

Bir degistirme kaliplari bulunamazsa betik hata verir (RustDesk o dosyayi
degistirmis demektir; bu betikteki ilgili satir guncellenmelidir).

Kullanim (depo kokunden):  python3 screengate/apply_branding.py
"""
import os
import re
import shutil
import sys

APP_NAME = "ScreenGate"
FULL_NAME = "Access Screen Gate"
ORG = "com.asg.screengate"
COMPANY = "ASG"
DESCRIPTION = "ScreenGate Remote Desktop"
# Arayuzun vurgu rengi (butonlar, secili ogeler). Beyaz yaziyla okunur kalacak
# kadar koyu bir amber tonu.
ACCENT_RGB = "B45F06"
# Hakkinda ekranindaki bilgi kutusunun rengi (logodaki lacivert).
ABOUT_BOX_RGB = "14213D"

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASSETS = os.path.join(ROOT, "screengate", "assets")


def source_url():
    url = os.environ.get("SCREENGATE_SOURCE_URL", "").strip()
    if url:
        return url
    repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    server = os.environ.get("GITHUB_SERVER_URL", "https://github.com").strip()
    if repo:
        return f"{server}/{repo}"
    return "https://github.com/KULLANICI_ADI/screengate"


def path(rel):
    return os.path.join(ROOT, *rel.split("/"))


def edit(rel, replacements, regex=False):
    """replacements: [(eski, yeni), ...] - her eski metin en az bir kez bulunmali."""
    p = path(rel)
    with open(p, "r", encoding="utf-8", newline="") as f:
        text = f.read()
    # Windows'ta git dosyalari CRLF satir sonlariyla cikarabilir; cok satirli
    # kaliplar dosyanin kendi satir sonuna cevrilir.
    crlf = "\r\n" in text
    for old, new in replacements:
        if crlf and not regex:
            old = old.replace("\r\n", "\n").replace("\n", "\r\n")
            new = new.replace("\r\n", "\n").replace("\n", "\r\n")
        if regex:
            text, n = re.subn(old, new, text)
        else:
            n = text.count(old)
            text = text.replace(old, new)
        if n == 0:
            # Zaten uygulanmissa (ikinci calistirma) sorun yok.
            check = new if not regex else None
            if check is not None and check in text:
                continue
            sys.exit(f"[ScreenGate] HATA: '{rel}' icinde kalip bulunamadi:\n  {old!r}")
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print(f"[ScreenGate] duzenlendi: {rel}")


def copy(src_name, dst_rel):
    shutil.copyfile(os.path.join(ASSETS, src_name), path(dst_rel))
    print(f"[ScreenGate] kopyalandi: {src_name} -> {dst_rel}")


def main():
    url = source_url()
    print(f"[ScreenGate] kaynak kod adresi: {url}")

    # 1) Uygulama adi ve ayar klasoru (Rust cekirdegi)
    edit("libs/hbb_common/src/config.rs", [
        ('APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned())',
         f'APP_NAME: RwLock<String> = RwLock::new("{APP_NAME}".to_owned())'),
        ('ORG: RwLock<String> = RwLock::new("com.carriez".to_owned())',
         f'ORG: RwLock<String> = RwLock::new("{ORG}".to_owned())'),
    ])

    copyright_line = (f"{APP_NAME} ({FULL_NAME}) - RustDesk tabanlidir. "
                      "RustDesk (c) Purslane Tech Pte. Ltd. AGPL-3.0")

    # 2) Exe dosya bilgileri (Ozellikler > Ayrintilar)
    edit("Cargo.toml", [
        (r'LegalCopyright = "[^"]*"', f'LegalCopyright = "{copyright_line}"'),
        (r'ProductName = "RustDesk"', f'ProductName = "{APP_NAME}"'),
        (r'FileDescription = "RustDesk Remote Desktop"', f'FileDescription = "{DESCRIPTION}"'),
        (r'OriginalFilename = "rustdesk.exe"', f'OriginalFilename = "{APP_NAME}.exe"'),
    ], regex=True)
    edit("libs/portable/Cargo.toml", [
        (r'LegalCopyright = "[^"]*"', f'LegalCopyright = "{copyright_line}"'),
        (r'ProductName = "RustDesk"', f'ProductName = "{APP_NAME}"'),
        (r'FileDescription = "RustDesk Remote Desktop"', f'FileDescription = "{DESCRIPTION}"'),
        (r'OriginalFilename = "rustdesk.exe"', f'OriginalFilename = "{APP_NAME}.exe"'),
    ], regex=True)
    edit("flutter/windows/runner/Runner.rc", [
        (r'VALUE "CompanyName", "[^"]*"', f'VALUE "CompanyName", "{COMPANY}"'),
        (r'VALUE "FileDescription", "[^"]*"', f'VALUE "FileDescription", "{DESCRIPTION}"'),
        (r'VALUE "InternalName", "rustdesk"', f'VALUE "InternalName", "{APP_NAME}"'),
        (r'VALUE "OriginalFilename", "rustdesk.exe"', f'VALUE "OriginalFilename", "{APP_NAME}.exe"'),
        (r'VALUE "ProductName", "RustDesk"', f'VALUE "ProductName", "{APP_NAME}"'),
        (r'VALUE "LegalCopyright", "[^"]*"', f'VALUE "LegalCopyright", "{copyright_line}"'),
    ], regex=True)

    # 3) Exe adi: ScreenGate.exe
    edit("flutter/windows/CMakeLists.txt", [
        ('set(BINARY_NAME "rustdesk")', f'set(BINARY_NAME "{APP_NAME}")'),
    ])

    # 4) Pencere basligindaki yazi
    edit("flutter/lib/desktop/widgets/tabbar_widget.dart", [
        (r'"RustDesk",(\s*)style: TextStyle\(fontSize: 13\)',
         f'"{APP_NAME}",\\1style: TextStyle(fontSize: 13)'),
    ], regex=True)

    # 5) Arayuz vurgu rengi (RustDesk mavisi yerine amber)
    edit("flutter/lib/common.dart", [
        ("static const Color accent = Color(0xFF0071FF);",
         f"static const Color accent = Color(0xFF{ACCENT_RGB});"),
        ("static const Color accent50 = Color(0x770071FF);",
         f"static const Color accent50 = Color(0x77{ACCENT_RGB});"),
        ("static const Color accent80 = Color(0xAA0071FF);",
         f"static const Color accent80 = Color(0xAA{ACCENT_RGB});"),
    ])

    # 6) Hakkinda ekrani: lisans bildirimi ve kaynak kod baglantisi (AGPL geregi)
    edit("flutter/lib/desktop/pages/desktop_setting_page.dart", [
        ("launchUrlString('https://rustdesk.com/privacy.html');",
         f"launchUrlString('{url}');"),
        ("launchUrlString('https://rustdesk.com');",
         f"launchUrlString('{url}');"),
        ("decoration: const BoxDecoration(color: Color(0xFF2c8cff)),",
         f"decoration: const BoxDecoration(color: Color(0xFF{ABOUT_BOX_RGB})),"),
        ("'Copyright © ${DateTime.now().toString().substring(0, 4)} Purslane Tech Pte. Ltd.\\n$license',",
         f"'{APP_NAME} ({FULL_NAME})\\n"
         "RustDesk tabanlıdır — RustDesk Copyright © Purslane Tech Pte. Ltd.\\n"
         "Lisans: GNU AGPL-3.0\\n"
         f"Kaynak kod: {url}\\n$license',"),
    ])

    # 7) Ana ekran sadelestirme
    #    - Logonun ustundeki "Powered by RustDesk" yazisi kaldirilir;
    #      RustDesk atfi ve lisans bildirimi Ayarlar > Hakkinda ekranindadir.
    #    - Alttaki "Daha hizli baglanti icin kendi sunucunuzu kurun" ipucu kaldirilir.
    edit("flutter/lib/common.dart", [
        ('if (bind.mainGetBuildinOption(key: "hide-powered-by-me") == \'Y\') {',
         'if (true) { // ScreenGate: RustDesk atfi Hakkinda ekraninda'),
    ])
    edit("flutter/lib/desktop/pages/connection_page.dart", [
        ("offstage: !(!_svcStopped.value &&\n                stateGlobal.svcStatus.value == SvcStatus.ready &&\n                _svcIsUsingPublicServer.value),",
         "offstage: true, // ScreenGate: sunucu ipucu gizli"),
    ])

    #    - Parolanin yanindaki kalem simgesi ayarlar sayfasina gitmek yerine
    #      dogrudan "Kalici parola olustur" penceresini acar. Kalici parola
    #      kaydedilince "iki parolayi da kullan" modu secilir: hem kalici hem
    #      tek kullanimlik parola calisir.
    edit("flutter/lib/desktop/pages/desktop_home_page.dart", [
        ("message: translate('Change Password'),",
         "message: translate('Set permanent password'),"),
        ("                          onTap: () => DesktopSettingPage.switch2page(\n"
         "                              SettingsTabKey.safety),",
         "                          onTap: () => setPasswordDialog(\n"
         "                              notEmptyCallback: () async {\n"
         "                            await gFFI.serverModel\n"
         "                                .setVerificationMethod(kUseBothPasswords);\n"
         "                            await gFFI.serverModel.updatePasswordModel();\n"
         "                          }), // ScreenGate: dogrudan kalici parola"),
    ])

    # 8) Turkce ceviri duzeltmesi ("kabul etme" olumsuz anlam veriyordu)
    edit("src/lang/tr.rs", [
        ('("Accept sessions via password", "Oturumları parola ile kabul etme"),',
         '("Accept sessions via password", "Oturumları parola ile kabul et"),'),
    ])

    # 9) Simgeler ve logo
    copy("icon.ico", "res/icon.ico")
    copy("tray-icon.ico", "res/tray-icon.ico")
    copy("icon-1024.png", "res/icon.png")
    copy("icon-32.png", "res/32x32.png")
    copy("icon-64.png", "res/64x64.png")
    copy("icon-128.png", "res/128x128.png")
    copy("icon-256.png", "res/128x128@2x.png")
    copy("icon.ico", "flutter/windows/runner/resources/app_icon.ico")
    copy("icon.svg", "flutter/assets/icon.svg")
    copy("icon-256.png", "flutter/assets/icon.png")
    copy("icon.ico", "flutter/assets/icon.ico")
    copy("logo.png", "flutter/assets/logo.png")
    copy("logo_light.png", "flutter/assets/logo_light.png")
    copy("logo_dark.png", "flutter/assets/logo_dark.png")

    print(f"[ScreenGate] markalasma tamam: {APP_NAME}")


if __name__ == "__main__":
    main()
