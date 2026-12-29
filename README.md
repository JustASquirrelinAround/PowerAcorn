# PowerAcorn

[![Release](https://img.shields.io/github/v/release/JustASquirrelinAround/PowerAcorn?include_prereleases&label=release)](https://github.com/JustASquirrelinAround/PowerAcorn/releases) [![Build checks](https://github.com/JustASquirrelinAround/PowerAcorn-Dev/actions/workflows/foundation.yml/badge.svg?branch=main)](https://github.com/JustASquirrelinAround/PowerAcorn-Dev/actions/workflows/foundation.yml) ![Platforms: Linux amd64 and arm64](https://img.shields.io/badge/platform-Linux%20amd64%20%7C%20arm64-informational) [![Linux installers](https://github.com/JustASquirrelinAround/PowerAcorn-Dev/actions/workflows/distributions.yml/badge.svg?branch=main)](https://github.com/JustASquirrelinAround/PowerAcorn-Dev/actions/workflows/distributions.yml) [![Last commit](https://img.shields.io/github/last-commit/JustASquirrelinAround/PowerAcorn-Dev)](https://github.com/JustASquirrelinAround/PowerAcorn-Dev/commits/main) [![Signed builds](https://img.shields.io/badge/builds-signed%20%2B%20provenance-success)](INSTALL.md#verify-build-provenance)
[![License: PowerAcorn](https://img.shields.io/badge/license-PowerAcorn-8CEDC8?labelColor=30685D)](LICENSE) [![Free to use: yes](https://img.shields.io/badge/free_to_use-yes-8CEDC8?labelColor=30685D)](LICENSE)

> **PowerAcorn is in beta.**

[Project website](https://poweracorn.justasquirrelinaround.com/) · [Screenshots](https://poweracorn.justasquirrelinaround.com/#screenshots) · [Installation guide](INSTALL.md)

PowerAcorn is a browser dashboard for [Network UPS Tools (NUT)](https://networkupstools.org/), the software many Linux systems use to monitor an uninterruptible power supply (UPS).

Setting up NUT by hand usually means choosing a driver, editing several files and checking the readings from the command line. PowerAcorn walks you through that in your browser. Connect a supported UPS by USB, give it a name and review the driver PowerAcorn found. When you confirm, PowerAcorn backs up the original settings, configures NUT and checks for live readings. If setup fails, it tries to restore the previous settings and tells you if you need to finish recovery.

If NUT already monitors your UPS, you can keep your existing configuration. From the dashboard you can set up email alerts, check server protection and choose when to shut down other devices over SSH. Monitoring continues after you close the browser.

## Install or update

Run this on the Linux computer that monitors your UPS. Check the [distribution and build requirements](INSTALL.md#before-you-start) first. If you're updating, [back up your settings first](INSTALL.md#upgrade-poweracorn).

```sh
curl -qfsS https://raw.githubusercontent.com/JustASquirrelinAround/PowerAcorn/main/install.sh | bash
```

You need Bash, curl, OpenSSL and a free HTTPS port (443). The installer downloads the release for your computer and checks its signature. On your first install, choose an administrator password. On a phone or computer on the same network, open the HTTPS address shown in the terminal and sign in.

To update, sign in and select **Update available** below the version number when there's a new release. Run `sudo poweracorn -up` on the server while power is stable, or `poweracorn -up` as root. Your password, settings and shutdown switches stay in place.

During the beta, **Settings → About → Include beta versions** starts on. The first upgrade to 1.0.0 or a later stable release turns it off. Turn it back on if you want to keep testing betas.

[Installation guide](INSTALL.md) · [Manual downloads](INSTALL.md#get-the-installer) · [Verify a build and view its components](INSTALL.md#verify-build-provenance) · [Release notes](https://github.com/JustASquirrelinAround/PowerAcorn/releases)

![UPS monitor during an outage, with shutdown limits for a desktop and NAS marked on the runtime bar](screenshots/monitor.png)

## Getting started

- A 64-bit x86 or ARM computer running Linux with systemd and NUT 2.8 or newer. The installer can install missing NUT packages from your distribution.
- A UPS that the setup wizard can detect over USB or that NUT already monitors on that computer.
- A phone or computer with a browser on the same network.

| Distribution | Tested version |
| --- | --- |
| Debian | 13 |
| Ubuntu | 24.04 |
| Fedora | 43 |
| Rocky Linux | 9 |
| AlmaLinux | 10 |
| Arch Linux | Rolling release |
| openSUSE Leap | 16 |
| openSUSE Tumbleweed | Rolling release |

**Should work, not tested yet:** RHEL uses the same packages as Rocky Linux and AlmaLinux but hasn't been tested on a subscribed system. Raspberry Pi OS and DietPi are based on Debian but haven't been tested on ARM.

Checks ran on 64-bit x86. See the [requirements for each distribution](INSTALL.md#before-you-start), including EPEL on Red Hat systems.

1. Sign in, open **UPS devices → Add a UPS** and select your UPS. If NUT already monitors it, choose **Remember these UPS devices** instead.
2. Open **UPS monitor** to check the readings. The setup checklist covers server protection, battery dates and email alerts. Choose **Protect other devices** if you also want to shut down a NAS, router or another computer. You can hide it and bring it back under **Settings → Preferences**.

By default, anyone on your network can open the dashboard and see live readings. Changing settings always needs a sign-in. To hide the readings too, turn on **Require sign-in for UPS readings** under **Settings → Sharing and access**. Don't expose PowerAcorn to the internet.

## What happens during an outage?

**The computer running PowerAcorn** has its own setting. Open **Shutdown → This server** to check native protection. If it's off, choose **Turn on server protection** and follow the prompts for the UPS that powers the computer. Once configured, NUT handles shutdown even if PowerAcorn stops. To confirm it's running and starts at boot, check **Troubleshooting → Details → Server protection**. Some UPS models cut power to all battery-backed outlets after the server shuts down, so check what else is plugged in first.

**Other devices**, such as a NAS, router or second computer, shut down over SSH. Add each one under **Shutdown → Other devices**. SSH is selected by default. Choose a device guide and [verify the SSH login](INSTALL.md#add-a-device-over-ssh) before choosing when the device should shut down. Alongside the NAS, Linux and UniFi presets, there are [setup guides for Windows and macOS](INSTALL.md#protect-a-windows-pc-or-mac). Choose one or two [shutdown conditions](INSTALL.md#leave-time-for-devices-to-shut-down) from battery charge, remaining runtime, time on battery and the UPS’s low-battery signal. The first one met while on battery starts shutdown.

Setup checks permission before you save. New Windows setups force apps to close immediately so a prompt won’t hold up shutdown. **Unsaved work can be lost.** You can clear **Force apps to close** in the device editor. Existing commands stay as saved.

- **Test connection** repeats the login and permission checks without sending a shutdown command.
- **Preview** shows what would run and when. It doesn't connect to the device.
- **[Test shutdown…](INSTALL.md#test-a-device-shutdown)** sends the real shutdown command once. It asks for your administrator password each time and works even with automatic shutdown off.
- **Automatic shutdown** is off for each new device. Turn it on and confirm your administrator password. PowerAcorn sends the command automatically only when fresh readings show the UPS is on battery and a condition you chose is met.

Once you're signed in, **UPS monitor** marks each device’s limits on the battery charge and runtime bars. During an outage, a label above the runtime bar shows the estimate from just before the power went out.

If utility power returns before the UPS cuts power, your NAS or router may stay off. [Automatic power recovery](INSTALL.md#automatic-power-recovery) can ask NUT to shut down this server and restart the output on a compatible UPS. It affects every connected load and starts off.

When power returns, [check which devices are reachable](INSTALL.md#check-devices-after-an-outage) under **Protected devices** on the signed-in monitor. You can also get an email when they all respond or when a device takes longer than expected.

Leave time for remote devices to stop before NUT shuts down the PowerAcorn server. If PowerAcorn reaches your NAS through a router or switch on the same UPS, set the router to shut down later than the NAS. On the router, select **This device provides the network**. Preview then warns you if the timing could cut off another device.

![Shutdown settings for a NAS, router and desktop](screenshots/device-shutdown.png)

## After the power comes back

Devices set to “turn on when power returns” start up on their own. Check that setting on each device. Others need a manual restart. Open **History** to see what happened during the outage.

- **Outages** shows how low the charge fell and how long the UPS ran on battery when readings were uninterrupted. Open **Shutdown timing** to compare each command attempt and result with the UPS’s first low-battery signal.
- **Events** lists power and connection changes.
- **Shutdowns** shows when the trigger was met, when PowerAcorn tried to send the command and the result. If the result is uncertain, check the device directly. PowerAcorn won’t repeat a command that may have reached it during the same outage.
- **Readings** charts a measurement over time, such as charge or input voltage.

Each tab can export its records as a CSV file.

![Battery charge over time with a reading selected on the chart](screenshots/history-trends.png)

## Battery care and alerts

To get a battery reminder, open **UPS devices → Edit → Edit dates** and enter when you installed the battery. PowerAcorn suggests a check date based on the interval you choose. Choose an interval from the battery manual or enter your own date, then save the record. If the UPS itself reports that the battery needs replacing, act on that right away.

To get email, open **Alerts → Set up email alerts**, connect your mail provider and send a test message. In the email rules, choose which events should reach your inbox. Select **Battery review due** for a reminder on the date you saved. The **Choose events** button on the Alerts page only filters the list on that page. It doesn't change your email.

## More screenshots

These examples use simulated UPS readings.

[Setup checklist](screenshots/setup-checklist.png) · [Server protection](screenshots/system-shutdown.png) · [Battery health](screenshots/battery-health.png) · [Events](screenshots/history-events.png) · [Outages](screenshots/history-outages.png) · [Shutdown timing](screenshots/outage-timing.png) · [Shutdown history](screenshots/history-shutdowns.png)

<p>
  <img src="screenshots/monitor-tablet-dark.png" alt="UPS monitor in the dark theme on a tablet" width="480">
  <img src="screenshots/monitor-phone-dark.png" alt="UPS monitor in the dark theme on a phone" width="240">
</p>

## Known limits

Guided USB setup handles up to four supported UPS devices. The guided shutdown rule for the PowerAcorn server covers one local UPS. Set each remote device’s threshold early enough for it to finish before the server and network switch lose power.

Device guides suggest commands that can vary by model and software version. A UniFi NAS shut down successfully in a manual SSH test. On a Dream Machine SE with UniFi OS 6.0.19, the test covered SSH login only. In a separate [accelerated outage test](https://github.com/JustASquirrelinAround/PowerAcorn-Dev/blob/build-44/docs/COMPATIBILITY.md#accelerated-discharge), the NAS and Dream Machine both started shutting down but lost outlet power before they finished. [Test connection and Test shutdown](INSTALL.md#test-a-device-shutdown) do different things. Only the latter can turn off the device during a test.

## Help and licensing

[Reset a forgotten password](INSTALL.md#reset-the-dashboard-password) or [troubleshoot setup](INSTALL.md#troubleshooting). To report a security issue privately, see [SECURITY.md](SECURITY.md).

PowerAcorn is free to install and use, including for commercial purposes. You can inspect the [source code](https://github.com/JustASquirrelinAround/PowerAcorn-Dev) and build PowerAcorn for yourself or your organization.

JustASquirrelinAround owns PowerAcorn. You need prior written permission to redistribute original or modified copies, even for free. You can always share a link to the [official downloads](https://github.com/JustASquirrelinAround/PowerAcorn/releases). See the [PowerAcorn License](LICENSE) for details.

Third-party components have [their own licenses](THIRD-PARTY-NOTICES.txt).
