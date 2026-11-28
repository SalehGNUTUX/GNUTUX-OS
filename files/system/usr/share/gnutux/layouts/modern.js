// GNUTUX OS layout "Modern": global menu bar on top, open-windows bar at the bottom
var top = new Panel
top.location = "top"
top.height = 2 * Math.ceil(gridUnit * 1.6 / 2)
top.floating = false
top.addWidget("org.kde.plasma.kickoff")
top.addWidget("org.kde.plasma.appmenu")
top.addWidget("org.kde.plasma.panelspacer")
top.addWidget("org.kde.plasma.digitalclock")
top.addWidget("org.kde.plasma.panelspacer")
top.addWidget("org.kde.plasma.systemtray")

var bottom = new Panel
bottom.location = "bottom"
bottom.height = 2 * Math.ceil(gridUnit * 2.2 / 2)
bottom.floating = false
bottom.addWidget("org.kde.plasma.taskmanager")
bottom.addWidget("org.kde.plasma.marginsseparator")
bottom.addWidget("org.kde.plasma.pager")
bottom.addWidget("org.kde.plasma.showdesktop")

// Keep the wallpaper plugin on every desktop
var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
}
