#!/usr/bin/python3
"""GNUTUX OS install test (CI): use the live system's installer as a person would.

Runs as root inside the live session started from the real ISO (test-install.yml
hands it over on a second CD). The installer's window is a Firefox page: a
wrapper starts that Firefox with its remote control (Marionette), and this
script reads the page, picks the language and the method, presses Next and waits
for the end. Everything is reported on the serial console (/dev/ttyS0).
"""
import glob
import json
import os
import re
import socket
import subprocess
import sys
import time

LOCALE = "ar_MA"
USER, PASSWORD = "tester", "Gnutux-12-2026"
START = time.time()
OUT = open("/dev/ttyS0", "w", buffering=1)


def say(*a):
    print(f"[{int(time.time() - START):4d}s]", *a, file=OUT)


def sh(cmd, timeout=120):
    r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, timeout=timeout)
    return (r.stdout + r.stderr).strip()


class Marionette:
    def __init__(self):
        self.s, self.n, self.buf = socket.create_connection(("127.0.0.1", 2828), timeout=180), 0, b""
        self.recv()
        self.cmd("WebDriver:NewSession", {"capabilities": {"alwaysMatch": {"acceptInsecureCerts": True}}})

    def recv(self):
        while b":" not in self.buf:
            self._more()
        size, rest = self.buf.split(b":", 1)
        self.buf = rest
        while len(self.buf) < int(size):
            self._more()
        msg, self.buf = self.buf[:int(size)], self.buf[int(size):]
        return json.loads(msg)

    def _more(self):
        d = self.s.recv(65536)
        if not d:
            raise ConnectionError("Firefox closed the connection")
        self.buf += d

    def cmd(self, name, params=None):
        self.n += 1
        m = json.dumps([0, self.n, name, params or {}]).encode()
        self.s.sendall(str(len(m)).encode() + b":" + m)
        while True:
            r = self.recv()
            if r[0] == 1 and r[1] == self.n:
                if r[2]:
                    raise RuntimeError(f"{name}: {r[2].get('message', r[2])}")
                return r[3]

    def js(self, code, *args):
        return self.cmd("WebDriver:ExecuteScript", {"script": code, "args": list(args)}).get("value")

    def click(self, css):
        e = self.cmd("WebDriver:FindElement", {"using": "css selector", "value": css})["value"]
        self.cmd("WebDriver:ElementClick", {"id": list(e.values())[0]})

    def type(self, css, text):
        e = self.cmd("WebDriver:FindElement", {"using": "css selector", "value": css})["value"]
        eid = list(e.values())[0]
        self.cmd("WebDriver:ElementClear", {"id": eid})
        self.cmd("WebDriver:ElementSendKeys", {"id": eid, "text": text})

    def has(self, css):
        return self.js("return !!document.querySelector(arguments[0])", css)

    def wait(self, what, css, timeout=120):
        end = time.time() + timeout
        while time.time() < end:
            if self.has(css):
                return True
            time.sleep(1)
        raise TimeoutError(f"{what}: {css} did not appear in {timeout} s")


def wrap_firefox():
    """The installer's Firefox, with its remote control on."""
    if not os.path.exists("/usr/bin/firefox.real"):
        os.rename("/usr/bin/firefox", "/usr/bin/firefox.real")
        with open("/usr/bin/firefox", "w") as f:
            f.write('#!/bin/sh\nexec /usr/bin/firefox.real --marionette --remote-allow-system-access "$@"\n')
        os.chmod("/usr/bin/firefox", 0o755)


def installer_firefox(remote):
    """(pid, address) of the installer's Firefox; remote: the one with remote control."""
    for p in glob.glob("/proc/[0-9]*/cmdline"):
        try:
            args = [a.decode("utf-8", "replace") for a in open(p, "rb").read().split(b"\0") if a]
        except OSError:
            continue
        if args and "firefox" in args[0] and "-contentproc" not in args and "anaconda-webui" in args[-1] \
                and ("--marionette" in args) == remote:
            return int(p.split("/")[2]), args[-1]
    return None


def start_installer():
    """As the icon does: in the user's session (Plasma starts its apps there too)."""
    subprocess.Popen(["systemd-run", "--machine=liveuser@.host", "--user", "--collect", "--unit=gtest-installer",
                      "/usr/libexec/gnutux-liveinst"], stdout=open("/tmp/liveinst.log", "a"), stderr=subprocess.STDOUT)


