// GNUTUX OS layout "Classic": one bottom panel (Plasma's default panel)
loadTemplate("org.kde.plasma.desktop.defaultPanel")

// Keep the wallpaper plugin on every desktop
var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
}
