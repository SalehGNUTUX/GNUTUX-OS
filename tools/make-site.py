#!/usr/bin/env python3
"""GNUTUX OS — website (GitHub Pages, served from docs/).

Run from the repository root:  python3 tools/make-site.py
Writes docs/index.html (Arabic, right-to-left) and docs/en/index.html (English)
from the same content below, plus docs/assets/site.css. Images live in
docs/assets (copied from the system files; see PLAN-AR.md).
"""
from pathlib import Path
import html

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
REPO = "https://github.com/SalehGNUTUX/GNUTUX-OS"
ISO_STD = "https://sourceforge.net/projects/gnutux-os/files/gnutux-os/26.11.28/gnutux-os-26.11.28.iso/download"
ISO_STD_GH = "https://github.com/SalehGNUTUX/GNUTUX-OS/releases/tag/gnutux-os-26.11.28"
SF_FILES = "https://sourceforge.net/projects/gnutux-os/files/"
ISO_PRO = "https://sourceforge.net/projects/gnutux-os/files/gnutux-os-pro/26.11.28/gnutux-os-pro-26.11.28.iso/download"
ISO_PRO_GH = "https://github.com/SalehGNUTUX/GNUTUX-OS/releases/tag/gnutux-os-pro-26.11.28"
ISO_LITE = "https://sourceforge.net/projects/gnutux-os/files/gnutux-os-lite/26.11.29/gnutux-os-lite-26.11.29.iso/download"
ISO_LITE_GH = "https://github.com/SalehGNUTUX/GNUTUX-OS/releases/tag/gnutux-os-lite-26.11.29"
LITE_GB = {"ar": "LITE_SIZE", "en": "LITE_SIZE"}  # filled in once the ISO is built
ISO_FILE = "gnutux-os-26.11.28.iso"
GNUTUX = "https://salehgnutux.github.io/gnutux/"