def look_then_close():
    """The installer untouched, as the user gets it; then closed, to start it again with remote control."""
    end = time.time() + 400
    while not (found := installer_firefox(False)):
        if time.time() > end:
            raise TimeoutError("the installer window never opened by itself")
        time.sleep(2)
    say("installer window opened:", found[1])
    time.sleep(60)
    snap("installer-as-the-user-sees-it")
    os.kill(found[0], 15)
    end = time.time() + 90
    while sh("pgrep -f '(^|/)(anaconda|webui-desktop)( |$)'"):
        if time.time() > end:
            say("still running after the window was closed:", sh("pgrep -af '(^|/)(anaconda|webui-desktop)( |$)'"))
            raise TimeoutError("the installer did not end when its window was closed")
        time.sleep(2)
    say("installer closed")


def wait_installer_window(timeout=600):
    """Connect to the installer's Firefox (in its own network namespace if it has
    one). With remote control on, Firefox does not load the address it is
    started with, so it is opened from here."""
    end, why = time.time() + timeout, "its window never opened"
    while time.time() < end:
        found = installer_firefox(True)
        if found:
            try:
                if os.readlink(f"/proc/{found[0]}/ns/net") != os.readlink("/proc/self/ns/net"):
                    fd = os.open(f"/proc/{found[0]}/ns/net", os.O_RDONLY)
                    os.setns(fd, os.CLONE_NEWNET)
                m = Marionette()
                m.cmd("WebDriver:Navigate", {"url": found[1]})
                say("address:", m.cmd("WebDriver:GetCurrentURL").get("value"))
                return m
            except (OSError, RuntimeError, ValueError) as ex:
                why = f"{type(ex).__name__}: {ex}"
        time.sleep(3)
    raise TimeoutError("the installer could not be reached: " + why)


SNAP = 0


def snap(name):
    """Ask the host for a screenshot and give it time to take it."""
    global SNAP
    SNAP += 1
    say(f"GNUTUX-SNAP {SNAP:02d}-{name}")
    time.sleep(4)


def page_text(m, limit=1500):
    t = m.js("return (document.querySelector('main')||document.body).innerText") or ""
    return re.sub(r"\s*\n\s*", " | ", t)[:limit]


def run():
    say("GNUTUX-INSTALL-BEGIN")
    say("cmdline:", open("/proc/cmdline").read().strip())
    say("firmware:", "UEFI" if os.path.isdir("/sys/firmware/efi") else "BIOS")
    say("splash:", sh("journalctl -b -o cat --no-pager | grep -iE 'plymouth|simpledrm|bochs|i915|fb0' | head -12"))
    end = time.time() + 400
    while time.time() < end and not sh("pgrep -u liveuser plasmashell"):
        time.sleep(2)
    say("desktop is up:", sh("pgrep -au liveuser plasmashell | head -1"))
    say("disks:", sh("lsblk -dno NAME,SIZE,TYPE,MODEL"))
    say("default browser:", sh("runuser -u liveuser -- xdg-mime query default x-scheme-handler/https"),
        "|", sh("rpm -q brave-browser firefox anaconda-webui anaconda-live | tr '\\n' ' '"))
    time.sleep(15)
    snap("desktop")
    if "gnutux.install=1" in open("/proc/cmdline").read():  # "Install GNUTUX OS": it opens by itself
        look_then_close()
    wrap_firefox()
    t0 = time.time()
    start_installer()
    m = wait_installer_window()
    m.wait("first page", "#installation-next-btn", 300)
    say(f"installer ready after {int(time.time() - t0)} s")

    last, since, tried = "", time.time(), 0
    while True:
        page = (m.js("return window.location.hash") or "").replace("#/", "")
        if page != last:
            say("PAGE", page)
            last, since, tried = page, time.time(), 0
            time.sleep(3)
        if time.time() - since > 400:
            snap("stuck")
            raise TimeoutError(f"stuck on {page}: {page_text(m)}")
        if page.endswith("progress"):
            break
        if tried == 0:
            say("text:", page_text(m, 900))
        if page.endswith("language") and tried == 0:
            opt = m.js("const o=[...document.querySelectorAll('[id*=language-option]')].find(e=>e.id.endsWith(arguments[0]));"
                       "if(o){const b=o.querySelector('button')||o; b.click(); return o.id} return ''", LOCALE)
            say("language option:", opt)
            if not opt:
                say("Arabic options:", m.js("return [...document.querySelectorAll('[id*=language-option]')].map(e=>e.id).filter(i=>i.includes('-ar')).join(' ')"))
                raise RuntimeError("the installer does not offer Arabic (Morocco)")
            time.sleep(8)
            say("keyboards offered:", m.js("const e=document.querySelector('[id$=selected-keyboards]');return e?e.innerText:''"),
                "|", sh("localectl status").replace("\n", " "))
        if page.endswith("method") and tried == 0:
            time.sleep(6)
            say("after loading:", page_text(m, 1200))
            say("required space:", sh("grep -n 'GiB\\|500 MB' /usr/lib*/python3*/site-packages/pyanaconda/modules/payloads/source/rpm_ostree/rpm_ostree.py"))
            say("scenarios:", m.js("return [...document.querySelectorAll('input[id*=scenario]')].map(e=>e.id+(e.disabled?' (off)':'')+(e.checked?' (on)':'')).join(', ')"))
            for s in ("erase-all", "use-free-space"):
                if m.has(f"[id$='scenario-{s}']:not([disabled])"):
                    m.js("document.querySelector(arguments[0]).click()", f"[id$='scenario-{s}']")
                    say("method:", s)
                    break
        if page.endswith("accounts") and tried == 0:
            p = "anaconda-screen-accounts-create-account"
            m.type(f"#{p}-full-name", "مجرّب GNUTUX")
            # leaving the full name, the installer proposes a user name; type ours after that
            m.click(f"#{p}-user-name")
            time.sleep(5)
            m.type(f"#{p}-user-name", USER)
            m.type(f"#{p}-password-field", PASSWORD)
            m.type(f"#{p}-password-confirm-field", PASSWORD)
        if page.endswith("review"):
            box = "[id$='next-confirmation-checkbox']"
            if m.has(box + ":not(:checked)"):
                m.js("document.querySelector(arguments[0]).click()", box)
                time.sleep(1)
        if tried == 0:
            snap(page.replace("anaconda-screen-", "") or "first")
        if m.has("#installation-next-btn:not([aria-disabled=true]):not([disabled])"):
            m.click("#installation-next-btn")
        tried += 1
        time.sleep(4)

    t1, shown = time.time(), ""
    while True:
        if m.has("[class*='status-success']"):
            break
        bad = m.js("const e=document.querySelector('[id^=critical-error],[id$=installation-error-dialog]');return e?e.innerText:''")
        if bad:
            snap("failed")
            raise RuntimeError("the installer reports: " + bad[:1500])
        if time.time() - t1 > 3000:
            raise TimeoutError("installation took more than 50 minutes: " + page_text(m))
        t = page_text(m, 300)
        if t != shown:
            say("progress:", t)
            shown = t
        time.sleep(15)
    say(f"INSTALLED in {int(time.time() - t1)} s:", page_text(m, 400))
    snap("installed")


