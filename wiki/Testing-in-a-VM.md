<div dir="rtl">

# اختبار GNUTUX OS في جهاز افتراضي

## أي برنامج؟

ننصح بـ **GNOME Boxes** أو **virt-manager**، وكلاهما يعمل فوق KVM المدمج في نواة Linux. الأداء قريب من الحاسوب الحقيقي، ولا يحتاج وحدات نواة خارجية.

لا ننصح بـ VirtualBox على Linux. فهو غير موجود في مستودعات Debian الرسمية، ووحداته تُبنى عبر DKMS، فتتعطل غالباً مع تحديثات النواة أو مع الإقلاع الآمن.

## قبل البدء: هل يدعم المعالج المحاكاة؟

```
grep -Ec '(vmx|svm)' /proc/cpuinfo
```

يجب أن يطبع رقماً أكبر من صفر. إن طبع صفراً ففعّل خيار VT-x (Intel) أو AMD-V/SVM (AMD) من إعدادات BIOS.

## التثبيت

### الطريقة الأسهل: Boxes من Flatpak (كل التوزيعات)

نسخة Flatpak تحمل QEMU كاملاً بداخلها، فلا تحتاج أي حزمة إضافية:

```
flatpak install flathub org.gnome.Boxes
```

### Debian 13 وUbuntu: Boxes من المستودع

يقسّم Debian برنامج QEMU إلى حزم كثيرة، وحزمة `gnome-boxes` **لا تسحب** كل ما تحتاجه. ثبّت الحزم الناقصة معها:

```
sudo apt install gnome-boxes qemu-utils qemu-system-modules-spice qemu-system-modules-opengl qemu-system-gui ovmf
```

ثم أعد تشغيل خدمة libvirt:

```
sudo systemctl restart libvirtd
```

| الحزمة | ما توفره | الخطأ الذي يظهر بدونها |
|---|---|---|
| `qemu-utils` | أداة `qemu-img` لإنشاء القرص الافتراضي | `creation of non-raw file images is not supported without qemu-img` |
| `qemu-system-modules-spice` | شاشة SPICE | `spice graphics are not supported with this QEMU` |
| `qemu-system-modules-opengl` | تسريع الرسوميات (واجهة KDE أسلس) | بطء الواجهة، ولا يعمل خيار التسريع ثلاثي الأبعاد |
| `qemu-system-gui` | واجهات العرض في QEMU | تعذّر فتح نافذة الجهاز في بعض الحالات |
| `ovmf` | إقلاع UEFI | لا يظهر خيار UEFI، ويُقلع الجهاز بنظام BIOS القديم |

### virt-manager (تحكم كامل)

```
sudo apt install virt-manager ovmf qemu-utils qemu-system-modules-spice qemu-system-modules-opengl
```

على Fedora:

```
sudo dnf install virt-manager
```

لإضافة مستخدمك إلى مجموعة libvirt حتى لا تُطلب كلمة المرور في كل مرة:

```
sudo usermod -aG libvirt "$USER"
```

ثم سجّل الخروج وادخل من جديد.

## إعدادات الجهاز الافتراضي

| الإعداد | الخفيف | القياسي والشامل |
|---|---|---|
| الذاكرة | 4 GB (6 GB أفضل) | 6 GB (8 GB أفضل) |
| القرص | 40 GB | 64 GB |
| المعالجات | 2 أو أكثر | 4 أو أكثر |
| نوع الإقلاع | UEFI (مستحسن) | UEFI (مستحسن) |

**UEFI أم BIOS؟** ملفات ISO الأولى (26.11.28 و26.11.29) تُقلع بنظام UEFI فقط؛ وإن اخترت BIOS ظهرت الرسالة `Boot failed: Could not read from CDROM (code 0009)`. الملفات التالية تُقلع بالنظامين، ويبقى UEFI هو الأفضل لأنه يدعم الإقلاع الآمن.
- **Boxes:** افتح خصائص الجهاز بعد إنشائه، وتأكد أن نوع الإقلاع UEFI إن ظهر الخيار.
- **virt-manager:** فعّل «Customize configuration before install» في الخطوة الأخيرة. ثم اختر في «Overview» ‏Firmware: ‏UEFI (على Debian: ‏`/usr/share/OVMF/OVMF_CODE_4M.fd`). لتجربة الإقلاع الآمن اختر الملف الذي ينتهي بـ `.secboot.fd`.

**الرسوميات:** فعّل «3D acceleration» في Boxes، أو «Virtio» مع OpenGL في virt-manager، لتكون واجهة KDE سلسة.

## تحقق من الملف قبل الإقلاع

```
sha256sum gnutux-os-lite-26.11.29.iso
```

قارن الناتج بملف `.sha256` المنشور مع الإصدار. سكربت التنزيل `get-iso.sh` يجري هذا التحقق تلقائياً.

## قائمة الفحص

1. **الإقلاع:** تظهر قائمة GRUB بهوية GNUTUX، ثم شاشة Plymouth، ثم سطح المكتب في الجلسة الحية.
2. **الجلسة الحية:** تفتح شاشة الترحيب، ويظهر الشعار والخلفية، ويظهر النص العربي في الاتجاه الصحيح.
3. **التثبيت:** يكتمل مثبّت Anaconda، ثم تعيد التشغيل وتسجّل الدخول.
4. **بعد التثبيت:**
   - تعرض صفحة «الإصدارات» في شاشة الترحيب الإصدار الحالي بشكل صحيح.
   - يعمل الانتقال إلى إصدار آخر: يُطلب منك كلمة المرور، ثم تنتهي العملية، ثم تعيد التشغيل.
