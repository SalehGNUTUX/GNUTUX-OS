// GNUTUX OS layout "Dock": global menu bar on top, floating centred dock at the bottom
var top = new Panel
top.location = "top"
top.height = 2 * Math.ceil(gridUnit * 1.6 / 2)
top.floating = false
top.addWidget("org.kde.plasma.kickoff")
top.addWidget("org.kde.plasma.appmenu")
top.addWidget("org.kde.plasma.panelspacer")
top.addWidget("org.kde.plasma.systemtray")
top.addWidget("org.kde.plasma.digitalclock")

var dock = new Panel
dock.location = "bottom"
dock.height = 2 * Math.ceil(gridUnit * 3 / 2)
dock.floating = true
dock.lengthMode = "fit"
dock.alignment = "center"
dock.hiding = "dodgewindows"
dock.addWidget("org.kde.plasma.icontasks")

// Keep the wallpaper plugin on every desktop
var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
}
