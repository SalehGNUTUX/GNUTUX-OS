"""GNUTUX OS: self-advancing slide shows for the website and the wiki.

Used by make-site.py (the install section) and make-wiki.py (a line
"<!-- slides: install -->" or "<!-- slides: tour -->" in a wiki page; GitHub
hides the comment). The pictures are docs/assets/wiki/*.jpg, taken from the
install tests; docs/assets/slides.css and slides.js do the rest. Without
JavaScript the slides are still a row you can scroll or swipe.
"""
import html

INSTALL = [
    ("live-desktop", "الجلسة الحية: أيقونة «Install GNUTUX OS» في الزاوية", "The live session: the \"Install GNUTUX OS\" icon in the corner"),
    ("install-1-welcome", "يبدأ المثبّت بالإنجليزية: اختر لغتك", "The installer starts in English: choose your language"),
    ("install-2-language", "بعد اختيار العربية تتحول الواجهة إلى اليمين", "With Arabic chosen, the installer switches to right to left"),
    ("install-3-date-time", "التاريخ والوقت والمنطقة الزمنية", "Date, time and time zone"),
    ("install-4-method", "اختر القرص وطريقة التثبيت", "Choose the disk and the installation method"),
    ("install-5-storage", "تعمية القرص اختيارية", "Disk encryption is optional"),
    ("install-6-account", "أنشئ حسابك", "Create your account"),
    ("install-7-review", "راجع اختياراتك وثبّت", "Review your choices and install"),
    ("install-8-done", "نجح التثبيت: أعد التشغيل", "Installed: restart"),
    ("first-setup", "الإقلاع الأول: اضغط «بداية الإعداد»", "First boot: press \"Start setup\""),
    ("welcome", "شاشة الترحيب بعد الدخول", "The welcome screen after logging in"),
]

TOUR = INSTALL + [
    ("layout-modern", "سطح المكتب: النمط العصري (الافتراضي)", "The desktop: Modern layout (default)"),
    ("layout-modern-menu", "قائمة GNUTUX", "The GNUTUX menu"),
    ("layout-classic", "النمط الكلاسيكي", "Classic layout"),
    ("layout-twin", "نمط الشريطين", "Twin bars layout"),
    ("layout-dock", "نمط الرصيف", "Dock layout"),
    ("layout-dock-dashboard", "لوحة البرامج بملء الشاشة", "The full-screen app dashboard"),
    ("layout-centered", "النمط الوسطي", "Centered layout"),
    ("layout-unity", "نمط يونيتي", "Unity layout"),
    ("layout-topbar", "النمط العلوي البسيط", "Top minimal layout"),
    ("updater", "محدّث GNUTUX: كل جديد دون إعادة تثبيت", "GNUTUX Updater: everything new, without reinstalling"),
    ("store", "متجر GNUTUX", "GNUTUX Store"),
]

SETS = {"install": INSTALL, "tour": TOUR}

UI = {
    "ar": {"label": "صور من تثبيت GNUTUX OS", "prev": "السابقة", "next": "التالية", "pause": "إيقاف التمرير",
           "play": "تشغيل التمرير", "go": "الصورة {n}"},
    "en": {"label": "Pictures from installing GNUTUX OS", "prev": "Previous", "next": "Next", "pause": "Pause",
           "play": "Play", "go": "Picture {n}"},
}


def render(name, lang, assets):
    """HTML of one slide show; assets is the relative path to docs/assets/."""
    e = html.escape
    u = UI[lang]
    items = SETS[name]
    slides, dots = [], []
    for i, (img, ar, en) in enumerate(items, 1):
        cap = ar if lang == "ar" else en
        src = f"{assets}wiki/{img}.jpg"
        load = "eager" if i == 1 else "lazy"
        slides.append(
            f'<figure class="slide" role="group" aria-roledescription="slide" aria-label="{i} / {len(items)}">'
            f'<a href="{src}"><img src="{src}" alt="{e(cap)}" width="1280" height="800" loading="{load}"></a>'
            f'<figcaption><span class="n">{i}</span>{e(cap)}</figcaption></figure>')
        dots.append(f'<button type="button" aria-label="{e(u["go"].format(n=i))}"></button>')
    return (
        f'<div class="slides" aria-roledescription="carousel" aria-label="{e(u["label"])}" tabindex="0" '
        f'data-pause="{e(u["pause"])}" data-play="{e(u["play"])}">'
        f'<div class="track">{"".join(slides)}</div>'
        f'<button type="button" class="arrow prev" aria-label="{e(u["prev"])}"></button>'
        f'<button type="button" class="arrow next" aria-label="{e(u["next"])}"></button>'
        f'<div class="bar"><button type="button" class="toggle" aria-label="{e(u["pause"])}"></button>'
        f'<div class="dots">{"".join(dots)}</div></div></div>')


HEAD = '<link rel="stylesheet" href="{a}slides.css">'
SCRIPT = '<script src="{a}slides.js" defer></script>'