try:
    run()
    say("GNUTUX-INSTALL-OK")
except Exception as ex:  # noqa: BLE001 - reported to the workflow
    say("GNUTUX-INSTALL-FAILED", type(ex).__name__, ex)
    snap("at-the-failure")
    say("--- program.log\n" + sh("grep -vE 'udevadm|lsblk' /tmp/program.log | tail -40 | cut -c1-300"))
    if os.path.isdir("/mnt/sysroot/usr"):
        say("--- the target's /var\n" + sh("namei -om /mnt/sysroot/var/home; findmnt -R /mnt/sysroot | cut -c1-150; ls -lanZ /mnt/sysroot/var"))
        say("--- tmpfiles rules under /var/home\n" + sh("grep -rnE '^[^#]*[[:space:]]/(var/)?home' /mnt/sysroot/usr/lib/tmpfiles.d /mnt/sysroot/etc/tmpfiles.d"))
        say("--- systemd-tmpfiles by hand\n" + sh("for d in home roothome opt srv usrlocal mnt media spool; do echo \"== $d\"; SYSTEMD_LOG_LEVEL=info "
            "systemd-tmpfiles --create --boot --root=/mnt/sysroot --prefix=/var/$d; echo \"exit $?\"; done"))
    say("--- processes\n" + sh("ps -eo user,pid,args | grep -iE 'anaconda|webui|firefox|liveinst|cockpit' | grep -v contentproc | cut -c1-220"))
    say("--- journal\n" + sh("journalctl -b -o short-monotonic --no-pager | grep -iE 'anaconda|webui|cockpit|firefox|polkit|liveinst|gtest' | tail -40 | cut -c1-260"))
for f in ("/tmp/anaconda.log", "/tmp/storage.log", "/tmp/gnutux-signed-origin.log", "/tmp/gnutux-flatpaks.log", "/tmp/liveinst.log"):
    say(f"--- {f}\n" + sh(f"tail -n 25 {f} 2>/dev/null | cut -c1-300"))
say("GNUTUX-INSTALL-END")
time.sleep(5)
subprocess.run(["systemctl", "poweroff"])
sys.exit(0)
