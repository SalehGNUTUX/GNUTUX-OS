// GNUTUX OS layout "Top minimal": a single top bar: full-screen app dashboard, global
// menu, then the app icons, tray and clock at the far end.

// Shared by every GNUTUX layout (each file stands alone)
var LAUNCHERS = ["preferred://browser", "preferred://filemanager", "applications:org.gnutux.Store.desktop",
                 "applications:org.kde.discover.desktop", "applications:systemsettings.desktop",
                 "applications:org.gnutux.Welcome.desktop"]
// live session: keep the installer first
if (typeof applicationExists === "function" && applicationExists("liveinst")) {
    LAUNCHERS.unshift("applications:liveinst.desktop")
}
function menu(panel, plugin) {  // application menu with the GNUTUX logo
    var w = panel.addWidget(plugin || "org.kde.plasma.kickoff")
    w.currentConfigGroup = ["General"]
    w.writeConfig("icon", "gnutux-os")
    return w
}
function tasks(panel, plugin, fill, grouping) {  // task manager with the pinned apps
    var w = panel.addWidget(plugin)
    w.currentConfigGroup = ["General"]
    w.writeConfig("launchers", LAUNCHERS)
    w.writeConfig("fill", fill)
    if (grouping !== undefined) w.writeConfig("groupingStrategy", grouping)
    return w
}
function spacer(panel) {  // flexible space: pushes what follows to the far end
    var w = panel.addWidget("org.kde.plasma.panelspacer")
    w.currentConfigGroup = ["General"]
    w.writeConfig("expanding", true)
    return w
}
function globalMenu(panel) {  // menus of the active window (File, Edit, ...)
    return panel.addWidget("org.kde.plasma.appmenu")
}
function bar(location, units, floating) {
    var p = new Panel
    p.location = location
    p.height = 2 * Math.ceil(gridUnit * units / 2)
    p.floating = floating
    return p
}

var top = bar("top", 1.8, false)
menu(top, "org.kde.plasma.kickerdash")
globalMenu(top)
spacer(top)
tasks(top, "org.kde.plasma.icontasks", false)
top.addWidget("org.kde.plasma.systemtray")
top.addWidget("org.kde.plasma.digitalclock")

// Keep the wallpaper plugin on every desktop
var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
}
