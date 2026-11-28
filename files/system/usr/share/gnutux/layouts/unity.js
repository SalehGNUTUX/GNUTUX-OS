// GNUTUX OS layout "Unity": top bar with the global menu, vertical dock on the left
var top = new Panel
top.location = "top"
top.height = 2 * Math.ceil(gridUnit * 1.6 / 2)
top.floating = false
top.addWidget("org.kde.plasma.appmenu")
top.addWidget("org.kde.plasma.panelspacer")
top.addWidget("org.kde.plasma.systemtray")
top.addWidget("org.kde.plasma.digitalclock")

var side = new Panel
side.location = "left"
side.height = 2 * Math.ceil(gridUnit * 3 / 2)
side.floating = false
side.addWidget("org.kde.plasma.kickoff")
side.addWidget("org.kde.plasma.icontasks")

// Keep the wallpaper plugin on every desktop
var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
}
