# GNUTUX OS 26.12

<div dir="rtl">

توزيعة غنو/لينكس **ذرية (Atomic)** مبنية على **Fedora Kinoite 45** (KDE Plasma) بإطار [BlueBuild](https://blue-build.org/)، من [مشاريع غنوتوكس](https://salehgnutux.github.io/gnutux/).

<p align="center"><img src="branding/gnutux-os.jpeg" width="240" alt="GNUTUX OS"></p>

## الإصداران
- **GNUTUX OS القياسي:** للعمل والدراسة والاستعمال اليومي، مع أندرويد وبرامج ويندوز عبر Bottles.
- **GNUTUX OS الشامل** (Pro): القياسي مع Wine 11 أصلي وProton وSteam وLutris وHeroic، وبرامج الإنتاج Kdenlive وOBS وAudacity وGIMP وInkscape.
- **لبطاقات NVIDIA:** لكل إصدار صورة بتعريف NVIDIA المغلق: `gnutux-os-nvidia` و`gnutux-os-pro-nvidia` (RTX 20 وGTX 16 وأحدث)، و`-nvidia-580` لبطاقات GTX 900 وGTX 10. وأداة «العتاد والتعريفات» تكتشف بطاقتك وتثبّت التعريف المناسب بنقرة.

## ما الذي تضيفه على Kinoite
- **الهوية:** ثيم ذهبي وأسود لبلازما، وخلفية وشاشة إقلاع وأيقونات بشعار GNUTUX OS.
- **ترحيب GNUTUX:** شاشة ترحيب عند أول دخول، تعرض «ما الجديد» بعد كل تحديث للنظام.
- **الترميزات:** ترميزات كاملة من RPM Fusion مع تسريع الفيديو بالعتاد.
- **الخطوط واللغات:** خطوط عربية ومكتبية، ولغتان هما العربية والفرنسية.
- **التطبيقات الخارجية:** دعم AppImage، وحاويات Distrobox، وFlathub كاملاً.
- **برامج غنوتوكس:** GT-STACER، وGT-SALAT، ومِشكاة، وGT-IpNet، وGT-MARKDAWIN.
- **برامج أخرى:** مُطلق ArtCraft (يثبّت برامج Craft ويحدّثها)، ومدير التنزيل XDM.
- **الألعاب وبرامج ويندوز:** Wine 11 أصلي مع winetricks وDXVK (ملفات ‎.exe تفتح بنقرة)، وBottles، وProton عبر Steam وLutris وHeroic وProtonUp-Qt وprotontricks، مع ntsync وGameMode وMangoHud وGamescope وقواعد أذرع التحكم.
- **تطبيقات أندرويد:** Waydroid (نسخة بلا خدمات Google)، يُهيَّأ تلقائياً في الخلفية عند أول إقلاع، ويُثبَّت فيه متجر F-Droid عند أول دخول.
- **تطبيقات Flatpak:** LibreOffice، وVLC، وOkular، وGwenview، وKCalc، وKdenlive، وOBS Studio، وEasyEffects، وAudacity، وGIMP، وInkscape، وBottles، وGear Lever، وBoxBuddy.

> **حالة المشروع:** بُنيت الصور الست بنجاح (2026-11-28): القياسي والشامل، ونسخ NVIDIA لكل منهما. وهي قيد الاختبار؛ لا تُستعمل على جهاز أساسي قبل انتهاء الاختبار. الموقع: https://salehgnutux.github.io/GNUTUX-OS/ — والتفاصيل في [PLAN-AR.md](PLAN-AR.md).

## التحويل من أي نسخة Fedora Atomic

</div>

```bash
# GNUTUX OS القياسي (أو gnutux-os-pro للإصدار الشامل)
rpm-ostree rebase ostree-unverified-registry:ghcr.io/salehgnutux/gnutux-os:latest
systemctl reboot
# بعد أول إقلاع، للانتقال إلى الصورة الموقّعة:
rpm-ostree rebase ostree-image-signed:docker://ghcr.io/salehgnutux/gnutux-os:latest
systemctl reboot
```

<div dir="rtl">

## شكر
خطة المشروع وأدوات التثبيت مستوحاة من [سديم](https://github.com/saifdiv432/sadeem) (GPL-3.0).

الرخصة: GPL-3.0.

</div>
