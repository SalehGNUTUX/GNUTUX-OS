// GNUTUX OS layout "Top minimal": one top bar, apps from the full-screen dashboard
var top = new Panel
top.location = "top"
top.height = 2 * Math.ceil(gridUnit * 1.6 / 2)
top.floating = false
top.addWidget("org.kde.plasma.kickerdash")
top.addWidget("org.kde.plasma.icontasks")
top.addWidget("org.kde.plasma.panelspacer")
top.addWidget("org.kde.plasma.digitalclock")
top.addWidget("org.kde.plasma.panelspacer")
top.addWidget("org.kde.plasma.systemtray")

// Keep the wallpaper plugin on every desktop
var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
}