T = {
"ar": {
  "dir": "rtl", "lang": "ar", "other": ("English", "en/"), "root": "",
  "title": "GNUTUX OS — نظام ذري بهوية عربية",
  "desc": "GNUTUX OS توزيعة لينكس ذرية مبنية على Fedora Kinoite وKDE Plasma، بهوية عربية بالأسود والذهبي، للعمل والدراسة والألعاب.",
  "nav": [("#features", "المزايا"), ("#editions", "الإصدارات"), ("#look", "المظهر"), ("#install", "التثبيت")],
  "status": "نسخة اختبارية متاحة للتجربة",
  "hero_title": "GNUTUX OS",
  "hero_sub": "نظام ذري سريع وآمن بهوية عربية، بالأسود والذهبي. مبني على Fedora Kinoite وسطح مكتب KDE Plasma، جاهز للعمل والدراسة والألعاب منذ اللحظة الأولى.",
  "cta_install": "كيف أثبّته؟", "cta_github": "المشروع على GitHub",
  "features_title": "لماذا GNUTUX OS؟",
  "features": [
    ("🛡️", "ذري لا ينكسر", "النظام صورة واحدة كاملة لا تُعدَّل أجزاؤها. وإذا ظهرت مشكلة بعد تحديث، تختار النسخة السابقة من قائمة الإقلاع."),
    ("⚡", "تحديث بلا انتظار", "يُجهَّز التحديث في الخلفية، ويُطبَّق عند إعادة التشغيل التالية العادية، دون شاشة تثبيت ولا انتظار."),
    ("🌙", "هوية عربية كاملة", "قائمة إقلاع وشاشة إقلاع وشاشة دخول وسطح مكتب بالأسود والذهبي، ولوحة المفاتيح العربية جاهزة بجانب لوحتك (Alt+Shift)."),
    ("✨", "ترحيب يتجدد", "شاشة ترحيب بالعربية والإنجليزية والفرنسية، تعرض «ما الجديد» بعد كل تحديث، وتثبّت الحزم الإضافية بنقرة."),
    ("🎮", "ألعاب وبرامج ويندوز", "Steam وProton وLutris وHeroic وWine 11 مع DXVK وMangoHud وGamescope، بإعدادات جاهزة."),
    ("🤖", "تطبيقات أندرويد", "Waydroid يُجهَّز تلقائياً عند أول إقلاع، ومعه متجر F-Droid."),
    ("🧩", "العتاد والتعريفات", "أداة تعرض كل قطعة في جهازك وتعريفها (حرّ أو مغلق)، وتثبّت تعريف NVIDIA المناسب لبطاقتك بنقرة."),
    ("🎨", "تخصيص KDE جاهز", "ستة أنماط لسطح المكتب بألوان GNUTUX، منها شريط القوائم الشاملة في الأعلى، ومجموعة خلفيات خاصة."),
    ("🔀", "ثلاثة إصدارات تنتقل بينها بنقرة", "الخفيف والقياسي والشامل: ابدأ بما يناسب جهازك، ثم انتقل إلى غيره من شاشة الترحيب دون إعادة تثبيت، وتبقى ملفاتك كما هي."),
  ],
  "apps_title": "برامج GNUTUX مدمجة",
  "apps_sub": "من مشاريع GNUTUX، جاهزة في الإصدارين القياسي والشامل (ويأتي الخفيف بـ GT-STACER وحده):",
  "apps": [("GT-STACER", "مراقبة النظام وتنظيفه"), ("GT-SALAT", "مواقيت الصلاة والأذكار"), ("مشكاة", "تعليم الأطفال"),
           ("GT-IpNet", "التحكم في الشبكة"), ("GT-MARKDAWIN", "محرر Markdown")],
  "extras_title": "ومعها برامج مستقلة مختارة:",
  "extras": [("ArtCraft Launcher", "تثبيت برامج Craft"), ("XDM", "مدير التنزيل"), ("Gear Lever", "إدارة AppImage")],
  "editions_title": "ثلاثة إصدارات، وللقياسي والشامل نسخ NVIDIA",
  "ed_lite": "GNUTUX OS الخفيف", "ed_lite_sub": "الأصغر حجماً، والباقي بنقرة",
  "ed_std": "GNUTUX OS القياسي", "ed_std_sub": "للعمل والدراسة والاستعمال اليومي",
  "ed_pro": "GNUTUX OS الشامل", "ed_pro_sub": "القياسي مع الألعاب والإنتاج جاهزة",
  "rows": [
    ("الأساس والهوية والترحيب وكل صيغ الوسائط", True, True, True),
    ("الانتقال بين الإصدارات بنقرة", True, True, True),
    ("برامج GNUTUX", "GT-STACER", True, True),
    ("LibreOffice وVLC وOkular وبرامج ويندوز عبر Bottles", "حزمة بنقرة", True, True),
    ("تطبيقات أندرويد مع F-Droid", "بالانتقال إلى القياسي", True, True),
    ("Wine 11 أصلي مع DXVK", "حزمة بنقرة", "حزمة بنقرة", True),
    ("Steam وLutris وHeroic وProton", "حزمة بنقرة", "حزمة بنقرة", True),
    ("Kdenlive وOBS وAudacity وGIMP وInkscape", "حزمة بنقرة", "حزمة بنقرة", True),
    ("DaVinci Resolve", "بنقرة", "بنقرة", "بنقرة"),
  ],
  "nvidia_note": "لبطاقات NVIDIA: نسخة لكل إصدار بالتعريف المغلق، لبطاقات RTX 20 وGTX 16 وأحدث، ونسخة بالتعريف 580 لبطاقات GTX 900 وGTX 10. وأداة «العتاد والتعريفات» تختار المناسب لبطاقتك. ومن يحتاج تعريف NVIDIA في الخفيف ينتقل به إلى نسخة NVIDIA من القياسي.",
  "look_title": "المظهر", "look_sub": "أسود وذهبي من قائمة الإقلاع حتى سطح المكتب.",
  "shots": [("grub.jpg", "قائمة الإقلاع"), ("boot.jpg", "شاشة الإقلاع"), ("welcome-ar.jpg", "شاشة الترحيب"),
            ("games-ar.jpg", "الألعاب والإنتاج (الشامل)"), ("bundles-ar.jpg", "حزم إضافية (القياسي)"),
            ("editions-ar.jpg", "الإصدارات والانتقال بينها")],
  "layouts_title": "ستة أنماط لسطح المكتب",
  "layouts": [("classic", "كلاسيكي"), ("modern", "حديث"), ("dock", "الرصيف"), ("centered", "في الوسط"),
              ("unity", "يونيتي"), ("topbar", "علوي بسيط")],
  "walls_title": "خلفيات GNUTUX",
  "walls": [("GNUTUX-3D", "ثلاثي الأبعاد"), ("GNUTUX", "الذهبي"), ("GNUTUX-Glass-Logo", "زجاجي بالشعار"),
            ("GNUTUX-Glass", "زجاجي"), ("GNUTUX-Arabesque", "أرابيسك"), ("GNUTUX-Waves", "أمواج"), ("GNUTUX-Minimal", "بسيط")],
  "install_title": "التثبيت",
  "install_status": "ملفات ISO للإصدارات الثلاثة متاحة الآن للتجربة (نسخة اختبارية): أقلع من الملف وجرّب النظام دون تثبيت، ثم ثبّته إن شئت.",
  "iso_lite": "تنزيل GNUTUX OS الخفيف ({size} جيجابايت)", "iso_lite_gh": "الخفيف من GitHub (أجزاء)",
  "iso": "تنزيل ISO", "soon": "قريباً",
  "iso_std": "تنزيل GNUTUX OS القياسي (7.9 جيجابايت)", "iso_gh": "من GitHub (أجزاء)", "sf_files": "كل الملفات على SourceForge",
  "dl_note": "رابط مباشر من SourceForge لملف واحد كامل. تحقق منه بعد التنزيل بملف البصمة SHA-256 المرفق.", "other_ways": "طرق أخرى: أمر واحد، أو تجميع الأجزاء من GitHub", "iso_pro": "تنزيل GNUTUX OS الشامل (8.7 جيجابايت)", "iso_pro_gh": "الشامل من GitHub (أجزاء)", "pro_note": "الإصدار الشامل يثبّت بقية تطبيقاته (Steam وLutris وHeroic وKdenlive وOBS…) من الإنترنت عند أول إقلاع بعد التثبيت.",
  "iso_note": "نسخة اختبارية: الملف مقسّم إلى خمسة أجزاء لأن GitHub لا يقبل ملفاً أكبر من 2 جيجابايت. نزّل الأجزاء كلها وملف البصمة إلى مجلد واحد، ثم اجمعها وتحقق منها:",
  "one_title": "تنزيل وتجميع وتحقق بأمر واحد",
  "one_linux": "على لينكس: الصق هذا الأمر في الطرفية، فينزّل أحدث نسخة ويجمعها ويتحقق منها في المجلد الحالي:",
  "one_win": "على ويندوز: الصق هذا الأمر في PowerShell، فيُحفظ الملف في مجلد التنزيلات:",
  "manual": "أو اجمع الأجزاء يدوياً",
  "join_linux": "على لينكس: جمع الأجزاء", "join_check": "التحقق من سلامة الملف (يجب أن تظهر كلمة OK):",
  "join_win": "على ويندوز (موجّه الأوامر cmd): جمع الأجزاء",
  "usb_note": "ثم اكتب الملف على ذاكرة USB بسعة 8 جيجابايت أو أكثر ببرنامج Fedora Media Writer أو Ventoy، وأقلع منها واختر «Try GNUTUX OS».",
  "rebase_title": "من نظام Fedora ذري مثبّت (Kinoite أو Silverblue)",
  "rebase_note": "يمكنك التحويل إليه مباشرة بالأوامر الأربعة التالية. للإصدار الشامل ضع gnutux-os-pro مكان gnutux-os، وللخفيف gnutux-os-lite، ولبطاقات NVIDIA استعمل gnutux-os-nvidia أو gnutux-os-nvidia-580 (أو مثيليهما للشامل).",
  "req_title": "المتطلبات",
  "req": ["معالج 64 بت، وذاكرة 8 جيجابايت (4 جيجابايت كحد أدنى)", "مساحة 64 جيجابايت على الأقل", "إقلاع UEFI، والإقلاع الآمن مدعوم"],
  "footer_credit": "مبني على Fedora Kinoite وKDE Plasma بأداة BlueBuild. خطة المشروع مستوحاة من توزيعة سديم.",
  "footer_license": "الرخصة: GPL-3.0",
  "gnutux_projects": "مشاريع GNUTUX",
},
"en": {
  "dir": "ltr", "lang": "en", "other": ("العربية", "../"), "root": "../",
  "title": "GNUTUX OS — an atomic system with an Arabic identity",
  "desc": "GNUTUX OS is an atomic Linux distribution built on Fedora Kinoite and KDE Plasma, with an Arabic identity in black and gold, for work, study and games.",
  "nav": [("#features", "Features"), ("#editions", "Editions"), ("#look", "Look"), ("#install", "Install")],
  "status": "Test release available to try",
  "hero_title": "GNUTUX OS",
  "hero_sub": "A fast, safe atomic system with an Arabic identity, in black and gold. Built on Fedora Kinoite and KDE Plasma, ready for work, study and games from the very first boot.",
  "cta_install": "How to install", "cta_github": "Project on GitHub",
  "features_title": "Why GNUTUX OS?",
  "features": [
    ("🛡️", "Atomic and unbreakable", "The system is one complete image that is never changed piece by piece. If an update causes trouble, pick the previous version in the boot menu."),
    ("⚡", "Updates with no waiting", "Updates are prepared in the background and apply at your next normal restart: no install screen, no waiting."),
    ("🌙", "A full Arabic identity", "Boot menu, boot splash, login screen and desktop in black and gold, with the Arabic keyboard ready next to yours (Alt+Shift)."),
    ("✨", "A welcome that stays current", "A welcome screen in Arabic, English and French that shows what's new after every update and installs extra bundles in one click."),
    ("🎮", "Games and Windows programs", "Steam, Proton, Lutris, Heroic and Wine 11 with DXVK, MangoHud and Gamescope, already configured."),
    ("🤖", "Android apps", "Waydroid sets itself up on first boot, with the F-Droid store."),
    ("🧩", "Hardware and drivers", "A tool that shows every part of your computer and its driver (free or proprietary), and installs the right NVIDIA driver in one click."),
    ("🎨", "KDE, customized", "Six desktop layouts in the GNUTUX colors, including a global menu bar on top, and a wallpaper collection."),
    ("🔀", "Three editions, one click apart", "Lite, Standard and Pro: start with what suits your computer, then switch from the welcome screen without reinstalling; your files stay."),
  ],
  "apps_title": "GNUTUX apps built in",
  "apps_sub": "From the GNUTUX projects, ready in the Standard and Pro editions (Lite ships GT-STACER only):",
  "apps": [("GT-STACER", "System monitor and cleaner"), ("GT-SALAT", "Prayer times and adhkar"), ("Mishkat", "Learning for children"),
           ("GT-IpNet", "Network control"), ("GT-MARKDAWIN", "Markdown editor")],
  "extras_title": "Plus selected independent apps:",
  "extras": [("ArtCraft Launcher", "Craft apps installer"), ("XDM", "Download manager"), ("Gear Lever", "AppImage manager")],
  "editions_title": "Three editions; Standard and Pro have NVIDIA versions",
  "ed_lite": "GNUTUX OS Lite", "ed_lite_sub": "The smallest; the rest is one click away",
  "ed_std": "GNUTUX OS", "ed_std_sub": "For work, study and everyday use",
  "ed_pro": "GNUTUX OS Pro", "ed_pro_sub": "Standard plus gaming and production, ready",
  "rows": [
    ("Base, identity, welcome, every media format", True, True, True),
    ("Switch editions in one click", True, True, True),
    ("GNUTUX apps", "GT-STACER", True, True),
    ("LibreOffice, VLC, Okular, Windows programs through Bottles", "One-click bundle", True, True),
    ("Android apps with F-Droid", "By switching to Standard", True, True),
    ("Native Wine 11 with DXVK", "One-click bundle", "One-click bundle", True),
    ("Steam, Lutris, Heroic, Proton", "One-click bundle", "One-click bundle", True),
    ("Kdenlive, OBS, Audacity, GIMP, Inkscape", "One-click bundle", "One-click bundle", True),
    ("DaVinci Resolve", "One click", "One click", "One click"),
  ],
  "nvidia_note": "For NVIDIA cards: a version of each edition with the proprietary driver for RTX 20, GTX 16 and newer, and one with driver 580 for GTX 900 and GTX 10. The \"Hardware and drivers\" tool picks the right one for your card. On Lite, installing the NVIDIA driver moves you to the Standard NVIDIA version.",
  "look_title": "The look", "look_sub": "Black and gold from the boot menu to the desktop.",
  "shots": [("grub.jpg", "Boot menu"), ("boot.jpg", "Boot splash"), ("welcome-en.jpg", "Welcome screen"),
            ("games-en.jpg", "Games and production (Pro)"), ("bundles-en.jpg", "Extra bundles (Standard)"),
            ("editions-en.jpg", "Editions, and switching between them")],
  "layouts_title": "Six desktop layouts",
  "layouts": [("classic", "Classic"), ("modern", "Modern"), ("dock", "Dock"), ("centered", "Centered"),
              ("unity", "Unity"), ("topbar", "Top minimal")],
  "walls_title": "GNUTUX wallpapers",
  "walls": [("GNUTUX-3D", "3D"), ("GNUTUX", "Gold"), ("GNUTUX-Glass-Logo", "Glass logo"),
            ("GNUTUX-Glass", "Glass"), ("GNUTUX-Arabesque", "Arabesque"), ("GNUTUX-Waves", "Waves"), ("GNUTUX-Minimal", "Minimal")],
  "install_title": "Install",
  "install_status": "The ISOs of all three editions are available to try now (test release): boot one and try the system without installing, then install it if you like.",
  "iso_lite": "Download GNUTUX OS Lite ({size} GB)", "iso_lite_gh": "Lite from GitHub (parts)",
  "iso": "Download ISO", "soon": "Soon",
  "iso_std": "Download GNUTUX OS Standard (7.9 GB)", "iso_gh": "From GitHub (parts)", "sf_files": "All files on SourceForge",
  "dl_note": "A direct SourceForge link to one complete file. Verify it after downloading with the SHA-256 checksum file next to it.", "other_ways": "Other ways: one command, or joining the parts from GitHub", "iso_pro": "Download GNUTUX OS Pro (8.7 GB)", "iso_pro_gh": "Pro from GitHub (parts)", "pro_note": "The Pro edition installs its other apps (Steam, Lutris, Heroic, Kdenlive, OBS...) from the internet at the first boot after installation.",
  "iso_note": "Test release: the file is split into five parts because GitHub accepts files up to 2 GB. Download every part and the checksum file into one folder, then join and verify them:",
  "one_title": "Download, join and verify in one command",
  "one_linux": "On Linux: paste this command in a terminal; it downloads the newest version, joins and verifies it in the current folder:",
  "one_win": "On Windows: paste this command in PowerShell; the file is saved in your Downloads folder:",
  "manual": "Or join the parts by hand",
  "join_linux": "On Linux: join the parts", "join_check": "Verify the file (it must print OK):",
  "join_win": "On Windows (cmd): join the parts",
  "usb_note": "Then write it to a USB stick of 8 GB or more with Fedora Media Writer or Ventoy, boot from it and choose \"Try GNUTUX OS\".",
  "rebase_title": "From an installed Fedora Atomic system (Kinoite or Silverblue)",
  "rebase_note": "You can switch to it directly. Replace gnutux-os with gnutux-os-pro for the Pro edition or gnutux-os-lite for Lite, and add -nvidia or -nvidia-580 for NVIDIA cards:",
  "req_title": "Requirements",
  "req": ["64-bit processor and 8 GB of memory (4 GB minimum)", "At least 64 GB of storage", "UEFI boot (Secure Boot supported)"],
  "footer_credit": "Built on Fedora Kinoite and KDE Plasma with BlueBuild. The project plan was inspired by the Sadeem distribution.",
  "footer_license": "License: GPL-3.0",
  "gnutux_projects": "GNUTUX projects",
},
}

