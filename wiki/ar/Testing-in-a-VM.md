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

### ‏Boxes من مستودعات Debian 13 وUbuntu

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
| الذاكرة | 4 غيغابايت، ويُستحسن 6 غيغابايت | 6 غيغابايت، ويُستحسن 8 غيغابايت |
| القرص | 40 غيغابايت | 64 غيغابايت |
| المعالجات | 2 أو أكثر | 4 أو أكثر |
| نوع الإقلاع | UEFI (مستحسن) | UEFI (مستحسن) |

**UEFI أم BIOS؟** ملفات ISO الأولى (26.11.28 و26.11.29) تُقلع بنظام UEFI فقط؛ وإن اخترت BIOS ظهرت الرسالة `Boot failed: Could not read from CDROM (code 0009)`. الملفات التالية تُقلع بالنظامين، ويبقى UEFI هو الأفضل لأنه يدعم الإقلاع الآمن.
- **Boxes:** افتح خصائص الجهاز بعد إنشائه، وتأكد أن نوع الإقلاع UEFI إن ظهر الخيار.
- **virt-manager:** فعّل «Customize configuration before install» في الخطوة الأخيرة. ثم اختر في «Overview» ‏Firmware: ‏UEFI (على Debian: ‏`/usr/share/OVMF/OVMF_CODE_4M.fd`). لتجربة الإقلاع الآمن اختر الملف الذي ينتهي بـ `.secboot.fd`.

**الرسوميات:** فعّل «3D acceleration» في Boxes، أو «Virtio» مع OpenGL في virt-manager، لتكون واجهة KDE سلسة.

## تحقق من الملف قبل الإقلاع

```
sha256sum gnutux-os-lite-sale-26.12.27.iso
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
