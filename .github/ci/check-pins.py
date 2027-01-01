"""Check the committed source inventory only; do not fetch or apply patches."""
import json
from pathlib import Path
import re
import subprocess

def git(*args):
    return subprocess.check_output(["git",*args], text=True)
def require(condition, message):
    if not condition: raise ValueError(message)

manifest=json.loads(Path("drivers/mt6639/source-sha256.json").read_text())
require(set(manifest)=={"btusb.c","btintel.h","btbcm.h","btrtl.h","btmtk.h"},"unexpected driver source names")
require(all(re.fullmatch(r"[a-f0-9]{64}",value) for value in manifest.values()),"invalid pinned hash")
dkms=Path("drivers/mt6639/dkms.conf").read_text()
require(re.search(r'(?m)^AUTOINSTALL="no"$',dkms),"driver must not automatically install on unverified kernels")
patch=Path("patches/0001-btusb-asus-mt6639-device-id.patch")
require(git("apply","--numstat",str(patch)).strip().split()==["4","0","btusb.c"],"unexpected patch scope")
require("+\t{ USB_DEVICE(0x0489, 0xe13a)," in patch.read_text(),"expected device ID not found")
if Path(".gitmodules").exists():
    lock=json.loads(Path("sources.lock.json").read_text())
    require(set(lock)=={"omarchy-pods","librepods-upstream"},"unexpected submodule lock entries")
    entries={}
    for record in git("ls-tree","-r","HEAD").splitlines():
        meta,path=record.split("\t",1)
        if meta.startswith("160000 "):
            entries[path]=meta.split()[-1]
    require(set(entries)=={f"vendor/{name}" for name in lock},"unexpected gitlinks")
    keys=set(git("config","--file",".gitmodules","--name-only","--list").splitlines())
    expected_keys=set()
    for name,metadata in lock.items():
        path=f"vendor/{name}"
        key=f"submodule.{path}"
        expected_keys |= {f"{key}.path",f"{key}.url"}
        require(git("config","--file",".gitmodules","--get",f"{key}.path").strip()==path,"gitmodule path mismatch")
        url=git("config","--file",".gitmodules","--get",f"{key}.url").strip()
        require(url==metadata["url"] and re.fullmatch(r"https://github\.com/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+\.git",url),"submodule URL mismatch or unsupported transport")
        require(entries[path]==metadata["commit"] and re.fullmatch(r"[a-f0-9]{40}",metadata["commit"]),"gitlink pin mismatch")
    require(keys==expected_keys,"unexpected submodule metadata")
    print("Two source lock/gitlink pins match; no submodule checkout.")
print("Driver hash manifest, localized patch metadata, and no automatic DKMS install verified.")
