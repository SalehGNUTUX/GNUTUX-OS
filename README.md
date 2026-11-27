# GNUTUX OS 26.12

<div dir="rtl">

توزيعة غنو/لينكس **ذرية (Atomic)** مبنية على **Fedora Kinoite 45** (KDE Plasma) بإطار [BlueBuild](https://blue-build.org/)، من [مشاريع غنوتوكس](https://salehgnutux.github.io/gnutux/).

## ما الذي تضيفه على Kinoite
- **الترميزات:** ترميزات كاملة من RPM Fusion مع تسريع الفيديو بالعتاد.
- **الخطوط واللغات:** خطوط عربية ومكتبية، ولغتان هما العربية والفرنسية.
- **التطبيقات الخارجية:** دعم AppImage، وحاويات Distrobox، وFlathub كاملاً.
- **برامج غنوتوكس:** GT-STACER، وGT-SALAT، ومِشكاة.
- **برامج أخرى:** مُطلق ArtCraft (يثبّت برامج Craft ويحدّثها)، ومدير التنزيل XDM.
- **تطبيقات Flatpak:** LibreOffice، وVLC، وOkular، وGwenview، وKCalc، وBottles، وGear Lever، وBoxBuddy.

## التحويل من أي نسخة Fedora Atomic

</div>

```bash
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
