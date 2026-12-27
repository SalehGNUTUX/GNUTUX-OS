# Updates and the Store

GNUTUX OS is an atomic system: the system is one complete image whose parts are never changed one by one. An update prepares a new image next to the running system, and you move to it only when you restart. So the system cannot break halfway through an update, and the previous version stays kept to go back to.

The pictures come from the test of the Standard edition "Salé 26.12.27", in Arabic.

## GNUTUX Updater

The system looks for updates and downloads them in the background every few hours, and a notification tells you when one is ready. Every new release, such as moving from one release to the next, arrives the same way, without downloading an ISO and without installing again.

Open **GNUTUX Updater** from the menu to see:

- **Your system now**: the release name and build number, and whether something newer exists. "Check now" looks right away; "Update now" downloads and prepares the update while you keep working, then "Restart now" makes it active.
- **What's new**: what changed in the latest update to reach your system.
- **Update channel**: stable (the default) or beta. Changes reach the beta channel first, to be tried, and may have bugs; you can go back to stable at any time.
- **Back to the previous system**: if something breaks after an update, press "Go back" and the previous system returns at the next restart. Your files are not affected.
- **Apps**: Flatpak apps are updated automatically every day; GNUTUX Store apps from the store itself.

![GNUTUX Updater on an up-to-date system](../../docs/assets/wiki/updater.jpg)

## Going back from the boot menu

If you cannot reach the desktop after an update, pick the boot menu line that ends in **(previous)**, such as "GNUTUX OS 26.12.11 (previous)", which carries the build date of the previous system. It boots the previous system as it was. The menu shows for 5 seconds on every boot.

![The boot menu: the current and the previous system](../../docs/assets/shots/grub.jpg)

## From the terminal

The same actions the window uses:

```
gnutux-updater --check
gnutux-updater --update
gnutux-updater --channel beta
gnutux-updater --channel stable
gnutux-updater --rollback
```

`--check` tells you whether something newer exists, `--update` downloads and prepares it, `--channel` moves you to another channel, and `--rollback` takes you back to the previous system at the next restart.

## GNUTUX Store

Every GNUTUX project in one place: Linux apps installed and updated with one click and checked against their checksum, Android apps through a QR code, web apps and terminal tools. It has search and categories, a page for what you have installed and one for updates, and a "Latest releases" section that lists apps by release date with a "New" label on releases from the last two weeks. Without a connection on the first start, it shows the list that came with the system, tries again by itself and says why: no connection, a wrong date on the computer, or the server. The same store is on the website: https://salehgnutux.github.io/GNUTUX-OS/en/store/

![GNUTUX Store](../../docs/assets/wiki/store.jpg)

## Other pages

- [Installing GNUTUX OS step by step](Installation.md)
- [Desktop layouts](Desktop-layouts.md)