CMDS = ["rpm-ostree rebase ostree-unverified-registry:ghcr.io/salehgnutux/gnutux-os:latest",
        "systemctl reboot",
        "rpm-ostree rebase ostree-image-signed:docker://ghcr.io/salehgnutux/gnutux-os:latest",
        "systemctl reboot"]
STEPS = {
    "ar": ["التحويل إلى صورة GNUTUX OS (أول مرة دون التحقق من التوقيع، لأن مفتاح التحقق يصل مع الصورة نفسها):",
           "إعادة التشغيل:",
           "بعد الإقلاع الأول، الانتقال إلى الصورة الموقّعة لتتحقق التحديثات من توقيعها دائماً:",
           "إعادة التشغيل مرة أخيرة:"],
    "en": ["Switch to the GNUTUX OS image (the first time without signature checking: the verification key arrives with the image itself):",
           "Restart:",
           "After the first boot, switch to the signed image so every update is verified:",
           "Restart one last time:"],
}
COPY = {"ar": ("نسخ", "نُسخ ✓"), "en": ("Copy", "Copied ✓")}

CSS = """
:root { --gold:#D9AA2A; --gold-hi:#EED229; --ink:#F1E9D2; --muted:#A39C8A; --bg:#07060A; --glass:rgba(30,28,22,.55);
        --line:rgba(217,170,42,.32); }
* { box-sizing:border-box; }
html { scroll-behavior:smooth; }
body { margin:0; background:var(--bg); color:var(--ink); line-height:1.7;
       font-family:"Noto Kufi Arabic","Noto Sans Arabic","Noto Sans","Segoe UI",system-ui,sans-serif; }
a { color:var(--gold-hi); }
.wrap { max-width:1140px; margin:0 auto; padding:0 22px; }
header.top { position:sticky; top:0; z-index:10; backdrop-filter:blur(14px); background:rgba(7,6,10,.72);
             border-bottom:1px solid var(--line); }
header.top .wrap { display:flex; align-items:center; gap:18px; height:64px; }
.brand { display:flex; align-items:center; gap:10px; font-weight:800; color:var(--gold-hi); text-decoration:none; font-size:1.15rem; }
.brand img { width:36px; height:36px; }
nav { display:flex; gap:18px; margin-inline-start:auto; flex-wrap:wrap; }
nav a { color:var(--ink); text-decoration:none; opacity:.85; }
nav a:hover { color:var(--gold-hi); opacity:1; }
.lang { border:1px solid var(--line); border-radius:999px; padding:2px 12px; text-decoration:none; }
.hero { position:relative; min-height:min(86vh,860px); display:flex; align-items:center; overflow:hidden; }
.hero::before { content:""; position:absolute; inset:0; background:url(%ROOT%assets/hero.jpg) center/cover no-repeat; }
.hero::after { content:""; position:absolute; inset:0;
               background:linear-gradient(180deg,rgba(7,6,10,.35),rgba(7,6,10,.55) 55%,var(--bg)); }
.hero .wrap { position:relative; z-index:1; text-align:center; padding-top:min(26vh,240px); padding-bottom:40px; }
.badge { display:inline-block; background:rgba(217,170,42,.16); border:1px solid var(--line); color:var(--gold-hi);
         border-radius:999px; padding:4px 16px; font-size:.9rem; }
.hero h1 { font-size:clamp(2.6rem,7vw,5rem); margin:.3em 0 .1em; color:var(--gold-hi); letter-spacing:.02em;
           text-shadow:0 4px 30px rgba(0,0,0,.8); }
.hero p { max-width:720px; margin:0 auto 1.6em; font-size:1.15rem; text-shadow:0 2px 14px rgba(0,0,0,.9); }
.btn { display:inline-block; padding:.7em 1.6em; border-radius:12px; font-weight:700; text-decoration:none; margin:.3em; }
.btn.gold { background:linear-gradient(180deg,var(--gold-hi),var(--gold)); color:#120E05; }
.btn.glass { background:rgba(217,170,42,.10); border:1px solid rgba(217,170,42,.5); color:var(--ink); }
.btn.off { opacity:.55; pointer-events:none; }
section { padding:72px 0; }
h2 { color:var(--gold-hi); font-size:clamp(1.6rem,3.5vw,2.3rem); margin:0 0 .3em; }
.sub { color:var(--muted); margin:0 0 1.8em; }
.grid { display:grid; gap:18px; grid-template-columns:repeat(auto-fill,minmax(250px,1fr)); }
.card { background:var(--glass); border:1px solid var(--line); border-radius:18px; padding:22px;
        box-shadow:inset 0 1px rgba(255,240,200,.07),0 12px 30px rgba(0,0,0,.45); }
.card h3 { margin:.2em 0 .3em; color:var(--ink); font-size:1.1rem; }
.card p { margin:0; color:var(--muted); }
.icon { font-size:1.7rem; }
.apps { display:flex; flex-wrap:wrap; gap:10px; }
.apps span { background:var(--glass); border:1px solid var(--line); border-radius:999px; padding:6px 16px; }
.apps b { color:var(--gold-hi); }
table { width:100%; border-collapse:separate; border-spacing:0; background:var(--glass); border:1px solid var(--line);
        border-radius:18px; overflow:hidden; }
th, td { padding:14px 16px; text-align:start; border-bottom:1px solid rgba(217,170,42,.14); }
th { background:rgba(217,170,42,.12); color:var(--gold-hi); }
th small { display:block; color:var(--muted); font-weight:400; }
tr:last-child td { border-bottom:0; }
td.c { text-align:center; } .yes { color:var(--gold-hi); font-weight:800; } .opt { color:var(--muted); }
.note { margin-top:16px; color:var(--muted); }
.shots { display:grid; gap:16px; grid-template-columns:repeat(auto-fill,minmax(320px,1fr)); }
figure { margin:0; background:var(--glass); border:1px solid var(--line); border-radius:16px; overflow:hidden; }
figure img { display:block; width:100%; height:auto; }
figcaption { padding:10px 14px; color:var(--muted); font-size:.95rem; }
.thumbs { display:grid; gap:12px; grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); }
.thumbs figcaption { padding:6px 10px; font-size:.85rem; }
.step { margin:18px 0 6px; }
details.manual { margin-top:22px; border:1px solid var(--line); border-radius:14px; padding:6px 16px 14px; background:rgba(30,28,22,.35); }
details.manual summary { cursor:pointer; color:var(--gold-hi); font-weight:700; padding:8px 0; } .step b { color:var(--gold-hi); }
.cmd { position:relative; direction:ltr; }
.cmd pre { margin:0; padding-right:84px; white-space:pre-wrap; word-break:break-all; }
.copy { position:absolute; top:50%; right:10px; transform:translateY(-50%); background:rgba(217,170,42,.16);
        border:1px solid rgba(217,170,42,.5); color:var(--ink); border-radius:8px; padding:4px 12px; cursor:pointer;
        font:inherit; font-size:.85rem; }
.copy:hover { background:rgba(217,170,42,.3); }
pre { direction:ltr; text-align:left; background:#000; border:1px solid var(--line); border-radius:12px; padding:16px;
      overflow-x:auto; color:var(--gold-hi); font-size:.92rem; }
ul.req { padding-inline-start:1.2em; color:var(--muted); }
footer { border-top:1px solid var(--line); padding:32px 0; color:var(--muted); font-size:.92rem; }
footer .wrap { display:flex; flex-wrap:wrap; gap:12px 28px; justify-content:space-between; }
@media (max-width:640px) { nav { display:none; } .hero .wrap { padding-top:min(18vh,140px); } }
"""


