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

If the device goes to sleep, it may miss a shutdown request. Turn off automatic sleep if you need it to respond during an outage.

1. In **Shutdown → Other devices**, choose **Add device**. Enter a name and the device’s IP address. You can find it in your router’s list of connected devices.
2. Pick the UPS the device plugs into. Leave **SSH** selected and choose your device guide.
3. At **SSH connection**, follow the guide to turn on SSH. Use the steps for [Synology](#synology-nas), [UniFi](#unifi-os-console), [Linux](#linux-computer), [Windows](#windows-10-or-11) or [Mac](#macos).
4. Check the port number. Enter the device username and its password twice. Select **Next** to check the login.
5. Review the shutdown command and choose when it should run. On the last screen, check the device and choose **Save device**. PowerAcorn checks permission without turning anything off.
6. Select **Preview** to check your plan. When you’re ready, turn on **Automatic shutdown** and confirm your PowerAcorn administrator password.

You can use **Test connection** at any time to check the login and permissions without shutting down the device.

<details>
<summary>Technical details</summary>

Use a private IPv4 or IPv6 address. A DHCP reservation on the router keeps it from changing. Choose **Back** to correct the address in the first step. Keep SSH on your private network.

Both password entries must match, including spaces. Use **Show passwords** to check them. **Next** stays disabled until they match. PowerAcorn hides the entries again when you leave this step.

**Verify SSH login** checks the host key, signs in once and disconnects without running commands. If login fails, select **Back** to correct the details or **Try again** after a connection problem.

In **Review and save**, PowerAcorn signs in again to check shutdown permission. If the check fails, correct the command or save with shutdown off. Saving stores the host fingerprint and encrypted password. Automatic shutdown starts off. You can edit timing later without entering the device password again.

</details>

### Review a saved device

If you see **Review shutdown timing**, compare the device’s setting with the UPS warning. Choose **Edit** to give the device more time.

<details>
<summary>Technical details</summary>

The review shows the IP address PowerAcorn uses for SSH, even if the device list uses a host name.

</details>

### Remove a device

To remove a device, choose **Edit → Remove this device** and confirm with **Remove device**. This turns off automatic shutdown and deletes the password and old SSH keys from PowerAcorn unless another device shares that login. Event history stays available. Remove old public keys from the device itself if needed.

### Leave time for devices to shut down

If your NAS needs the router or switch to receive its shutdown command, shut the NAS down first. In the router’s or switch’s settings in PowerAcorn, select **This device provides the network** and choose a later shutdown time.

For example, you could start the NAS shutdown at 15 minutes remaining and the router at 10 minutes. A sudden increase in load can take the battery estimate past both limits at once. If that happens, start the NAS shutdown earlier.

<details>
<summary>Technical details</summary>

If one reading crosses both limits, PowerAcorn gives the other devices on the same UPS a two-second head start before contacting the network device. That may be too short for a slow SSH login. The order of the requests doesn’t guarantee that a device has finished shutting down.

</details>

### How much time is left?

Open **UPS devices → Edit → Supported features → Shutdown timing** to see when your UPS reports low battery. If the NAS starts shutting down at 15 minutes remaining and the UPS reports low battery at 5 minutes, you have about 10 minutes at a steady load.

Time a planned shutdown and leave extra time for the slowest device.

Look for **Low battery charge** under **Shutdown timing**. If it shows a percentage, choose **Add another shutdown condition** when editing the device and set a charge limit above that percentage. **Charge warning** is a separate alert and can come earlier.

For example, if **Low battery charge** is 35%, you could have the NAS shut down at 60% charge or 15 minutes remaining. PowerAcorn acts when either limit is reached on battery.

<details>
<summary>Technical details</summary>

The charge warning can differ from the low charge limit. PowerAcorn compares the charge trigger with the higher of the UPS charge warning and low charge limit. A gap below 5 percentage points shows in red. A gap of 5 to under 10 points shows in amber. For example, if the higher value is 35%, a 40% trigger shows amber and 45% clears the charge warning. A runtime trigger less than five minutes above the low runtime can still show a separate warning.

</details>

### When the outlets turn off

Network UPS Tools (NUT) protects the Linux server separately. After the server shuts down, the UPS may switch off every battery-backed outlet.

Give the other devices enough time to finish before the UPS reports low battery. Some CyberPower models round the outlet delay down to whole minutes, so a displayed 20 seconds could mean no extra time.

<details>
<summary>Technical details</summary>

The time between an SSH request and the outlets switching off includes the time until low battery, any wait in NUT, the server’s own shutdown and the delay the UPS applies. PowerAcorn leaves the UPS delay settings alone. NUT’s forced shutdown signal (FSD) won’t trigger an SSH shutdown.

</details>

### Automatic power recovery

Whether your devices restart depends on what happened at the UPS outlets.

- **The UPS switched its outlets off.** When the battery runs low, Network UPS Tools (NUT) can shut down the server. Some UPS models then switch off their outlets. If the outlets come back on when utility power returns, devices set to start when power returns will restart on their own.
- **The outlets stayed on.** Power can return after your devices shut down but before the UPS switches off its outlets. A device waiting for power to return never sees an interruption, so it stays off. You can turn it back on by hand or use automatic power recovery on a supported UPS.

On each device, look for **Turn on when power returns** or **Restore on AC power loss**. If that setting is missing or turned off, you may need to restart the device by hand even if the outlets come back on.

#### Does my UPS support it?

Look under **Shutdown → This server**. PowerAcorn offers the **Automatic power recovery** switch when it can confirm all three conditions.

- PowerAcorn manages one UPS connected to this server by USB.
- Server protection is on and NUT is monitoring that same UPS.
- The UPS reports that it supports switching its outlets off and back on.

If the switch is missing, check the UPS connection and server protection. Until PowerAcorn can confirm support, plan to turn devices back on by hand if the outlets stay on. If you’ve already enabled recovery and it becomes unavailable, the switch stays visible so you can turn it off.

#### Before you turn it on

**Automatic power recovery is off by default.** It asks NUT to shut down the PowerAcorn server and can cut power to everything plugged into the UPS. Some UPS models skip the restart or leave the outlets off when utility power is already back. Leave recovery off until you’ve checked all three points.

- The UPS switches its outlets off and back on even when utility power is already back.
- The PowerAcorn server starts again on its own.
- Every device plugged into the UPS can safely lose power.

#### When will recovery start?

Open **Shutdown → This server** while the power is on. Select the **Automatic power recovery** switch to set the two timers.

- **Wait after utility power returns** starts when the power comes back. If it goes out again, this timer starts over.
- **Time for devices to shut down** starts when the last device accepts its shutdown command. You’ll find it under **Advanced timing**. Allow enough time for your slowest device.

Each timer is set to five minutes by default. They can run at the same time. PowerAcorn waits until both have finished.

For example, the last device accepts its command at 7:00 and power returns at 7:02. The device timer ends at 7:05 and the power timer ends at 7:07. The earliest PowerAcorn can ask NUT to start recovery is **7:07**.

Confirm the equipment checks, enter your administrator password and select **Turn on recovery**. You can cancel from **Shutdown → This server** until PowerAcorn sends the request to NUT.

<details>
<summary>Technical details</summary>

The switch requires a single managed USB UPS with active native protection and support for `shutdown.return`. PowerAcorn checks what NUT reports without issuing the command. The command list alone can’t guarantee a restart. Each timer accepts 1 to 60 minutes. A gap in readings also restarts the stable power timer. **UPS monitor** shows the scheduled time.

</details>

#### What can stop recovery?

Every device set to shut down over SSH on this UPS must accept its automatic shutdown command. If a device missed its limit or the result is uncertain, check it in person. A successful reply alone can’t tell you whether the device finished shutting down.

**Test shutdown** never starts recovery. If the battery runs low, NUT can still shut down this server immediately.

Look in **History → Events** for the result. To get email updates, open **Alerts → Email rules** and select **Power recovery scheduled** and **Power recovery needs attention**. If your router is off, the email may never reach you.

<details>
<summary>Technical details</summary>

PowerAcorn asks NUT once and never retries the handoff. See [how recovery works](https://github.com/JustASquirrelinAround/PowerAcorn-Dev/blob/build-46/docs/NATIVE-PROTECTION.md#automatic-power-recovery).

</details>

### If the device already monitors the UPS

Select **NUT – Device shuts itself down** under **Connection method**. The device uses Network UPS Tools (NUT) to decide when to shut down. Saving here only records which UPS powers it. Check the shutdown settings on the device itself. If it needs UPS readings from this server, open **NUT sharing** after saving and follow the instructions.

## Set up SSH on a NAS, router or Linux computer

Choose the matching **Device guide** when you [add a device](#add-a-device-over-ssh). The commands below are the presets you’ll see in PowerAcorn. Running one yourself can turn the device off immediately.

### Synology NAS

1. Sign in to DSM and open **Control Panel → Terminal & SNMP → Terminal**.
2. Select **Enable SSH service**, note the port number and choose **Apply**.
3. In PowerAcorn, choose **Synology NAS · DSM**. Enter the port and a DSM administrator’s login.
4. Leave **Use the saved SSH password for sudo** on if the NAS asks for that password to shut down.

<details>
<summary>Technical details</summary>

Check that your DSM version supports `synopoweroff`. The preset is `sudo -S /usr/syno/sbin/synopoweroff`. Leave **Use the saved SSH password for sudo** on if the NAS asks for the same password to shut down.

</details>

### UniFi OS console

1. Sign in to UniFi OS on the console, such as a Dream Machine. Turn on SSH in the console settings. The Network app has separate SSH settings for switches and access points.
2. Set a console SSH password. In PowerAcorn, choose **Ubiquiti UniFi OS console**. Use `root` and the console SSH password. Your UniFi cloud login won’t work here.
3. If the console is your router, select **This device provides the network**. Schedule it to shut down last.

<details>
<summary>Technical details</summary>

Check that your version of UniFi OS supports the preset `/sbin/poweroff`.

</details>

### Linux computer

1. Turn on **Secure Shell (SSH)** or **Remote Login** on the computer. If there’s no switch, install and start OpenSSH Server using your Linux distribution’s instructions.
2. In PowerAcorn, choose **Linux**. Enter the login for an account that can shut down the computer.
3. If the computer asks for your login password when you run administrator commands, select **Use the saved SSH password for sudo**. Then use **Test connection** to check permissions.

<details>
<summary>Technical details</summary>

On a systemd computer, check that `systemctl` is in `/usr/bin`. The preset `sudo -n /usr/bin/systemctl poweroff` requires permission to run that command without a password. If sudo needs your login password, choose **Use the saved SSH password for sudo**. Check the alternative shutdown command if your system uses `/usr/sbin/shutdown`.

</details>

## Protect a Windows PC or Mac

PowerAcorn runs on Linux. The computer you want to protect needs an SSH server. Give it a stable private address, for example with a DHCP reservation on your router. Keep it awake when you need it to receive shutdown requests.

Open **Shutdown → Other devices → Add device**, leave **SSH** selected and choose a **Device guide**.

### Windows 10 or 11

1. Search Windows Settings for **Optional features** and install **OpenSSH Server**.
2. Open **Services**. Set **OpenSSH SSH Server** to **Automatic** and start it. Allow SSH through Windows Defender Firewall on your private network only.
3. In PowerAcorn, select **Windows · OpenSSH**. Enter a local account name and password. A Windows Hello PIN won’t work. The account needs permission to shut down Windows.
4. Decide whether to leave **Force apps to close** on. With the default setting, **unsaved work can be lost**. If you turn it off, an app with unsaved work could prevent shutdown.

<details>
<summary>Technical details</summary>

The account needs the **Shut down the system** right. New setups use `shutdown.exe /s /f /t 0`. Existing commands stay as saved. To change an older Windows preset, open **Edit → Shutdown command and timing** and select **Force apps to close**.

</details>

### macOS

1. Open **System Settings → General → Sharing → Remote Login** and turn it on.
2. Allow access for an account that can shut down the Mac.
3. In PowerAcorn, choose the Mac guide. Enter the account’s short name and login password. Leave **Use the saved SSH password for sudo** on if the Mac asks for that password to shut down.

<details>
<summary>Technical details</summary>

The macOS preset uses `sudo -S /sbin/shutdown -h now`. The account must be allowed to run the command.

</details>

### After setup

Follow the [SSH setup steps](#add-a-device-over-ssh) to verify the login, choose a threshold and review permissions before saving. The check asks Windows about shutdown privileges or macOS about sudo permissions. It leaves the computer running. Turn on **Automatic shutdown** when you’re ready.

For automatic startup after a power cut, check the PC’s BIOS or UEFI power settings or the Mac’s Energy settings. A normal shutdown with uninterrupted outlet power may still need a manual restart. FileVault can require someone at the Mac to unlock it.

## Check devices after an outage

Open **History → Outages → Shutdown timing**. Compare each **Send attempt** with the time the UPS reported low battery. **Result recorded** shows when PowerAcorn heard back.

**Accepted** means the device reported that the command ran successfully. Check the device itself to confirm that it finished shutting down. If it lost power too soon, move its shutdown earlier.

<details>
<summary>Technical details</summary>

Compare **History → Shutdowns** with **Events**. For new automatic attempts, the log shows when PowerAcorn first saw the condition, what the UPS reported and when it tried to send the command. A successful reply confirms the command returned successfully. Check the device itself to confirm it powered off.

**Readings** saves extra samples every five seconds on battery and every 15 seconds for five minutes after power returns. If the server restarts, **Outages** can show when PowerAcorn saw utility power again. A gap in readings leaves the duration unknown.

</details>

### Is the device back online?

Sign in, select the UPS on **UPS monitor** and look under **Protected devices**.

- **Online** or **Back online** means the device answered. It may still be starting services such as file sharing.
- **Last seen** shows the last successful check. **Unknown** means PowerAcorn can’t confirm the current status.
- **Unreachable** means the device hasn’t answered. Check the router, network cable and firewall before assuming it’s off.

For an email when the power comes back, open **Alerts → Email rules** and select **Utility power restored**. You can also ask for a reminder if any devices stay unreachable.

<details>
<summary>Technical details</summary>

PowerAcorn pings every 30 seconds on utility power and every 10 seconds on battery, for five minutes after power returns and briefly after a shutdown request. If the device blocks ping, PowerAcorn occasionally checks its SSH port without signing in. That can appear in the device’s logs. On steady power these checks can be up to 15 minutes apart. On battery they pause until PowerAcorn sends that device’s shutdown request. They resume when utility power returns, even if the threshold was never reached.

Only **Online** and **Back online** count toward the reachable total. After 45 seconds, **Last seen** tells you how old a successful reply is while the next port check waits. **Unknown** means there’s no reliable current result. Three completed checks without a reply mean **Unreachable**. A skipped check never counts as a failure. Check the router or firewall before assuming a device is off. A network reply doesn’t guarantee that file shares or other services are ready.

For email, open **Alerts**, set up or edit email alerts and expand **Email rules**. Select **Utility power restored** to get an email when PowerAcorn sees power return, even after the server restarts during a recorded outage. You can ask for one reminder if devices are still unreachable after power returns (5 minutes by default, adjustable from 1 to 120) and a separate message when all protected devices on that UPS respond.

</details>

## Test a device shutdown

**This can turn the device off immediately.** Save your work and make sure you can power it back on. If you test a router or switch, you may lose access to PowerAcorn and other devices. Be on site for that test.

1. Wait until the UPS shows fresh readings, steady utility power and no battery warnings. It can still be charging. Under **Shutdown → Other devices**, choose **Test shutdown…** on the device you want to turn off. You can leave **Automatic shutdown** off.
2. Check the SSH account, address, port and command. Enter your PowerAcorn administrator password and select **Shut down now**.
3. Check the device itself. **Shutdown command accepted** means SSH reported success. If the connection drops, the device may already be shutting down. Check it before requesting another test.

PowerAcorn tries once and leaves the automatic settings alone. Find the result in **History → Shutdowns** under **Manual test**. If you only want to check the login and permissions, use **Test connection**.

After the test, turn the device back on yourself. **Test shutdown** never starts automatic power recovery.

<details>
<summary>Technical details</summary>

NUT reports voltage correction as BOOST or TRIM. Either status blocks the test until the voltage settles.

</details>

## Upgrade PowerAcorn

PowerAcorn checks GitHub once a day. Nothing installs automatically. Select **Update available** below the version number to see what changed. You can also open **Settings → About → Check for updates**.

To wait for a stable release, turn off **Include beta versions** under **Settings → About**. PowerAcorn turns this setting off the first time you install a stable update. You can turn it back on at any time.

<details>
<summary>Technical details</summary>

Starting with Build 41, **Include beta versions** controls daily checks, manual checks and `poweracorn -up` for everyone on this server. It starts on during the beta. Turn it off to wait for a stable release. PowerAcorn keeps your current version until a newer eligible release is available.

When you upgrade to 1.0.0 or a later stable version for the first time, beta updates turn off. To keep testing early releases, turn **Include beta versions** back on in **Settings → About**. Later updates keep that choice. You can leave daily checks off and still check manually.

</details>

### Back up your settings

Wait for stable utility power. Download a backup in **Settings → Backup and restore** and back up your Network UPS Tools (NUT) settings separately. Finish any interrupted UPS setup before upgrading.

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

If you’re signed in as root, run `poweracorn -up`. The updater pauses if any UPS is on battery or it can’t confirm fresh online readings for every UPS. Check the monitor and try again when power and readings are back.

### What the updater saves

The updater saves a private copy of PowerAcorn’s settings and sign-in details on the server. Each update replaces that copy, so keep your own backup. Server protection keeps running while PowerAcorn restarts.

After the update, check the version under **Settings → About**, then confirm readings, server protection and device switches.

<details>
<summary>Technical details</summary>

The updater writes the root-only archive `/var/backups/poweracorn-config.tar` before replacing the program. It excludes the NUT configuration and live databases. Back those up separately.

</details>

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
| The page won’t open | Use the printed HTTPS address. Make sure you’re on the same network as the server. If the server has a firewall, allow HTTPS connections from your network. |
| Setup stopped partway through | Open **UPS devices → Add a UPS → Review recovery**. Keep the USB cables connected while you review the change. |
| I’m monitoring more than one UPS | Follow the server’s power cord to its UPS. Check that it matches the power source in **Shutdown → This server**. Selecting another UPS on the monitor doesn’t change server protection. |
| USB setup reports a permissions error | Open **Fix USB permissions**. Reconnect only the USB data cable. Leave the power cables in place. |
| The UPS is online but server protection is off | Open **Shutdown → This server**. Reading the UPS and turning on server protection are separate steps. |
| A shutdown result is uncertain | Check the device directly. PowerAcorn won’t repeat a command that may have reached the device during the same outage. |
| An upgrade stopped | If you see **Could not confirm rollback** or the dashboard won’t open, keep the backup files and save the error message and backup location for support. Otherwise, check **Settings → About** for the previous version and **UPS monitor** for current readings. Retry only after you’ve fixed the cause of the interruption and power is steady. |

For a support request, open **Troubleshooting → Download diagnostics summary**. Review the file for identifying information before sharing it.

<details>
<summary>Technical details</summary>

The dashboard uses TCP port 443 for HTTPS by default. If an upgrade stops, leave the installed generation record in place. It identifies the installed release for the updater.

</details>

### Check an SSH connection

Choose **Test connection** on the saved device. If login fails, check the IP address, port and username. Use the device password, not the PowerAcorn administrator password.

If the device’s identity has changed, verify its fingerprint on the device before accepting the change. This code lets PowerAcorn check that it’s talking to the same device.

If login works but the permission check fails, check that the account can shut down the device. If it needs your login password for administrator commands, select **Use the saved SSH password for sudo** and test again.

**Shutdown command accepted** means the device reported that the command ran successfully. Check the device itself to see whether it finished powering off. A network failure can also stop a device from responding.

<details>
<summary>Technical details</summary>

If login works but the command check fails, check the command path and the account’s shutdown permissions. On Linux, a command that starts with `sudo -n` fails when sudo asks for a password. If the device accepts the SSH password for sudo, enable **Use the saved SSH password for sudo** and test the connection again.

</details>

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
