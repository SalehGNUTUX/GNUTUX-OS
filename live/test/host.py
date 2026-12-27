#!/usr/bin/env python3
"""GNUTUX OS install test, runner side: start QEMU, watch its serial console,
take the screenshots it asks for.

    host.py install SECONDS bios|uefi ISO ENTRY     ENTRY: 0 Try, 1 Install
    host.py boot    SECONDS bios|uefi
    host.py desktop SECONDS bios|uefi               live/test/desktop.sh: the user's desktop
    host.py update|updated SECONDS bios|uefi        live/test/update.sh

With GNUTUX_RECORD=1 the screen is also recorded (install and desktop): a
frame a second in rec/<mode>/, which the workflow turns into rec-<mode>.mp4
(tools/make-promo.py uses it in the promotional video).
"""
import json
import os
import re
import socket
import subprocess
import sys
import time

mode, limit, fw = sys.argv[1], int(sys.argv[2]), sys.argv[3]
os.makedirs("shots", exist_ok=True)
serial = f"serial-{mode}.log"
open(serial, "w").close()
q = ["qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-m", "8192", "-smp", "4", "-machine", "q35",
     "-display", "none", "-vga", "std", "-serial", f"file:{serial}", "-qmp", "unix:qmp.sock,server,nowait",
     "-nic", "user,model=virtio-net-pci", "-device", "qemu-xhci", "-device", "usb-tablet",
     "-drive", "file=disk.qcow2,format=qcow2,if=none,id=hd,cache=unsafe,discard=unmap", "-device", "virtio-blk-pci,drive=hd,bootindex=2"]
if fw == "uefi":
    q += ["-drive", "if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd",
          "-drive", "if=pflash,format=raw,file=vars.fd"]
script = {"install": "drive.py", "boot": "report.sh", "desktop": "desktop.sh"}.get(mode, "update.sh")
# The unit that runs the test reaches systemd as SMBIOS credentials: the ISO and
# the installed system are the real ones, unchanged.
unit = f"""[Unit]
Description=GNUTUX install test (CI)
[Service]
Type=simple
ExecStart=/usr/bin/bash -c 'mkdir -p /run/gtest && mount -o ro /dev/disk/by-label/GTEST /run/gtest && cp /run/gtest/{script} /run/gtest-run && exec {"python3" if script.endswith("py") else "bash"} /run/gtest-run {mode}'
"""
dropin = "[Unit]\nWants=gtest.service\n"
import base64  # noqa: E402
for name, text in (("systemd.extra-unit.gtest.service", unit), ("systemd.unit-dropin.multi-user.target", dropin)):
    with open(name + ".txt", "w") as f:
        f.write(f"io.systemd.credential.binary:{name}={base64.b64encode(text.encode()).decode()}")
    q += ["-smbios", f"type=11,path={name}.txt"]
q += ["-device", "virtio-scsi-pci", "-drive", "file=gtest.iso,format=raw,if=none,id=t,readonly=on", "-device", "scsi-cd,drive=t"]
if mode == "install":
    q += ["-drive", f"file={sys.argv[4]},format=raw,if=none,id=cd,readonly=on", "-device", "scsi-cd,drive=cd,bootindex=1"]
p = subprocess.Popen(q)
for _ in range(50):
    if os.path.exists("qmp.sock"):
        break
    time.sleep(0.2)
s = socket.socket(socket.AF_UNIX)
s.connect("qmp.sock")
f = s.makefile("rw")
f.readline()


def qmp(cmd, **args):
    f.write(json.dumps({"execute": cmd, "arguments": args}) + "\n")
    f.flush()
    while True:
        r = json.loads(f.readline())
        if "return" in r or "error" in r:
            return r


def shot(name):
    try:
        qmp("screendump", filename=os.path.abspath(f"shots/{mode}-{name}.png"), format="png")
    except (OSError, ValueError):  # the machine has just switched itself off
        print(f"no picture {name}: the machine is off", flush=True)


qmp("qmp_capabilities")
start, done, pos = time.time(), False, 0
entry, next_shot, n = int(sys.argv[5]) if mode == "install" else 0, 2.0, 0
RECORD = os.environ.get("GNUTUX_RECORD") == "1" and mode in ("install", "desktop")
next_frame, frame = 0.0, 0
if RECORD:
    os.makedirs(f"rec/{mode}", exist_ok=True)
pressed = entry == 0
END = {"install": "GNUTUX-INSTALL-END", "boot": "GNUTUX-INSTALLED-END", "desktop": "GNUTUX-DESKTOP-END"}.get(mode, "GNUTUX-UPDATE-END")
while time.time() - start < limit and p.poll() is None:
    t = time.time() - start
    if RECORD and t >= next_frame:
        try:
            qmp("screendump", filename=os.path.abspath(f"rec/{mode}/{frame:06d}.png"), format="png")
            frame += 1
        except (OSError, ValueError):
            pass
        next_frame = t + 1.0
    if t >= next_shot and t < 120:  # the boot, frame by frame
        shot(f"boot-{int(t):03d}s")
        next_shot += 1.5
    text = open(serial, errors="replace").read()
    for line in text[pos:].splitlines(keepends=True):
        if not line.endswith("\n"):
            break
        pos += len(line)
        print(line.rstrip(), flush=True)
        m = re.search(r"GNUTUX-SNAP (\S+)", line)
        if m:
            shot(m.group(1))
        m = re.search(r"GNUTUX-MOUSE (\d+) (\d+)( click)?", line)  # per thousand of the screen
        if m:
            qmp("input-send-event", events=[{"type": "abs", "data": {"axis": a, "value": int(v) * 32767 // 1000}}
                                            for a, v in (("x", m.group(1)), ("y", m.group(2)))])
            for down in ((True, False) if m.group(3) else ()):
                time.sleep(0.1)
                qmp("input-send-event", events=[{"type": "btn", "data": {"button": "left", "down": down}}])
        if END in line:
            done = True
    if not pressed and t > 6:
        # the boot menu waits 10 s: second entry, "Install GNUTUX OS"
        for k in ("down", "ret"):
            qmp("send-key", keys=[{"type": "qcode", "data": k}])
            time.sleep(0.6)
        pressed = True
    if done and mode == "boot":
        time.sleep(20)
        shot("z-first-screen")
        qmp("system_powerdown")
        mode_end = time.time() + 60
        while p.poll() is None and time.time() < mode_end:
            time.sleep(1)
        break
    time.sleep(0.5)
if p.poll() is None:
    shot("z-last")
    if done:
        for _ in range(90):
            if p.poll() is not None:
                break
            time.sleep(1)
    if p.poll() is None:
        p.terminate()
        p.wait()
print(f"{mode}: {'finished' if done else 'NOT FINISHED'} after {int(time.time() - start)} s")
sys.exit(0 if done else 1)
