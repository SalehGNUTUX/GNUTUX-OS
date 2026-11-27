# GNUTUX OS — التقرير الأولي (2026-11-27)

## 1. ملخص مشروع سديم (المرجع)
- **الأساس:** `quay.io/fedora-ostree-desktops/silverblue:45`، والبناء بإطار **BlueBuild** عبر وصفة واحدة `recipes/recipe.yml`.
- **البناء الآلي:** GitHub Actions تبني صورة OCI موقّعة (cosign) على ghcr.io مرتين في الأسبوع، وسير عمل آخر يولّد ملف ISO (`bluebuild generate-iso`) ويضع عليه هوية سديم.
- **المزامنة:** سير عمل يومي يجلب آخر إصدارات البرامج الخارجية من GitHub ويطلق بناءً جديداً.
- **الترخيص:** GPL-3.0، أي يحق لنا الأخذ منه والتعديل بشرط ذكر المصدر والإبقاء على الرخصة.

## 2. أدوات سديم وقابلية نقلها إلى KDE
| الأداة | وظيفتها | على KDE |
|---|---|---|
| sadeem-pkg-installer | تثبيت ‎.rpm و‎.deb بالنقر المزدوج داخل حاوية Distrobox | تُنقل كما هي (منطق مستقل عن سطح المكتب) |
| sadeem-windows-exe-handler | تشغيل ‎.exe و‎.msi عبر Bottles ومزامنة الاختصارات | تُنقل، مع تعديل تصدير الاختصارات لقائمة بلازما |
| sadeem-uninstaller | إزالة موحّدة لتطبيقات Flatpak وDistrobox وAppImage وrpm-ostree | تُنقل، ونضيفها لقائمة الزر الأيمن في Kickoff وDolphin |
| sadeem-init-sandbox | تهيئة الحاوية في الخلفية | تُنقل كما هي |
| sadeem-flatpak-setup | ضبط Flathub وتثبيت التطبيقات الافتراضية | تُنقل مع تغيير القائمة |
| sadeem-housekeeping والمؤقّت | تنظيف runtimes غير المستخدمة | تُنقل كما هي |
| sadeem-updater | تحديث النظام والتطبيقات | **قد لا نحتاجه**، فبرنامج Discover في KDE يدعم rpm-ostree وFlatpak أصلاً |
| sadeem-system (9187 سطراً) | مركز تحكم من 5 صفحات | نأخذ منه صفحات التعريفات والحاويات فقط. صفحات الألوان والقائمة خاصة بجنوم، وإعدادات KDE تغني عنها |
| sadeem-welcome | ترحيب بعشر لغات | نعيد كتابة المحتوى ونضيف «ركن غنوتوكس» لتثبيت البرامج الاختيارية |
| إضافات gnome-shell السبع وsadeem-accent-watcher وsadeem-colors وsadeem-capture | — | **لا تعمل على KDE.** بدائلها مدمجة في بلازما: Kickoff (القائمة)، Klipper عبر Meta+V (الحافظة)، منتقي الرموز عبر Meta+. ، لوحة بلازما (Dash to Panel)، Spectacle للقطات الشاشة وتسجيل الفيديو، والتقويم الهجري في ساعة بلازما |

**ملاحظة عن الواجهة:** أدوات سديم مكتوبة بـ GTK4/Libadwaita. تعمل على KDE لكن مظهرها يبقى مظهر جنوم ولا تأخذ ثيم Breeze. في المرحلة الأولى نستعملها كما هي، ونقرر لاحقاً هل ننقلها إلى Qt/Kirigami.

## 3. قائمة البرامج المقترحة

### أ) طبقة النظام (rpm-ostree، داخل الصورة)
- **RPM Fusion** (الحرة وغير الحرة)
- **الترميزات:** libavcodec-freeworld، gstreamer1-plugins-bad-freeworld، gstreamer1-plugins-ugly، gstreamer1-plugin-libav، intel-media-driver، mesa-va-drivers-freeworld (بشكل لا يوقف البناء إن فشل)
- **المصغّرات (بدائل KDE):** ffmpegthumbs، kdegraphics-thumbnailers، libheif-freeworld
- **الأرشيفات:** unrar، p7zip-plugins (يستعملها Ark)
- **الخطوط:** google-noto-sans-arabic، vazirmatn، amiri، carlito، caladea، liberation. حذفنا خطوط CJK والأردية والديفاناغارية لأن حجمها كبير
- **حزم اللغات:** ar وen وfr فقط، بدل 12 لغة في سديم
- **أدوات:** distrobox، fuse-libs (لازمة لتشغيل AppImage)، fastfetch، mokutil، pciutils، usbutils، wl-clipboard
- **حذف من Kinoite:** plasma-welcome (يحل محله ترحيبنا)، وtoolbox (نعتمد distrobox بدلاً منه)

