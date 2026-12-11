# kniic — Network Interface Instant Config

**kniic** is a small Windows command-line helper that lets you set a static IP address in seconds, without digging through *Control Panel → Network Connections → Adapter Properties → IPv4 settings*.

The best part: **when the script stops, it automatically switches the adapter back to DHCP.** No more forgetting a leftover static IP, plugging into a different network, and wondering why the internet isn't working.

---

## Why use it?

- **No deep menus.** Pick an adapter, type an IP, done.
- **Safe by default.** Static settings only live while the script is running. Quit (or press `Ctrl+C`) and the adapter returns to DHCP, DNS is reset, and the static default route is removed.
- **Sensible defaults.** Press Enter to accept `255.255.255.0` for the subnet mask, `x.x.x.1` for the gateway, `8.8.8.8` and `1.1.1.1` for DNS.
- **Multiple IPs on one adapter.** Add or remove secondary IP addresses on the fly.
- **Scriptable.** Pass values as command-line arguments to skip the prompts.

---

## Requirements

- Windows 10 / 11
- Python 3.8+
- [`psutil`](https://pypi.org/project/psutil/) (`pip install psutil`)
- PowerShell (included with Windows)
- **Run from an Administrator terminal** — changing IP settings requires admin rights.

---

## Installation

```bash
pip install psutil
```

Then download `kniic.py` and run it from an elevated Command Prompt, PowerShell, or Windows Terminal.

Optionally, build a standalone `.exe` with PyInstaller:

```bash
pip install pyinstaller
pyinstaller --onefile kniic.py
```

---

## Usage

### Interactive mode

```bash
python kniic.py
```

You will be asked, in order:

1. **Network interface** — choose from the detected adapters by number.
2. **Interface IP address**
3. **Subnet mask** — default `255.255.255.0`
4. **Gateway** — default is the first three octets of your IP plus `.1`
5. **Primary DNS** — default `8.8.8.8`
6. **Secondary DNS** — default `1.1.1.1`

Once applied, the main screen shows the active settings and these commands:

| Command  | What it does |
|----------|--------------|
| `ADD`    | Add another IP address (and subnet mask) to the same adapter |
| `REMOVE` | Remove an IP address you previously added with `ADD` |
| `QUIT`   | Revert to DHCP and exit (`EXIT` works too) |

### Command-line arguments

Any value you provide is used directly and its prompt is skipped.

| Flag | Description |
|------|-------------|
| `-i` | Interface IP address |
| `-n` | Subnet mask (dotted format, e.g. `255.255.255.0`) |
| `-g` | Gateway IP address |
| `-d1` | First DNS server |
| `-d2` | Second DNS server |
| `-V`, `--verbose` | Show the PowerShell commands being run and extra debug output |
| `-v` | Print version and exit |

Example:

```bash
python kniic.py -i 192.168.1.50 -n 255.255.255.0 -g 192.168.1.1 -d1 8.8.8.8 -d2 1.1.1.1
```

---

## What happens when you quit

On exit — whether you type `QUIT`, press `Ctrl+C`, or the script hits an error — kniic runs a cleanup that:

1. Re-enables DHCP on the selected adapter
2. Resets DNS servers to automatic
3. Removes the static default route (`0.0.0.0/0`)
4. Requests a fresh lease with `ipconfig /renew`

You then see `Switched back to DHCP mode` and your adapter is ready for whatever network you plug into next.

> **Tip:** Quit the script properly (`QUIT` or `Ctrl+C`) rather than force-closing the terminal window. Force-closing may kill the process before the DHCP cleanup runs.

---

## How it works

kniic is a thin wrapper around built-in Windows PowerShell networking cmdlets:

- `Set-NetIPInterface` — enable/disable DHCP
- `New-NetIPAddress` / `Remove-NetIPAddress` — set and remove IP addresses
- `Set-DnsClientServerAddress` — set or reset DNS
- `Remove-NetRoute` — clear the static default route
- `ipconfig /renew` — get a new DHCP lease

Adapters are discovered from `ipconfig` output.

---

## Notes and limitations

- **Windows only.** It relies on PowerShell networking cmdlets and `ipconfig`.
- **Administrator rights are required.** Without them the PowerShell commands will fail.
- **Adapter detection is name-based.** Only adapters whose names look like `Ethernet`, `Ethernet 2`, `WiFi`, or `WiFi-2` are listed, and the adapter must already have an IPv4 address. If your adapter has a custom name (for example `Wi-Fi`) and doesn't show up, rename it in *Network Connections* or adjust the patterns in `get_ip_addresses()`.
- **IPv4 only.**
- **Subnet masks must be in dotted format** (e.g. `255.255.255.0`), not CIDR numbers like `/24`.
- Only IPs added through the `ADD` command can be removed with `REMOVE`.

---

## Version

Current version: `1.0.0.7` (check with `python kniic.py -v`)