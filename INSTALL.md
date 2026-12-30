# Install PowerAcorn

Run the installer on the Linux computer that will monitor your UPS. You can use an SSH session from another computer. Once PowerAcorn is running, you’ll use a browser for setup.

[Upgrade PowerAcorn](#upgrade-poweracorn) · [Forgot your password?](#reset-the-dashboard-password) · [Troubleshooting](#troubleshooting) · [Move to another server](#moving-or-removing-poweracorn)

## Before you start

Use a 64-bit x86 or ARM Linux computer with systemd and a free HTTPS port (443). Check the [latest release](https://github.com/JustASquirrelinAround/PowerAcorn/releases) before installing.

| Linux distribution | Packages the installer looks for | NUT settings |
| --- | --- | --- |
| Debian, Ubuntu, Raspberry Pi OS, DietPi | `nut-server`, `nut-client` | `/etc/nut` |
| Fedora, RHEL, Rocky Linux, AlmaLinux | `nut`, `nut-client` | `/etc/ups` |
| Arch Linux | `nut` | `/etc/nut` |
| openSUSE Leap or Tumbleweed | `nut` | `/etc/ups` |

PowerAcorn installs missing NUT packages from your system’s repositories. You’ll need NUT 2.8 or newer. If NUT already protects this computer, back up its settings and leave its monitor running.

- On RHEL, Rocky Linux or AlmaLinux, check [EPEL and its prerequisites](https://docs.fedoraproject.org/en-US/epel/getting-started/) if NUT isn’t available. PowerAcorn won’t enable extra repositories.
- On Arch, finish any pending system update before installing.
- On openSUSE, the installer saves a copy of the sample settings and disables the sample UPS when it installs NUT for the first time. If you already installed NUT, check for a sample called `myups` before setting up USB.
- If the dashboard opens locally but another device can’t reach it, check that your firewall allows HTTPS from your home network. Leave SELinux enabled. The installer leaves your firewall rules and security policy alone.

Use a standard installation with a writable system directory. This installer doesn’t support immutable systems such as Silverblue and MicroOS.

[Installer checks](https://github.com/JustASquirrelinAround/PowerAcorn-Dev/actions/runs/51471688552) cover 64-bit x86 guests running Debian 13, Ubuntu 24.04, Fedora 43, Arch Linux, Rocky Linux 9, AlmaLinux 10, Leap 16.0 and Tumbleweed. RHEL uses the same package selection as Rocky Linux and AlmaLinux. Testing on a subscribed RHEL system and with SELinux enforcing is still open. Raspberry Pi OS and DietPi haven’t been tested on ARM.

## Install or update with one command

Run this command in a terminal on the server or over SSH. You’ll need Bash, curl, OpenSSL, awk, tar and gzip. Use your usual account with sudo or run it as root on systems such as DietPi.

```sh
curl -qfsS https://raw.githubusercontent.com/JustASquirrelinAround/PowerAcorn/main/install.sh | bash
```

The installer selects the right Linux download, checks the release signature and verifies the installer and archive before asking for administrator access. It uses the newest published beta until a stable release is available. After that it prefers stable releases. You don’t need a GitHub account, token, Python or jq.

On first install, choose a password for the dashboard and [connect your UPS](#connect-your-ups). For an existing installation, see [Upgrade PowerAcorn](#upgrade-poweracorn).

## Connect your UPS

1. On a phone or computer on the same network, open the HTTPS address shown in the terminal, such as `https://192.168.1.42/`. Your browser may show a warning because PowerAcorn creates its own certificate. If you don’t recognize the address, stop before signing in.
2. Sign in and open **UPS devices → Add a UPS**. For a new USB setup, connect the data cable, select the UPS, give it a name and review the driver. You can set up up to four supported USB units together. If NUT already monitors the UPS, choose **Remember these UPS devices**.
3. Check the charge and power source on **UPS monitor**. Choose your date and time formats during setup or later under **Settings → Preferences**.
4. Open **Shutdown → This server** to check native protection. If the computer has one power supply and no other computer controls the UPS, trace the power cable to the correct UPS before choosing **Turn on server protection**. Some UPS models cut power to every battery-backed outlet after the server shuts down. Make sure the other equipment can safely lose power. Check the monitor and boot settings in **Troubleshooting**.

To protect a NAS, router or another computer, follow [What happens during an outage?](README.md#what-happens-during-an-outage). For automatic startup, check the device’s **Turn on when power returns** setting.

## Add a device over SSH

Give the device a stable address on your network. You can usually reserve its address in your router’s settings. Keep the device awake while it needs to receive shutdown requests. For help enabling SSH, see [Synology](#synology-nas), [UniFi](#unifi-os-console), [Linux](#linux-computer), [Windows](#windows-10-or-11) or [Mac](#macos).

1. Open **Shutdown → Other devices → Add device**. Name the device, enter its private IP address (IPv4 or IPv6) and select the UPS it’s plugged into. You can find the IP address in the device’s network settings or your router’s list of connected devices. Leave **SSH** selected and choose a **Device guide** for your model or operating system.
2. **SSH connection** opens the guide above the login fields. Follow it to turn on SSH on the device, or collapse it if you’re ready to sign in. Keep SSH on your private network. Choose an account that can shut down the device.

   Check the address shown and the SSH port. Choose **Back** to change the address. Enter the device username and type its password twice. Both entries must match, including spaces. Select **Show passwords** to check what you typed. If you see **Passwords don’t match** in red, correct either entry. **Next** stays disabled until both entries match. PowerAcorn hides them again when you leave this step.
3. Select **Next** to start **Verify SSH login**. PowerAcorn checks the host key, signs in once and disconnects without running commands. If the login fails, select **Back** to correct the details or **Try again** after a connection problem.
4. Under **Shutdown command and timing**, check the command and choose when it should run. Choose **Add another shutdown condition** to use a second limit. For example, a NAS could shut down at 60% charge or 15 minutes of runtime remaining, whichever comes first while on battery. On Synology and macOS, leave **Use the saved SSH password for sudo** selected if sudo asks for your login password.
5. In **Review and save**, check the destination, command and timing. PowerAcorn signs in again to check permission without running the shutdown command. If it can’t confirm permission, go back to check the command or save with shutdown off. Select **Save device** to store the fingerprint and encrypted password. Automatic shutdown starts off.

Use **Test connection** to repeat that check after saving. **Preview** shows what would happen during an outage. Turn on **Automatic shutdown** when you’re ready. You can edit the timing later without entering the device password again.

### Review a saved device

If you see **Review shutdown timing** under a device, compare its threshold with the UPS settings shown there. PowerAcorn shows the suggested setting beside the device. Choose **Edit** to adjust the plan. For older entries, PowerAcorn shows the IP address it actually uses for SSH, even if you originally entered a host name for the list.

### Remove a device

To remove a device, choose **Edit → Remove this device** and confirm with **Remove device**. This turns off automatic shutdown and deletes the password and old SSH keys from PowerAcorn unless another device shares that login. Event history stays available. Remove old public keys from the device itself if needed.

### Leave time for devices to shut down

If your NAS depends on a router or switch, select **This device provides the network** on the router or switch. Schedule it later than the NAS. If a single reading crosses both devices’ limits, PowerAcorn gives the other devices on that UPS a two-second head start. That alone may be too short for a slow SSH login.

### How much time is left?

If your NAS starts shutting down at 15 minutes remaining and the UPS reports low battery at 5 minutes, the apparent gap is 10 minutes. That assumes a steady load. A sudden increase in load can take the UPS past both limits in one reading. A separate low charge limit can also come first.

Time how long the device takes to turn off during a planned test. Allow for SSH login, the slowest device and a margin for changes in load. Start earlier if the estimate drops quickly.

Check **UPS devices → Edit → Supported features → Shutdown timing**. A charge warning can differ from the UPS’s low-battery limit. Runtime estimates can fall several minutes in seconds under heavy load. PowerAcorn suggests limits for new devices and keeps existing choices when you upgrade.

PowerAcorn compares the charge trigger with the higher of the UPS charge warning and low charge limit. A gap below 5 percentage points shows in red. A gap of 5 to under 10 points shows in amber. For example, if the higher value is 35%, a 40% trigger shows amber and 45% clears the charge warning. A runtime trigger less than five minutes above the low runtime can still show a separate warning.

### When the outlets turn off

NUT shuts down this server independently. The UPS may then turn off its outlets. The delays shown are what the driver reports. Actual timing depends on the hardware. PowerAcorn leaves these settings alone. Give devices time to finish before the server shuts down. NUT’s forced shutdown signal (FSD) won’t trigger an SSH shutdown.

The time between an SSH request and the outlets switching off includes the time until low battery, any wait in NUT, the server’s own shutdown and any delay the UPS actually applies. Some CyberPower USB models round down to whole minutes. A reported 20 seconds can leave no extra time. Allow enough time for the remote device to finish before low battery.

### Automatic power recovery

If power comes back after your NAS shuts down but before the UPS cuts power, the NAS may stay off. Its automatic startup setting needs a real interruption at the outlet.

**Automatic power recovery is off by default.** It can shut down the PowerAcorn server and interrupt power to everything on the UPS. Leave it off unless you’ve verified that the UPS cycles its output even when utility power is already back, the server starts again and every connected device can safely lose power.

#### Before you turn it on

1. Open **Shutdown → This server**. The switch appears when PowerAcorn detects a single managed USB UPS with active native protection and NUT reports support for `shutdown.return`. That command alone can’t guarantee a restart.
2. On utility power, turn on **Automatic power recovery**. Choose how long to wait after power returns. Under **Advanced timing**, allow enough time for the slowest device to shut down. Confirm the equipment checks and enter your administrator password.
3. Both waits default to five minutes and can be set from 1 to 60 minutes. They overlap. If the last device accepts its shutdown command at 7:00 and utility power returns at 7:02, the earliest request with the defaults is 7:07. A reading gap or another outage restarts the wait for stable power.
4. Check **UPS monitor** for the scheduled time. Turn the switch off to cancel before PowerAcorn hands the request to NUT. Native low-battery shutdown always takes priority.

#### What can stop recovery?

Every enabled SSH device on this UPS must accept its automatic shutdown command. An accepted command doesn’t prove the device finished shutting down. If a device misses its trigger or the result is uncertain, check the devices locally. **Test shutdown** never starts recovery.

PowerAcorn asks NUT once. Check **History → Events** for the result. Under **Alerts → Email rules**, select **Power recovery scheduled** and **Power recovery needs attention** for email. If the router is off, email may not get through. See [how recovery works](https://github.com/JustASquirrelinAround/PowerAcorn-Dev/blob/build-46/docs/NATIVE-PROTECTION.md#automatic-power-recovery).

### If the device already monitors the UPS

Select **NUT – Device shuts itself down** under **Connection method**. The device uses Network UPS Tools (NUT) to decide when to shut down. Saving here only records which UPS powers it. Check the shutdown settings on the device itself. If it needs UPS readings from this server, open **NUT sharing** after saving and follow the instructions.

## Set up SSH on a NAS, router or Linux computer

Choose the matching **Device guide** when you [add a device](#add-a-device-over-ssh). The commands below are the presets you’ll see in PowerAcorn. Running one yourself can turn the device off immediately.

### Synology NAS

1. Sign in to DSM. Open **Control Panel → Terminal & SNMP → Terminal**.
2. Select **Enable SSH service**, note the port and choose **Apply**.
3. In PowerAcorn, select **Synology NAS · DSM**. Enter the port and the login for a DSM account in the administrators group.

Check that your DSM version supports `synopoweroff`. The preset is `sudo -S /usr/syno/sbin/synopoweroff`. Leave **Use the saved SSH password for sudo** on if the NAS asks for the same password to shut down.

### UniFi OS console

1. Sign in to UniFi OS on the console, such as a Dream Machine. Turn on SSH in the console settings. The Network app has separate SSH settings for switches and access points.
2. Set a console SSH password. In PowerAcorn, choose **Ubiquiti UniFi OS console** and enter `root` with that password. Your UniFi cloud login won’t work here.
3. Check that your version of UniFi OS supports `/sbin/poweroff`. If this console is your router, select **This device provides the network** and schedule it to shut down last.

### Linux computer

1. Turn on **Secure Shell (SSH)** or **Remote Login**. If there’s no switch, install and start OpenSSH Server using your distribution’s instructions.
2. Choose **Linux** in PowerAcorn and use an account with permission to shut down the computer.
3. On a systemd computer, check that `systemctl` is in `/usr/bin`. The preset `sudo -n /usr/bin/systemctl poweroff` requires permission to run that command without a password. If sudo needs your login password, choose **Use the saved SSH password for sudo**. Check the alternative shutdown command if your system uses `/usr/sbin/shutdown`.

## Protect a Windows PC or Mac

PowerAcorn runs on Linux. The computer you want to protect needs an SSH server. Give it a stable private address, for example with a DHCP reservation on your router. Keep it awake when you need it to receive shutdown requests.

Open **Shutdown → Other devices → Add device**, leave **SSH** selected and choose a **Device guide**.

### Windows 10 or 11

Select **Windows · OpenSSH**. Search Settings for **Optional features** and install **OpenSSH Server**. In Services, set **OpenSSH SSH Server** to Automatic and start it. Allow inbound SSH in Windows Defender Firewall on your private network only.

Use a local account with the **Shut down the system** right. Enter its account name and password. A Windows Hello PIN won’t work.

New setups use `shutdown.exe /s /f /t 0`. Windows starts shutdown immediately and forces applications to close. **Unsaved work can be lost.** This keeps an unattended PC from waiting for someone to respond to a prompt as the battery runs down. Clear **Force apps to close** if you prefer to let applications delay shutdown. Existing commands stay as saved. To update an older Windows preset, open **Edit → Shutdown command and timing** and select **Force apps to close**.

### macOS

Turn on **System Settings → General → Sharing → Remote Login**. Allow the account you plan to use. Enter its short name and login password.

The preset uses `sudo -S /sbin/shutdown -h now`. Leave **Use the saved SSH password for sudo** checked if sudo asks for that password. The account needs permission to run the command.

### After setup

Follow the [SSH setup steps](#add-a-device-over-ssh) to verify the login, choose a threshold and review permissions before saving. The check asks Windows about shutdown privileges or macOS about sudo permissions. It leaves the computer running. Turn on **Automatic shutdown** when you’re ready.

For automatic startup after a power cut, check the PC’s BIOS or UEFI power settings or the Mac’s Energy settings. A normal shutdown with uninterrupted outlet power may still need a manual restart. FileVault can require someone at the Mac to unlock it.

## Check devices after an outage

Open **History → Outages → Shutdown timing**. **Send attempt** shows when PowerAcorn tried to send the command. **Result recorded** shows when it learned the outcome. If readings were continuous and the UPS reported low battery, you can compare both times with that signal. Older records may have only a result.

Compare **History → Shutdowns** with **Events**. For new automatic attempts, the log shows when PowerAcorn first saw the condition, what the UPS reported and when it tried to send the command. A successful reply confirms the command returned successfully. Check the device itself to confirm it powered off.

**Readings** saves extra samples every five seconds on battery and every 15 seconds for five minutes after power returns. If the server restarts, **Outages** can show when PowerAcorn saw utility power again. A gap in readings leaves the duration unknown.

### Is the device back online?

Sign in, select a UPS on **UPS monitor** and look under **Protected devices**. Each SSH device with automatic shutdown enabled shows its threshold, network status and last reply. **History** records when devices stop responding and come back.

PowerAcorn pings every 30 seconds on utility power and every 10 seconds on battery, for five minutes after power returns and briefly after a shutdown request. If the device blocks ping, PowerAcorn occasionally checks its SSH port without signing in. That can appear in the device’s logs. On steady power these checks can be up to 15 minutes apart. On battery they pause until PowerAcorn sends that device’s shutdown request. They resume when utility power returns, even if the threshold was never reached.

Only **Online** and **Back online** count toward the reachable total. After 45 seconds, **Last seen** tells you how old a successful reply is while the next port check waits. **Unknown** means there’s no reliable current result. Three completed checks without a reply mean **Unreachable**. A skipped check never counts as a failure. Check the router or firewall before assuming a device is off. A network reply doesn’t guarantee that file shares or other services are ready.

For email, open **Alerts**, set up or edit email alerts and expand **Email rules**. Select **Utility power restored** to get an email when PowerAcorn sees power return, even after the server restarts during a recorded outage. You can ask for one reminder if devices are still unreachable after power returns (5 minutes by default, adjustable from 1 to 120) and a separate message when all protected devices on that UPS respond.

## Test a device shutdown

**This can turn the device off immediately.** Save your work and make sure you can power it back on. If you test a router or switch, you may lose access to PowerAcorn and other devices. Be on site for that test.

1. Wait for the local UPS to be on utility power with current readings. Voltage correction (BOOST or TRIM) and battery warnings block a test. Charging is fine. Under **Shutdown → Other devices**, choose **Test shutdown…** on the device you want to turn off. You can leave **Automatic shutdown** off.
2. Check the SSH account, address, port and command. Enter your PowerAcorn administrator password and select **Shut down now**.
3. Check the device itself. **Shutdown command accepted** means SSH reported success. If the connection drops, the device may already be shutting down. Check it before requesting another test.

PowerAcorn tries once and leaves the automatic settings alone. Find the result in **History → Shutdowns** under **Manual test**. If you only want to check the login and permissions, use **Test connection**.

## Upgrade PowerAcorn

PowerAcorn checks GitHub once a day. When a newer version is available, sign in and select **Update available** below the version number to read the release notes and copy the command. On a phone, scroll to the bottom of the page. Under **Settings → About** you can turn daily checks off or select **Check for updates** at any time. Nothing installs automatically.

Starting with Build 41, **Include beta versions** controls daily checks, manual checks and `poweracorn -up` for everyone on this server. It starts on during the beta. Turn it off to wait for a stable release. PowerAcorn keeps your current version until a newer eligible release is available.

When you upgrade to 1.0.0 or a later stable version for the first time, beta updates turn off. To keep testing early releases, turn **Include beta versions** back on in **Settings → About**. Later updates keep that choice. You can leave daily checks off and still check manually.

### Back up your settings

Wait for stable utility power. Download a backup in **Settings → Backup and restore** and save the NUT configuration separately. Finish any interrupted UPS setup before upgrading.

**Enabled shutdown switches stay on during upgrades.** To prevent automatic shutdowns during testing, turn those switches off under **Shutdown → Other devices** first.

The settings file includes UPS names, battery service dates, linked devices and shutdown thresholds. It leaves out passwords, API tokens, email server settings and event history. Keep it private. It can identify equipment on your network.

### Restore a settings backup

1. If you’re moving to a new server, connect the UPS and finish setup first.
2. Open **Settings → Backup and restore → Restore from a backup**. Choose the settings file you downloaded.
3. Match each saved UPS to the one it belongs to now. Review the proposed changes, enter the dashboard administrator password and select **Restore operations settings**.
4. Check the UPS assignments, device logins and shutdown switches. On a new server, enter the device passwords again. Test each connection before relying on it during an outage.

### Run the update

Run this on the PowerAcorn server while utility power is stable.

```sh
sudo poweracorn -up
```

If you're signed in as root, run `poweracorn -up`. The updater pauses if any UPS is on battery or it can't confirm fresh online readings for every UPS. Check the monitor and try again when power and readings are back.

### What the updater saves

Before replacing the program, the updater saves a root-only copy of PowerAcorn configuration and credentials to `/var/backups/poweracorn-config.tar`. Each update replaces that copy. Keep it private. It excludes NUT configuration and the live databases, so keep separate backups. PowerAcorn services restart briefly. Native NUT protection stays running.

After the update, check the version under **Settings → About**, then confirm readings, server protection and device switches.

## Reset the dashboard password

Open a terminal on the PowerAcorn server, either locally or over SSH. Leave the PowerAcorn web service running. Run this command with a Linux administrator account.

```sh
sudo poweracorn reset-password
```

If you’re already root, use `poweracorn reset-password`. Type the new password twice. The terminal hides what you type. The reset signs out all browsers. Sign back in with the new password. Your UPS settings and saved device logins stay in place.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| The installer can’t reach GitHub | Check the server’s internet connection. If GitHub is limiting downloads, wait and try again or use the [manual download](#get-the-installer). |
| The page won’t open | Use the printed HTTPS address. Check that the server is reachable and its firewall allows TCP port 443 from your network. |
| Setup stopped partway through | Open **UPS devices → Add a UPS → Review recovery**. Keep the USB cables connected while you review the change. |
| I’m monitoring more than one UPS | Follow the server’s power cord to its UPS. Check that it matches the power source in **Shutdown → This server**. Selecting another UPS on the monitor doesn’t change server protection. |
| USB setup reports a permissions error | Open **Fix USB permissions**. Reconnect only the USB data cable. Leave the power cables in place. |
| The UPS is online but server protection is off | Open **Shutdown → This server**. Reading the UPS and configuring native shutdown are separate steps. |
| A shutdown result is uncertain | Check the device directly. PowerAcorn won’t repeat a command that may have reached the device during the same outage. |
| An upgrade stopped | Save any backup path the installer prints. Check the rollback message and service status before retrying. Leave the installed generation record in place. |

For a support request, open **Troubleshooting → Download diagnostics summary**. Review the file for identifying information before sharing it.

### Check an SSH connection

Use **Test connection** on the saved device. If login fails, check the IP address, SSH port and device account. If the host key changed, confirm the fingerprint directly on the device before trusting the new key.

If login works but the command check fails, check the command path and the account’s shutdown permissions. On Linux, a command that starts with `sudo -n` fails when sudo asks for a password. If the device accepts the SSH password for sudo, enable **Use the saved SSH password for sudo** and test the connection again.

**Shutdown command accepted** means the remote command returned successfully. Check the device itself to see whether it finished powering off. Losing a network connection can look the same as a shutdown.

## Moving or removing PowerAcorn

Save a copy of your current PowerAcorn settings before restoring a backup. Save your NUT configuration separately. On a new server, set up NUT first. Open **Settings → Backup and restore** and match the old UPS records to the new ones. Local names and inventory take priority. The backup excludes passwords, SMTP settings, API tokens and history. Restored devices start with automatic shutdown off. Check each connection before enabling it.

To uninstall, turn off remote shutdown switches and finish any pending setup or recovery. Run `sudo /usr/bin/poweracorn uninstall --confirm` on the server. Omit `sudo` if you’re already root. This removes the PowerAcorn services and program. NUT and native server protection stay in place. The host keeps saved data and credentials, so reinstalling can reactivate any switches you left on.

## Optional download checks and manual installation

The [one-line command](#install-or-update-with-one-command) runs [install.sh](install.sh) directly from this repository. To review it first, save the script and open it in a text editor before running `bash install.sh`. You can also check the downloads without installing anything.

```sh
curl -qfsS https://raw.githubusercontent.com/JustASquirrelinAround/PowerAcorn/main/install.sh | bash -s -- --verify-only
```

For a manual installation, follow the steps below.

## Get the installer

Open [PowerAcorn releases](https://github.com/JustASquirrelinAround/PowerAcorn/releases) and expand **Assets** for the version you want. On the Linux computer, run `uname -m` to choose the right download.

| Result | Download |
| --- | --- |
| `x86_64` or `amd64` | `poweracorn-linux-amd64.tar.gz` |
| `aarch64` or `arm64` | `poweracorn-linux-arm64.tar.gz` |

Save the archive, `install-bundle.sh`, `poweracorn-preview.pem`, `SHA256SUMS` and `SHA256SUMS.sig` in the same empty folder. If you downloaded them on another computer, copy all five files to the server. Leave the archive compressed. GitHub’s **Source code** links contain this documentation.

## Verify and install

Open a terminal in the download folder. Check the fingerprint of the release signing key.

```sh
openssl pkey -pubin -in poweracorn-preview.pem -outform DER | sha256sum
```

The current signing key fingerprint is `868e9811e710b4439ba059f3edc80a8186803afe836869bce68797a65274c8e3`. Confirm it with a trusted copy or the maintainer. Stop if it differs.

Run these checks together. They verify the signed list of downloads, the installer and the archive for this computer.

```sh
case "$(uname -m)" in
  x86_64|amd64) archive=poweracorn-linux-amd64.tar.gz ;;
  aarch64|arm64) archive=poweracorn-linux-arm64.tar.gz ;;
  *) echo 'Unsupported architecture' >&2; false ;;
esac &&
openssl dgst -sha256 -verify poweracorn-preview.pem -signature SHA256SUMS.sig SHA256SUMS &&
  test -f install-bundle.sh && test -f "$archive" &&
  sha256sum --check --strict --ignore-missing SHA256SUMS &&
  bash install-bundle.sh --verify-only
```

Check that the installer and your archive both show `OK`, the build matches the release and the last line says `Verified` followed by your archive’s name. If any check fails, stop and download the files again from the same release.

Run the installer as root or with an account that can use sudo. It asks for elevated access when needed.

```sh
bash install-bundle.sh
```

On your first install, choose an administrator password, then [connect your UPS](#connect-your-ups).

## Verify build provenance

Starting with Build 32, you can check which source revision GitHub Actions used to build a download. This is optional. The installer still verifies PowerAcorn’s own signature on every installation and update.

Download the archive and use a current [GitHub CLI](https://cli.github.com/) signed in to GitHub. Run this from the download folder, changing `amd64` to `arm64` for ARM.

```sh
gh attestation verify poweracorn-linux-amd64.tar.gz --repo JustASquirrelinAround/PowerAcorn-Dev
```

Check that the workflow is `.github/workflows/provenance.yml` and the source revision matches the **application source** link in the release notes. To require a specific commit, add `--source-digest` followed by its full hash. The GitHub release tag here points to documentation. The application is built in PowerAcorn-Dev.

### What's in the download

Open **Settings → About → Software components** to search the installed build by name, version or license. The list works offline. **System information** shows the Linux distribution, kernel and any NUT driver versions reported by your UPS devices.

For a machine-readable list, choose **Release files and verification → Download SBOM** or download `poweracorn.cdx.json` from the same release. The CycloneDX file covers the Go runtime, linked modules, SQLite and the packages shipped with the dashboard. Linux and NUT are installed separately.

To check the file, save it alongside `SHA256SUMS`, `SHA256SUMS.sig` and the fingerprint-checked public key from [Verify and install](#verify-and-install). Look for `poweracorn.cdx.json: OK`.

```sh
test -f poweracorn.cdx.json &&
  openssl dgst -sha256 -verify poweracorn-preview.pem -signature SHA256SUMS.sig SHA256SUMS &&
  sha256sum --check --strict --ignore-missing SHA256SUMS
```