def e(s):
    return html.escape(s, quote=True)


def page(k):
    t = T[k]
    root = t["root"]
    a = root + "assets/"
    nav = "".join(f'<a href="{h}">{e(n)}</a>' for h, n in t["nav"])
    feats = "".join(f'<div class="card"><div class="icon">{i}</div><h3>{e(h)}</h3><p>{e(p)}</p></div>'
                    for i, h, p in t["features"])
    apps = "".join(f"<span><b>{e(n)}</b> · {e(d)}</span>" for n, d in t["apps"])
    extras = "".join(f"<span><b>{e(n)}</b> · {e(d)}</span>" for n, d in t["extras"])

    def cell(v):
        if v is True:
            return '<td class="c yes">✓</td>'
        return f'<td class="c opt">{e(v)}</td>'
    rows = "".join(f"<tr><td>{e(r)}</td>{cell(li)}{cell(s)}{cell(p)}</tr>" for r, li, s, p in t["rows"])
    shots = "".join(f'<figure><img loading="lazy" src="{a}shots/{f}" alt="{e(c)}"><figcaption>{e(c)}</figcaption></figure>'
                    for f, c in t["shots"])
    lays = "".join(f'<figure><img loading="lazy" src="{a}layouts/{i}.jpg" alt="{e(n)}"><figcaption>{e(n)}</figcaption></figure>'
                   for i, n in t["layouts"])
    walls = "".join(f'<figure><img loading="lazy" src="{a}wallpapers/{i}.jpg" alt="{e(n)}"><figcaption>{e(n)}</figcaption></figure>'
                    for i, n in t["walls"])
    req = "".join(f"<li>{e(r)}</li>" for r in t["req"])
    cp, done = COPY[k]
    def box(cmd):
        return (f'<div class="cmd"><pre>{e(cmd)}</pre><button type="button" class="copy" '
                f'data-done="{e(done)}">{e(cp)}</button></div>')
    parts = "+".join(f"{ISO_FILE}.part0{i}" for i in range(5))
    join = (f'<p class="step"><b>1.</b> {e(t["join_linux"])}</p>' + box(f"cat {ISO_FILE}.part* > {ISO_FILE}")
            + f'<p class="step"><b>2.</b> {e(t["join_check"])}</p>' + box(f"sha256sum -c {ISO_FILE}.sha256")
            + f'<p class="step">{e(t["join_win"])}</p>' + box(f"copy /b {parts} {ISO_FILE}"))
    steps = "".join(
        f'<p class="step"><b>{i}.</b> {e(st)}</p>'
        f'<div class="cmd"><pre>{e(c)}</pre><button type="button" class="copy" data-done="{e(done)}">{e(cp)}</button></div>'
        for i, (st, c) in enumerate(zip(STEPS[k], CMDS), 1))
    return f"""<!doctype html>
<html lang="{t['lang']}" dir="{t['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['desc'])}">
<meta property="og:title" content="{e(t['title'])}">
<meta property="og:description" content="{e(t['desc'])}">
<meta property="og:image" content="https://salehgnutux.github.io/GNUTUX-OS/assets/hero.jpg">
<link rel="icon" href="{a}favicon.png">
<link rel="alternate" hreflang="ar" href="https://salehgnutux.github.io/GNUTUX-OS/">
<link rel="alternate" hreflang="en" href="https://salehgnutux.github.io/GNUTUX-OS/en/">
<link rel="stylesheet" href="{a}site.css">
</head>
<body>
<header class="top"><div class="wrap">
  <a class="brand" href="{root or './'}"><img src="{a}logo.png" alt="">GNUTUX OS</a>
  <nav>{nav}</nav>
  <a class="lang" href="{t['other'][1]}">{e(t['other'][0])}</a>
</div></header>

<section class="hero"><div class="wrap">
  <span class="badge">{e(t['status'])}</span>
  <h1>{e(t['hero_title'])}</h1>
  <p>{e(t['hero_sub'])}</p>
  <a class="btn gold" href="#install">{e(t['cta_install'])}</a>
  <a class="btn glass" href="{REPO}">{e(t['cta_github'])}</a>
</div></section>

<section id="features"><div class="wrap">
  <h2>{e(t['features_title'])}</h2>
  <div class="grid">{feats}</div>
  <h2 style="margin-top:56px">{e(t['apps_title'])}</h2>
  <p class="sub">{e(t['apps_sub'])}</p>
  <div class="apps">{apps}</div>
  <p class="sub" style="margin-top:22px">{e(t['extras_title'])}</p>
  <div class="apps">{extras}</div>
</div></section>

<section id="editions"><div class="wrap">
  <h2>{e(t['editions_title'])}</h2>
  <table>
    <tr><th></th><th>{e(t['ed_lite'])}<small>{e(t['ed_lite_sub'])}</small></th>
        <th>{e(t['ed_std'])}<small>{e(t['ed_std_sub'])}</small></th>
        <th>{e(t['ed_pro'])}<small>{e(t['ed_pro_sub'])}</small></th></tr>
    {rows}
  </table>
  <p class="note">{e(t['nvidia_note'])}</p>
</div></section>

<section id="look"><div class="wrap">
  <h2>{e(t['look_title'])}</h2>
  <p class="sub">{e(t['look_sub'])}</p>
  <div class="shots">{shots}</div>
  <h2 style="margin-top:56px">{e(t['layouts_title'])}</h2>
  <div class="shots">{lays}</div>
  <h2 style="margin-top:56px">{e(t['walls_title'])}</h2>
  <div class="thumbs">{walls}</div>
</div></section>

<section id="install"><div class="wrap">
  <h2>{e(t['install_title'])}</h2>
  <p class="sub">{e(t['install_status'])}</p>
  <a class="btn gold" href="{ISO_LITE}">{e(t['iso_lite'].format(size=LITE_GB[k]))}</a>
  <a class="btn glass" href="{ISO_LITE_GH}">{e(t['iso_lite_gh'])}</a>
  <br>
  <a class="btn gold" href="{ISO_STD}">{e(t['iso_std'])}</a>
  <a class="btn glass" href="{ISO_STD_GH}">{e(t['iso_gh'])}</a>
  <br>
  <a class="btn gold" href="{ISO_PRO}">{e(t['iso_pro'])}</a>
  <a class="btn glass" href="{ISO_PRO_GH}">{e(t['iso_pro_gh'])}</a>
  <p class="note">{e(t['pro_note'])}</p>
  <p class="note">{e(t['dl_note'])} · <a href="{SF_FILES}">{e(t['sf_files'])}</a></p>
  <details class="manual"><summary>{e(t['other_ways'])}</summary>
  <h3 style="margin-top:18px">{e(t['one_title'])}</h3>
  <p class="step">{e(t['one_linux'])}</p>
  <p class="step"><b>{e(t['ed_lite'])}</b></p>
  {box("curl -fsSL https://salehgnutux.github.io/GNUTUX-OS/get-iso.sh | sh -s lite")}
  <p class="step"><b>{e(t['ed_std'])}</b></p>
  {box("curl -fsSL https://salehgnutux.github.io/GNUTUX-OS/get-iso.sh | sh")}
  <p class="step"><b>{e(t['ed_pro'])}</b></p>
  {box("curl -fsSL https://salehgnutux.github.io/GNUTUX-OS/get-iso.sh | sh -s pro")}
  <p class="step">{e(t['one_win'])}</p>
  <p class="step"><b>{e(t['ed_lite'])}</b></p>
  {box("& ([scriptblock]::Create((irm https://salehgnutux.github.io/GNUTUX-OS/get-iso.ps1))) lite")}
  <p class="step"><b>{e(t['ed_std'])}</b></p>
  {box("irm https://salehgnutux.github.io/GNUTUX-OS/get-iso.ps1 | iex")}
  <p class="step"><b>{e(t['ed_pro'])}</b></p>
  {box("& ([scriptblock]::Create((irm https://salehgnutux.github.io/GNUTUX-OS/get-iso.ps1))) pro")}
  <details class="manual"><summary>{e(t['manual'])}</summary>
  <p class="note">{e(t['iso_note'])}</p>
  {join}
  </details>
  </details>
  <p class="note">{e(t['usb_note'])}</p>
  <h3 style="margin-top:36px">{e(t['rebase_title'])}</h3>
  <p class="note">{e(t['rebase_note'])}</p>
  {steps}
  <h3>{e(t['req_title'])}</h3>
  <ul class="req">{req}</ul>
</div></section>

<footer><div class="wrap">
  <span>{e(t['footer_credit'])}</span>
  <span>{e(t['footer_license'])} · <a href="{REPO}">GitHub</a> · <a href="{GNUTUX}">{e(t['gnutux_projects'])}</a></span>
</div></footer>
<script>
document.querySelectorAll(".cmd .copy").forEach(function (b) {{
  var label = b.textContent;
  b.addEventListener("click", function () {{
    var text = b.parentElement.querySelector("pre").textContent;
    navigator.clipboard.writeText(text).then(function () {{
      b.textContent = b.dataset.done;
      setTimeout(function () {{ b.textContent = label; }}, 1600);
    }});
  }});
}});
</script>
</body>
</html>
"""


def main():
    (DOCS / "assets").mkdir(parents=True, exist_ok=True)
    (DOCS / "en").mkdir(parents=True, exist_ok=True)
    # one stylesheet for both pages; the hero image path is relative to the stylesheet
    (DOCS / "assets" / "site.css").write_text(CSS.replace("%ROOT%assets/", ""), encoding="utf-8")
    (DOCS / "index.html").write_text(page("ar"), encoding="utf-8")
    (DOCS / "en" / "index.html").write_text(page("en"), encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    print("site written to docs/")


if __name__ == "__main__":
    main()
