// GNUTUX OS layout "Dock": top bar with the menu, the global menu, tray and clock;
// a floating dock of icons centred at the bottom; it hides while a window is maximized or over it.

// Shared by every GNUTUX layout (each file stands alone)
var LAUNCHERS = ["preferred://browser", "preferred://filemanager", "applications:org.gnutux.Store.desktop",
                 "applications:org.kde.discover.desktop", "applications:systemsettings.desktop",
                 "applications:org.gnutux.Welcome.desktop"]
// live session: keep the installer first
if (typeof applicationExists === "function" && applicationExists("liveinst")) {
    LAUNCHERS.unshift("applications:liveinst.desktop")
}
// Application menu with the GNUTUX logo; each layout has the one that suits it:
//   "list"   Kickoff, programs in a list      "grid"     Kickoff, programs as icons
//   "cascade" classic menu with submenus      "fullscreen" Application Dashboard
// Categories open when the pointer passes over them, without a click (the last
// two do so by themselves).
function menu(panel, kind) {
    var plugins = {cascade: "org.kde.plasma.kicker", fullscreen: "org.kde.plasma.kickerdash"}
    var w = panel.addWidget(plugins[kind] || "org.kde.plasma.kickoff")
    w.currentConfigGroup = ["General"]
    w.writeConfig("icon", "gnutux-os")
    if (kind === "cascade") {
        w.writeConfig("showIconsRootLevel", true)
    } else if (kind !== "fullscreen") {
        w.writeConfig("switchCategoryOnHover", true)
        w.writeConfig("applicationsDisplay", kind === "grid" ? 0 : 1)  // 0 grid, 1 list
    }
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

var top = bar("top", 1.6, false)
menu(top, "fullscreen")
globalMenu(top)
spacer(top)
top.addWidget("org.kde.plasma.systemtray")
top.addWidget("org.kde.plasma.digitalclock")

var dock = bar("bottom", 3, true)
dock.lengthMode = "fit"
dock.alignment = "center"
dock.hiding = "dodgewindows"  // visible, and hides when a window is maximized or passes over it
tasks(dock, "org.kde.plasma.icontasks", true)

// Keep the wallpaper plugin on every desktop
var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
}
