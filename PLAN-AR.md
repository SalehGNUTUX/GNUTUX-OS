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

**حذفنا من قائمة سديم:** Extension Manager وRefine (خاصّان بجنوم)، وFlatseal (إعدادات KDE فيها صفحة لأذونات Flatpak)، وGNOME Text Editor (نعتمد KWrite)، وProtonUp-Qt (يصبح اختيارياً).

### ج) برامج غنوتوكس المدمجة افتراضياً
- **GT-STACER** (الحجم 2MB، مكتوب بـ Qt فيناسب KDE): قسم النظام
- **GT-SALAT** (116MB): البرنامج الإسلامي الوحيد في الصورة
- **GT-MISHKATKIDS / مشكاة** (300MB): قسم التعليم
- **ArtCraft Launcher** (17MB، مكتوب بـ Rust وليس Electron): يثبّت برامج Craft ويحدّثها، ويختار صيغة Flatpak تلقائياً على الأنظمة الذرية
- **XDM** (71MB): مدير التنزيل، ويحل محل Mister Download Manager الذي اعتمده سديم

### د) «ركن غنوتوكس» الاختياري (تثبيت بنقرة من الترحيب)
- **الوسائط:** GMD، GT-SQRM، GT-SIRM، GT-MMC
- **المكتب:** GT-MARKDAWIN، matjari، GT-DAYN
- **الإسلاميات:** GT-QURANREADER (اختياري)
- **النظام والشبكة:** GT-SHI، gt-usdr، gt-imt، GT-IpNet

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

## 4. خطة التنفيذ
- **المرحلة 0:** نفحص محتوى `kinoite:45` باستخدام `rpm -qa` لتجنب أي تكرار.
- **المرحلة 1:** نبني صورة دنيا (مستودع + recipe.yml + build.yml + توقيع)، ونختبرها بالتحويل المباشر (rebase) في آلة افتراضية.
- **المرحلة 2:** الهوية البصرية: os-release وPlymouth وشاشة الدخول (SDDM أو مدير دخول بلازما حسب ما في F45) وحزمة مظهر بلازما و`/etc/xdg/kdeglobals` وقائمة «GNUTUX» في Kickoff.
- **المرحلة 3:** نقل أدوات التثبيت والإزالة، وقوائم الخدمات في Dolphin، وتصدير الاختصارات.
- **المرحلة 4:** دمج برامج غنوتوكس وسير عمل المزامنة.
- **المرحلة 5:** توليد ISO والاختبار المحلي، ثم النشر.
