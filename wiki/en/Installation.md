# Installing GNUTUX OS step by step

The pictures on this page come from the install test of the Standard edition "Salé 26.12.27" in a virtual machine, with Arabic chosen as the language. The steps are the same for Lite and Pro and on a real computer; in English the screens look the same, left to right.

The pictures move on by themselves; browse them with the arrows, the dots or a swipe. Each step is explained in detail below.

<!-- slides: install -->

## Before you start

- Download the ISO from the website: https://salehgnutux.github.io/GNUTUX-OS/en/#install and check its SHA-256 checksum.
- Write it to a USB stick of 8 GB or more for Lite (16 GB for Standard and Pro) with Fedora Media Writer or Ventoy.
- You need at least 64 GB of disk and 8 GB of memory (4 GB minimum). UEFI (Secure Boot supported) and legacy BIOS both work.
- **Back up your important files first.** "Use entire disk" erases everything on the disk you choose.

## 1. Boot from the stick

Boot the computer from the USB stick. The GNUTUX boot menu offers:

- **Try GNUTUX OS**: a live session to try the system without changing anything on your disk. It has an "Install GNUTUX OS" icon for whenever you want to install.
- **Install GNUTUX OS**: the same session, and the installer opens by itself once the desktop is up.
- **Try GNUTUX OS (basic graphics)**: if the first entry gives a black or garbled screen.

![The live session, with the "Install GNUTUX OS" icon in its corner. The notice at the bottom says the installer can take a few minutes to appear from a USB stick, so there is no need to click again.](../../docs/assets/wiki/live-desktop.jpg)

## 2. Language

The installer starts in English. Pick your language from the list; it also becomes the language of the installed system. Then press "Next".

![The installer's welcome screen with the language list open](../../docs/assets/wiki/install-1-welcome.jpg)
![With Arabic chosen, the installer switches to right to left](../../docs/assets/wiki/install-2-language.jpg)

## 3. Date and time

The installer sets the clock from the internet and suggests a time zone. Change it to your city if it is wrong (the test machine has no location, so it got Chicago).

![Date, time and time zone](../../docs/assets/wiki/install-3-date-time.jpg)

## 4. Installation method

Choose the disk to install on, then:

- **Use entire disk**: erases the whole disk and partitions it automatically. The easiest choice, and the one tested for every release.
- For your own partitioning or an install next to another system, use the link below the choices to open the partitioning tool, and check every partition you pick.

![Choosing the disk and the method](../../docs/assets/wiki/install-4-method.jpg)

## 5. Storage configuration (encryption)

You can encrypt the disk, so your data cannot be read without the passphrase if the computer is stolen. The passphrase is asked at every boot, **and if you forget it the data is lost**. Leave it off if you don't need it.

![The encryption option](../../docs/assets/wiki/install-5-storage.jpg)

## 6. Create an account

Type your full name, a user name and the password twice. This account has administrator rights (sudo).

![Creating the user account](../../docs/assets/wiki/install-6-account.jpg)

## 7. Review and install

This screen shows all your choices and the partitions to be made: `/boot` on ext4, and `/`, `/home` and `/var` on Btrfs. Check them, then press the install button. Installing takes a few minutes, depending on the speed of the disk and the USB stick.

![Reviewing the choices before installing](../../docs/assets/wiki/install-7-review.jpg)

## 8. Installed

When "Installation successful" appears, press "Restart", and take the USB stick out before the computer boots from it again.

![Installation successful](../../docs/assets/wiki/install-8-done.jpg)

## 9. First boot

On the first boot a "Welcome to GNUTUX OS" screen appears. Press "Start setup" and follow the steps; then the desktop and the welcome screen appear. From there you see "What's new", install GNUTUX apps, Windows programs and extra bundles, and choose the desktop layout under "Customize".

![The first-boot screen](../../docs/assets/wiki/first-setup.jpg)
![The welcome screen after logging in](../../docs/assets/wiki/welcome.jpg)

## After installing

- [Desktop layouts](Desktop-layouts.md): the seven layouts and how to switch between them.
- [Updates and the Store](Updates-and-Store.md): how the system updates itself, how to go back to the previous system, and the GNUTUX Store.
- [Testing in a virtual machine](Testing-in-a-VM.md): to try it before installing it on your computer.
