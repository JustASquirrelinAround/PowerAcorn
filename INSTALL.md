# Install PowerAcorn

Run the installer on the Linux computer that will monitor your UPS. You can use an SSH session from another computer. Once PowerAcorn is running, you’ll use a browser for setup.

Already running PowerAcorn? See [Upgrade PowerAcorn](#upgrade-poweracorn).

## Before you start

- Use a 64-bit Debian, Ubuntu or Raspberry Pi OS host with systemd. Keep TCP port 443 available for the dashboard.
- PowerAcorn uses the distribution’s NUT packages. The installer checks for `nut-server` and `nut-client` version 2.8.0 or later and uses APT to install missing packages. If your distribution ships an older version, upgrade it first.
- If NUT already protects this computer, back up its configuration and leave the monitor running. You can use your existing UPS settings.

## Install or update with one command

Run this command in a terminal on the server or over SSH. You’ll need Bash, curl and OpenSSL. Use your usual account with sudo or run it as root on systems such as DietPi.

```sh
curl -qfsS https://raw.githubusercontent.com/JustASquirrelinAround/PowerAcorn/main/install.sh | bash
```

The installer selects the right Linux download, checks the release signature and verifies the installer and archive before asking for administrator access. It uses the newest published beta until a stable release is available. After that it prefers stable releases. You don’t need a GitHub account, token, Python or jq.

On first install, choose a password for the dashboard and [connect your UPS](#connect-your-ups). The installer prints the HTTPS address. For an existing installation, see [Upgrade PowerAcorn](#upgrade-poweracorn).

The command runs [install.sh](install.sh) directly from this repository. To review it first, save the script and open it in a text editor before running `bash install.sh`. You can also check the downloads without installing anything.

```sh
curl -qfsS https://raw.githubusercontent.com/JustASquirrelinAround/PowerAcorn/main/install.sh | bash -s -- --verify-only
```

If you prefer to check the signing key independently, follow the manual steps below.

## Get the installer

Open [PowerAcorn releases](https://github.com/JustASquirrelinAround/PowerAcorn/releases) and expand **Assets** for the version you want. On the Linux computer, run `dpkg --print-architecture` to choose the right download.

| Result | Download |
| --- | --- |
| `amd64` | `poweracorn-linux-amd64.tar.gz` |
| `arm64` | `poweracorn-linux-arm64.tar.gz` |

Save the archive, `install-bundle.sh`, `poweracorn-preview.pem`, `SHA256SUMS` and `SHA256SUMS.sig` in the same empty folder. If you downloaded them on another computer, copy all five files to the server. Leave the archive compressed. GitHub’s **Source code** links contain this documentation.

## Verify and install

Open a terminal in the download folder. Check the fingerprint of the release signing key.

```sh
openssl pkey -pubin -in poweracorn-preview.pem -outform DER | sha256sum
```

The current signing key fingerprint is `868e9811e710b4439ba059f3edc80a8186803afe836869bce68797a65274c8e3`. Confirm it with a trusted copy or the maintainer. Stop if it differs.

Run these checks together. They verify the signed list of downloads, the installer and the archive for this computer.

```sh
archive="poweracorn-linux-$(dpkg --print-architecture).tar.gz"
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

On the first installation, choose an administrator password. Keep the terminal open so you can check the HTTPS address and certificate fingerprint.

## Connect your UPS

1. Open the printed HTTPS address from a browser on your network. Include `https://`, for example `https://192.168.1.42/`. PowerAcorn signs its own certificate. Compare the **certificate** fingerprint in the browser with the one printed by the installer before accepting it. This is a different fingerprint from the release signing key.
2. Sign in and open **UPS devices → Add a UPS**. For a new USB setup, connect the data cable, select the UPS, give it a name and review the driver. You can set up up to four supported USB units together. If NUT already monitors the UPS, choose **Remember these UPS devices**.
3. Check the charge and power source on **UPS monitor**. Choose your date and time formats during setup or later under **Settings → Preferences**.
4. Open **Shutdown → This server** to check native protection. If the computer has one power supply and no other computer controls the UPS, trace the power cable to the correct UPS before choosing **Turn on server protection**. Some UPS models cut power to every battery-backed outlet after the server shuts down. Make sure the other equipment can safely lose power. Check the monitor and boot settings in **Troubleshooting**.

To protect a NAS, router or another computer, follow [What happens during an outage?](README.md#what-happens-during-an-outage). For automatic startup, check the device’s **Turn on when power returns** setting.

## Upgrade PowerAcorn

PowerAcorn checks GitHub once a day. When a newer version is available, sign in and select **Update available** below the version number to read the release notes and copy the command. On a phone, scroll to the bottom of the page. Under **Settings → About** you can turn daily checks off or select **Check for updates** at any time. Preview builds include prereleases. Stable builds skip them. Nothing installs automatically.

Wait for stable utility power. Download a backup in **Settings → Backup and restore** and save the NUT configuration separately. Finish any interrupted UPS setup before upgrading.

**Enabled shutdown switches stay on during upgrades from Build 11 onward.** If you want to test without sending remote shutdown commands, turn those switches off under **Shutdown → Other devices** first.

If you already have Build 28 or later, run this on the PowerAcorn server while utility power is stable.

```sh
sudo poweracorn -up
```

If you're signed in as root, run `poweracorn -up`. The updater pauses if any UPS is on battery or it can't confirm fresh online readings for every UPS. Check the monitor and try again when power and readings are back.

Before replacing the program, the updater saves a root-only copy of PowerAcorn configuration and credentials to `/var/backups/poweracorn-config.tar`. Each update replaces that copy. Keep it private. It excludes NUT configuration and the live databases, so keep separate backups. PowerAcorn services restart briefly. Native NUT protection stays running.

For Build 27 and earlier, run the original installer once to get the new command.

```sh
curl -qfsS https://raw.githubusercontent.com/JustASquirrelinAround/PowerAcorn/main/install.sh | bash
```

The installer preserves the administrator password and settings. Check the version under **Settings → About**, then confirm readings, server protection and device switches.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| The installer can’t reach GitHub | Check the server’s internet connection. If GitHub is limiting downloads, wait and try again or use the [manual download](#get-the-installer). |
| The page won’t open | Use the printed HTTPS address. Check that the server is reachable and its firewall allows TCP port 443 from your network. |
| USB setup reports a permissions error | Open **Fix USB permissions**. Reconnect only the USB data cable. Leave the power cables in place. |
| The UPS is online but server protection is off | Open **Shutdown → This server**. Reading the UPS and configuring native shutdown are separate steps. |
| A shutdown result is uncertain | Check the device directly. PowerAcorn won’t repeat a command that may have reached the device during the same outage. |
| An upgrade stopped | Save any backup path the installer prints. Check the rollback message and service status before retrying. Leave the installed generation record in place. |

For a support request, open **Troubleshooting → Download diagnostics summary**. Review the file for identifying information before sharing it.

## Moving or removing PowerAcorn

On a new server, set up NUT first. Open **Settings → Backup and restore** and match the old UPS records to the new ones. Local names and inventory take priority. The backup excludes passwords, SMTP settings, API tokens and history. Restored devices start with automatic shutdown off. Check each connection before enabling it.

To uninstall, turn off remote shutdown switches and finish any pending setup or recovery. Run `sudo /usr/bin/poweracorn uninstall --confirm` on the server. Omit `sudo` if you’re already root. This removes the PowerAcorn services and program. NUT and native server protection stay in place. The host keeps saved data and credentials, so reinstalling can reactivate any switches you left on.
