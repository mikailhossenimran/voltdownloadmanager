#!/bin/bash
# Host side (Git Bash on Windows): one VDM window in the lab VM, cropped from VirtualBox's own
# screenshot (capturing an OpenGL window from inside the guest gives an empty image).
#   shot-host.sh <vm> <label> <main|fileinfo|show name> <lang> <light|dark> <out.png>
# VDM_STATE (a saved downloads.json in the guest) and VDM_SEEN (extension-seen lines) pass through
# to shots.sh. VDM_VM_USER / VDM_VM_PASSWORD as for vm.ps1.
V="${VBOXMANAGE:-/c/Program Files/Oracle/VirtualBox/VBoxManage.exe}"
user=${VDM_VM_USER:-vdm}; pass=${VDM_VM_PASSWORD:-}
keys="${USERPROFILE:-$HOME}/.vdm-dev/vm-account.txt"
if [ -z "$pass" ] && [ -f "$keys" ]; then
  pass=$(sed -n 's/^[[:space:]]*password:[[:space:]]*//p' "$keys" | head -1 | tr -d '
')
  [ -n "${VDM_VM_USER:-}" ] || user=$(sed -n 's/^[[:space:]]*user:[[:space:]]*//p' "$keys" | head -1 | tr -d '
')
fi
[ -n "$pass" ] || { echo "no VM account: set VDM_VM_USER and VDM_VM_PASSWORD" >&2; exit 1; }
# The password goes to VBoxManage in a file only this user reads (--passwordfile), removed on
# exit: never on a command line, where any process listing would show it.
pwf=$(mktemp); trap 'rm -f "$pwf"' EXIT; printf '%s' "$pass" > "$pwf"
vm=$1; out=$6
geo=$(MSYS_NO_PATHCONV=1 "$V" guestcontrol "$vm" run --exe /bin/bash --username "$user" --passwordfile "$(cygpath -w "$pwf")" --timeout 150000 --wait-stdout -- \
  -c "VDM_STATE=${VDM_STATE:-} VDM_SEEN='${VDM_SEEN:-}' bash /home/$user/lab/shots.sh $2 $3 $4 $5" 2>/dev/null | tail -1)
full="${out%.png}.full.png"
"$V" controlvm "$vm" screenshotpng "$(cygpath -w "$full")"
python - "$full" "$out" $geo <<'PY'
import sys
from PIL import Image
full, out, x, y, w, h = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7])
Image.open(full).crop((x, y, x + w, y + h)).save(out, optimize=True)
print(out, x, y, w, h)
PY
rm -f -- "$full"
