#!/usr/bin/env -S bash -exo pipefail
# GNUTUX OS: live ISO builder.
# Adapted from Titanoboa's build_iso.sh (github.com/ublue-os/titanoboa,
# Apache-2.0). Runs in a Fedora container with the live image mounted at
# /rootfs and writes /output/<label>.iso. Two additions over Titanoboa:
#   - BIOS boot (GRUB i386-pc El Torito + hybrid MBR), as in Fedora's lorax
#     ISOs, next to the UEFI boot (shim + grub on an appended ESP);
#   - the GNUTUX GRUB theme on the boot menu (both firmwares), falling back
#     to the plain menu when the theme cannot load.

dnf install -y squashfs-tools xorriso yq mtools dosfstools grub2-tools grub2-pc-modules

work=/work
iso=$work/iso-root
mkdir -p "$iso/boot/grub2" "$iso/images/pxeboot" "$iso/LiveOS"
cd "$work"

# -e must come last: mksquashfs reads every argument after it as a name to
# exclude (the compressor options used to be swallowed there: gzip, not zstd).
# Compression (2026-12-27, to make the ISOs as small as possible without slowing
# them down): zstd at its highest level (22) with 1 MiB blocks instead of
# 128 KiB; the larger blocks give most of the saving. xz (with the x86 filter)
# was tried first: smaller still, but installing took about three times longer
# (Lite in the test machine: 28-42 min instead of 8-15), since the installer
# reads the whole system out of this file and xz decompresses much more slowly
# than zstd; the live session was slower too. Identical files (the live system
# and the embedded image to install share most of theirs) are stored once.
mksquashfs /rootfs "$iso/LiveOS/squashfs.img" -all-root -noappend -processors "$(nproc)" \
    -comp zstd -Xcompression-level 22 -b 1M -e sysroot ostree

cfg=/rootfs/usr/lib/bootc-image-builder/iso.yaml
[ -f "$cfg" ] || { echo >&2 "ERROR: missing $cfg"; exit 1; }
label=$(yq -r '.label' <"$cfg")

cp -av /rootfs/usr/lib/modules/*/initramfs.img "$iso/images/pxeboot/initrd.img"
cp -av /rootfs/usr/lib/modules/*/vmlinuz "$iso/images/pxeboot/vmlinuz"

# GRUB theme
theme_src=/rootfs/usr/share/gnutux/grub-theme/gnutux
if [ -f "$theme_src/theme.txt" ]; then
    mkdir -p "$iso/boot/grub2/themes"
    cp -a "$theme_src" "$iso/boot/grub2/themes/gnutux"
fi

# grub.cfg, shared by the UEFI and the BIOS loader. The theme path is absolute
# on the ISO ($root), since the two loaders have different prefixes.
{
cat <<EOF
set timeout=$(yq -r '.grub2.timeout // 10' <"$cfg")
set default="$(yq -r '.grub2.default // 0' <"$cfg")"
set menu_auto_hide=false
set timeout_style=menu

function load_video {
  insmod all_video
}
load_video
set gfxpayload=keep
insmod gzio
insmod part_gpt
insmod part_msdos
insmod iso9660
insmod chain

search --no-floppy --set=root -l '$label'

set gnutux_theme=(\$root)/boot/grub2/themes/gnutux
if [ -f \$gnutux_theme/theme.txt ]; then
  insmod gfxterm
  insmod gfxmenu
  insmod png
  loadfont \$gnutux_theme/gnutux-regular-16.pf2
  loadfont \$gnutux_theme/gnutux-regular-20.pf2
  loadfont \$gnutux_theme/gnutux-bold-20.pf2
  loadfont \$gnutux_theme/gnutux-bold-34.pf2
  set gfxmode=auto
  # gfxterm would pick the last loaded (34 pt) font and refuse to start
  set gfxterm_font="GNUTUX Regular 16"
  terminal_output gfxterm
  set theme=\$gnutux_theme/theme.txt
  export theme
fi
EOF
for i in $(yq '.grub2.entries | keys | .[]' <"$cfg"); do
    name=$(yq -r ".grub2.entries[$i].name" <"$cfg")
    linux=$(yq -r ".grub2.entries[$i].linux" <"$cfg")
    initrd=$(yq -r ".grub2.entries[$i].initrd" <"$cfg")
    echo
    echo "menuentry '$name' {"
    echo "  linux $linux"
    [ "$initrd" = null ] || echo "  initrd $initrd"
    echo "}"
done
} > "$work/grub.cfg"

# UEFI: shim + grub from the image, on an ESP appended to the ISO, and the same
# EFI tree inside the ISO (Fedora's grub looks for its config there).
cp -avT /rootfs/boot/efi/EFI "$work/EFI"
for d in "$work"/EFI/*; do cp "$work/grub.cfg" "$d/grub.cfg"; done
cp -avT "$work/EFI" "$iso/EFI"
truncate -s 100M "$work/uefi.img"
mkfs.fat -F32 "$work/uefi.img"
mcopy -v -i "$work/uefi.img" -s "$work/EFI" ::

# BIOS: GRUB El Torito image plus its modules (loaded from /boot/grub2/i386-pc).
cp "$work/grub.cfg" "$iso/boot/grub2/grub.cfg"
cp -a /usr/lib/grub/i386-pc "$iso/boot/grub2/i386-pc"
mkdir -p "$iso/images"
grub2-mkimage -O i386-pc-eltorito -d /usr/lib/grub/i386-pc -p /boot/grub2 \
    -o "$iso/images/eltorito.img" \
    iso9660 biosdisk part_msdos part_gpt search search_label normal configfile linux

xorriso -as mkisofs \
    -R \
    -V "$label" \
    --grub2-mbr /usr/lib/grub/i386-pc/boot_hybrid.img \
    -partition_offset 16 \
    -appended_part_as_gpt \
    -append_partition 2 C12A7328-F81F-11D2-BA4B-00A0C93EC93B "$work/uefi.img" \
    -iso_mbr_part_type EBD0A0A2-B9E5-4433-87C0-68B6B72699C7 \
    -c boot.cat --boot-catalog-hide \
    -b images/eltorito.img -no-emul-boot -boot-load-size 4 -boot-info-table --grub2-boot-info \
    -eltorito-alt-boot \
    -e --interval:appended_partition_2:all:: -no-emul-boot \
    -iso-level 3 \
    -o "/output/$label.iso" \
    "$iso"