### ب) Flatpak الافتراضية (من Flathub)
- LibreOffice
- VLC (أو Haruna، وهو مشغّل KDE الأصلي)
- Bottles (يحتاجه مشغّل ‎.exe)
- Gear Lever (لإدارة AppImage، وكثير من برامج غنوتوكس بهذه الصيغة)
- BoxBuddy

- **الوسائط والرسوميات (أُضيفت في 2026-11-27):** Kdenlive، OBS Studio، EasyEffects، Audacity، GIMP، Inkscape، Okular، Gwenview، KCalc
- **الألعاب (أُضيفت في 2026-11-27):** Steam، Lutris، Heroic، ProtonUp-Qt

**حذفنا من قائمة سديم:** Extension Manager وRefine (خاصّان بجنوم)، وFlatseal (إعدادات KDE فيها صفحة لأذونات Flatpak)، وGNOME Text Editor (نعتمد KWrite).

### ب-2) الألعاب وتطبيقات أندرويد (أُضيفت في 2026-11-27)
- **حزم الألعاب في الصورة:** gamemode (موجود في Kinoite)، mangohud، gamescope، steam-devices (قواعد udev لأذرع التحكم). تعريفات Vulkan وMesa موجودة في Kinoite.
- **Steam بصيغة Flatpak** لأنه يحمل مكتبات 32-bit معه، فلا نضيف حزم i686 إلى الصورة الذرية.
- **Waydroid لتطبيقات أندرويد:** حزمة `waydroid` من Fedora 45، وخدمة `waydroid-container` مفعّلة. وخدمة `gnutux-waydroid-init` تعمل مرة واحدة عند أول إقلاع، فتنزّل نظام أندرويد (قرابة 1GB) وتهيّئه في الخلفية، وتعيد المحاولة إن لم يتوفر الاتصال. وواجهة `waydroid0` مضافة إلى منطقة trusted في الجدار الناري ليصل أندرويد إلى الشبكة.
- **نوع النظام (قرار 2026-11-27):** VANILLA بلا خدمات Google، ويُضبط في `/etc/gnutux/waydroid.conf`.
- **F-Droid:** ملف APK مثبّت الإصدار (2.0.3) ومفحوص البصمة، يوضع في `/usr/share/gnutux/android/`. عند أول دخول لكل مستخدم يشغّل `gnutux-waydroid-apps` (من autostart) جلسة Waydroid، ويثبّت كل ملفات APK في ذلك المجلد، ثم يوقف الجلسة ويعرض إشعاراً. إذا لم يكن أندرويد جاهزاً بعد، ينتظر حتى 3 ساعات، وإلا يعيد المحاولة في الدخول التالي.
- **حدود Waydroid:** يحتاج جلسة Wayland، ويعمل جيداً على Intel وAMD، وغالباً لا يعمل بالتسريع على NVIDIA.

### ج) برامج غنوتوكس المدمجة افتراضياً
- **GT-STACER** (الحجم 2MB، مكتوب بـ Qt فيناسب KDE): قسم النظام
- **GT-SALAT** (116MB): البرنامج الإسلامي الوحيد في الصورة
- **GT-MISHKATKIDS / مشكاة** (300MB): قسم التعليم
- **ArtCraft Launcher** (17MB، مكتوب بـ Rust وليس Electron): يثبّت برامج Craft ويحدّثها، ويختار صيغة Flatpak تلقائياً على الأنظمة الذرية
- **XDM** (71MB): مدير التنزيل، ويحل محل Mister Download Manager الذي اعتمده سديم
- **GT-IpNet** 2.0.0 (108MB): التحكم في الشبكة (أُضيف في 2026-11-27)
- **GT-MARKDAWIN** 3.2.0 (142MB): محرر Markdown (أُضيف في 2026-11-27)

### د) «ركن غنوتوكس» الاختياري (تثبيت بنقرة من الترحيب)
- **الوسائط:** GMD، GT-SQRM، GT-SIRM، GT-MMC
- **المكتب:** matjari، GT-DAYN
- **الإسلاميات:** GT-QURANREADER (اختياري)
- **النظام والشبكة:** GT-SHI، gt-usdr، gt-imt

### هـ) برامج مستبعدة
- **GT-GMT:** الإقلاع في الأنظمة الذرية يُدار عبر ostree وbootupd، وتعديل GRUB يدوياً فيها خطير.
- **GT-CLPM:** يتعارض مع rpm-ostree، إلا إذا كيّفناه.
- **GT-salat-dikr وGT-MuslimApp:** حلّ محلهما GT-SALAT.