5. **التحقق من الإصدار بعد الانتقال:**

   ```
   cat /usr/share/gnutux/edition
   ```

   ```
   rpm-ostree status
   ```

   يجب أن يظهر الإصدار الجديد، وأن تبدأ الصورة بـ `ostree-image-signed`.
6. **التراجع إن لزم:**

   ```
   rpm-ostree rollback
   ```

   ثم أعد التشغيل، فتعود إلى الإصدار السابق.

أرسل أي خطأ مع لقطة شاشة إلى صفحة المشكلات: https://github.com/SalehGNUTUX/GNUTUX-OS/issues

</div>

---

# Testing GNUTUX OS in a virtual machine

## Which program?

Use **GNOME Boxes** or **virt-manager**. Both run on KVM, which is built into the Linux kernel. They run close to native speed and need no external kernel modules.

VirtualBox is not recommended on Linux. It is not in Debian's official repositories, and its kernel modules are built with DKMS, so they often break after kernel updates or under Secure Boot.

## First: does the CPU support virtualization?

```
grep -Ec '(vmx|svm)' /proc/cpuinfo
```

It must print a number above zero. If it prints zero, enable VT-x (Intel) or AMD-V/SVM (AMD) in the firmware settings.

## Installing

### Easiest: Boxes from Flatpak (any distribution)

The Flatpak bundles a complete QEMU, so you need no other package:

```
flatpak install flathub org.gnome.Boxes
```

### Debian 13 and Ubuntu: Boxes from the repository

Debian splits QEMU into many packages, and `gnome-boxes` does **not** pull in everything it needs. Install the missing pieces with it:

```
sudo apt install gnome-boxes qemu-utils qemu-system-modules-spice qemu-system-modules-opengl qemu-system-gui ovmf
```

Then restart the libvirt service:

```
sudo systemctl restart libvirtd
```

| Package | Provides | Error without it |
|---|---|---|
| `qemu-utils` | `qemu-img`, which creates the virtual disk | `creation of non-raw file images is not supported without qemu-img` |
| `qemu-system-modules-spice` | the SPICE display | `spice graphics are not supported with this QEMU` |
| `qemu-system-modules-opengl` | graphics acceleration (a smoother KDE) | a slow desktop, and 3D acceleration does not work |
| `qemu-system-gui` | QEMU display front-ends | the VM window may fail to open |
| `ovmf` | UEFI boot | no UEFI option; the VM boots in legacy BIOS mode |

### virt-manager (full control)

```
sudo apt install virt-manager ovmf qemu-utils qemu-system-modules-spice qemu-system-modules-opengl
```

On Fedora:

```
sudo dnf install virt-manager
```

To add your user to the libvirt group, so you are not asked for a password each time:

```
sudo usermod -aG libvirt "$USER"
```

Then log out and back in.

## Virtual machine settings

| Setting | Lite | Standard and Pro |
|---|---|---|
| Memory | 4 GB (6 GB is better) | 6 GB (8 GB is better) |
| Disk | 40 GB | 64 GB |
| CPUs | 2 or more | 4 or more |
| Firmware | UEFI (recommended) | UEFI (recommended) |

**UEFI or BIOS?** The first ISOs (26.11.28 and 26.11.29) boot with UEFI only; with BIOS you get `Boot failed: Could not read from CDROM (code 0009)`. Later ISOs boot with both, and UEFI stays the better choice because it supports Secure Boot.
- **Boxes:** open the machine's properties after creating it and make sure the firmware is UEFI, if the option is shown.
- **virt-manager:** tick "Customize configuration before install" in the last step. Then, under "Overview", set Firmware to UEFI (on Debian: `/usr/share/OVMF/OVMF_CODE_4M.fd`). To try Secure Boot, choose the file ending in `.secboot.fd`.

**Graphics:** enable "3D acceleration" in Boxes, or "Virtio" with OpenGL in virt-manager, for a smooth KDE desktop.

## Verify the file before booting

```
sha256sum gnutux-os-lite-26.11.29.iso
```

Compare the result with the `.sha256` file published with the release. The `get-iso.sh` download script does this check for you.

## Checklist

1. **Boot:** the GRUB menu with GNUTUX branding appears, then the Plymouth screen, then the live desktop.
2. **Live session:** the welcome screen opens, the logo and wallpaper show, and Arabic text runs in the right direction.
3. **Installation:** the Anaconda installer finishes; then you reboot and log in.
4. **After installation:**
   - The "Editions" page of the welcome screen shows the current edition correctly.
   - Switching to another edition works: you are asked for your password, the process finishes, then you reboot.
5. **Check the edition after the switch:**

   ```
   cat /usr/share/gnutux/edition
   ```

   ```
   rpm-ostree status
   ```

   The new edition must show, and the image must start with `ostree-image-signed`.
6. **Roll back if needed:**

   ```
   rpm-ostree rollback
   ```

   Then reboot to return to the previous edition.

Report any error, with a screenshot, on the issues page: https://github.com/SalehGNUTUX/GNUTUX-OS/issues