### و) متجر غنوتوكس (أداة جديدة)
تطبيق GTK4 يجلب قائمة المشاريع من GitHub (المصدر نفسه الذي يستعمله الموقع) ويعرضها مصنّفة. يتيح لكل مشروع:
- التنزيل بصيغة AppImage مع التحقق من بصمة SHA-256
- الدمج في قائمة بلازما
- التحديث والإزالة

مكان التخزين: `~/Applications`، أي المجلد نفسه الذي يستعمله Gear Lever.

### ز) الهوية البصرية (بدأت في 2026-11-27)
- **الألوان:** الذهبي والأسود كما في الشعار. الذهبي الأساسي `#D9AA2A`، والفاتح `#EED229`، والخلفيات سوداء دافئة (`#161513` و`#0E0E0C`).
- **الشعار:** المصدر `branding/gnutux-os.jpeg` (1024×1024). الأداة `tools/make-branding.py` تولّد منه: أيقونة دائرية `gnutux-os` بكل المقاسات، وشعار «حول النظام»، وعلامة شاشة الإقلاع، وخلفية سطح المكتب `GNUTUX` بأربعة مقاسات.
- **بلازما:** مخطط ألوان `GNUTUXGold`، وثيم عام `org.gnutux.desktop` يُشتق أثناء البناء من ثيم Fedora الداكن (يحتفظ بترتيب لوحة Fedora)، مع أيقونات Breeze الداكنة، وأيقونة قائمة التطبيقات بشعار GNUTUX.
- **شاشة الدخول وقفل الشاشة:** خلفية GNUTUX (مدير الدخول في F45 هو plasma-login-manager وليس SDDM).
- **شاشة الإقلاع (Plymouth):** ثيم `gnutux` بخلفية سوداء والشعار، ويُعاد بناء initramfs أثناء بناء الصورة.
- **os-release:** `LOGO=gnutux-os`.
- **معلّق:** نسخة أعلى دقة من الشعار (SVG أو PNG بدقة 2048 أو أكثر) لخلفيات أوضح، وتصميم قائمة الإقلاع GRUB.
- **برامج Flatpak:** Gear Lever مدمج لإدارة ملفات AppImage.

## 4. خطة التنفيذ
- **المرحلة 0:** نفحص محتوى `kinoite:45` باستخدام `rpm -qa` لتجنب أي تكرار.
- **المرحلة 1:** نبني صورة دنيا (مستودع + recipe.yml + build.yml + توقيع)، ونختبرها بالتحويل المباشر (rebase) في آلة افتراضية.
- **المرحلة 2:** الهوية البصرية: os-release وPlymouth وشاشة الدخول (SDDM أو مدير دخول بلازما حسب ما في F45) وحزمة مظهر بلازما و`/etc/xdg/kdeglobals` وقائمة «GNUTUX» في Kickoff.
- **المرحلة 3:** نقل أدوات التثبيت والإزالة، وقوائم الخدمات في Dolphin، وتصدير الاختصارات.
- **المرحلة 4:** دمج برامج غنوتوكس وسير عمل المزامنة.
- **المرحلة 5:** توليد ISO والاختبار المحلي، ثم النشر.


## 5. سجل الحالة
آخر تحديث: 2026-11-27

- **المستودع:** https://github.com/SalehGNUTUX/GNUTUX-OS. كل الـ commits باسم SalehGNUTUX وحده.
- **البناء:** متوقف بطلب صاحب المشروع حتى تكتمل كل التفاصيل. المشغّلات التلقائية (push وpull_request وschedule) معطّلة في `build.yml`، ولا يعمل البناء إلا يدوياً.
- **قبل أول بناء، يلزم:**
  1. حفظ سرّ `SIGNING_SECRET` في المستودع (محتوى `cosign.key`). المفتاح الخاص محفوظ محلياً فقط، وهو مستثنى من git.
  2. إعادة تفعيل المشغّلات التلقائية في `build.yml`.
- **أُنجز:** الألوان الذهبية والسوداء والشعار (انظر القسم ز).
- **قرارات معلّقة (سيوافينا بها صاحب المشروع):** تصميم قائمة الإقلاع GRUB، ونسخة عالية الدقة من الشعار، وأي تفاصيل أخرى.
- **ملاحظة عن GRUB:** في Fedora الذرية يدير bootupd ملف GRUB، وقسم `/boot` ليس جزءاً من الصورة. لذلك يحتاج ثيم GRUB خدمة تنسخه إلى `/boot/grub2/themes` وتضبطه بعد التثبيت والتحديث، ويجب اختباره في آلة افتراضية قبل النشر.
