# Security

PowerAcorn is built for a home or small office network. It can shut down your other devices, so it treats power readings, device passwords and administrator access with care. This page explains how to report a problem, what PowerAcorn protects and what it sends off your server.

## Report a security issue

Report security problems privately through **Security → Report a vulnerability** on GitHub. Please keep the details out of public issues.

Include the version and short source ref shown below the sidebar or at the bottom of the monitor. You can also find the build under **Settings → About**.

Describe what happened, who could be affected and how to reproduce it with simulated data. Leave live equipment running. Remove credentials, addresses, UPS identifiers and device names from examples. Backups, shutdown exports, logs and screenshots can contain private information. Review the contents before sharing anything.

## Supported versions

PowerAcorn is in beta. Security fixes ship in the next release, and older releases don't get separate fixes. Reports about older releases are still welcome.

When an update is available, sign in and select **Update available** to see what's changed. To install it, run `sudo poweracorn -up` on the server, or `poweracorn -up` if you're signed in as root. See [Upgrade PowerAcorn](INSTALL.md#upgrade-poweracorn) for the full steps.

## How PowerAcorn protects you

- **Automatic shutdown requires an outage.** PowerAcorn acts automatically only when fresh NUT readings show the UPS is on battery and your threshold is met. A restart, missing readings or a lost connection never counts. A command that may have reached a device is never sent again during the same outage.
- **Independent server protection.** Once you've set up server protection, NUT can shut down the computer running PowerAcorn even if PowerAcorn itself stops working. Check whether it's on under **Shutdown → This server**.
- **SSH host keys are checked.** PowerAcorn shows the SSH fingerprint during setup and stores it when you save the device. If the key changes later, PowerAcorn blocks the connection before sending a password and explains why.
- **Saved passwords are encrypted.** Device and email passwords are encrypted with AES-256-GCM using keys created on your server. PowerAcorn never shows them again and keeps them out of logs, settings backups and previews. [How saved passwords are encrypted](#how-saved-passwords-are-encrypted) has the details.
- **Settings need an administrator.** Changing settings requires signing in. Turning on shutdown for a device asks for the administrator password again. So does changing an active device's address, login or command. The administrator password is stored as an Argon2id hash, and repeated sign-in attempts are limited. A Linux administrator can [reset a forgotten password](INSTALL.md#reset-the-dashboard-password) on the server. This signs out all browsers.
- **Services are kept apart.** The web, automation and mail services run as separate Linux accounts with systemd restrictions. The web service can't read the SSH key, and the browser can't run shell commands on the server.
- **HTTPS from the start.** PowerAcorn creates and renews its own certificate. The installer checks that the dashboard responds over HTTPS using that certificate. Your browser may still show a warning because it doesn’t know who issued the certificate.

## How saved passwords are encrypted

- **Algorithm:** AES-256-GCM. It's authenticated encryption, so PowerAcorn rejects a saved value that was changed or damaged instead of using it.
- **Encryption keys:** PowerAcorn creates separate random 256-bit keys for SSH and email passwords during installation. The keys are stored on your server, separately from the saved passwords.
- **Each value is sealed separately.** Every encryption uses a new random nonce. Each value is tied to its field, record and version, so an encrypted password can't be copied into another device's entry.
- **Who can read the keys:** only root and the service that uses each key. The web service can't read saved passwords, and no command or environment variable prints a key.
- **Backups:** the settings export leaves out passwords. The updater's root-only archive `/var/backups/poweracorn-config.tar` includes the keys, so keep that file private.
- **Replacing a key:** root can replace a key with a local maintenance command. Passwords on your devices stay the same. If a device password was exposed, change it on the device.
- **Administrator password:** it's stored as an Argon2id hash, not encrypted, so it can't be turned back into the password.

**What this doesn't protect against:** someone with root access to the server, or with a copy of its disk that includes the key files, can decrypt saved passwords. To protect a stolen disk, use full-disk encryption such as LUKS. NUT keeps its own configuration files, and this encryption doesn't cover them.

## Device accounts

PowerAcorn signs in to each device with the account you give it. If that password leaked, someone could do anything the account can do. Give PowerAcorn as little access as the device allows.

- **Where you can add a limited account,** as on most Linux computers, create a user only for PowerAcorn and let it run just the shutdown command. The Linux systemd and Proxmox VE guides suggest `sudo -n /usr/bin/systemctl poweroff`. On those systems, run `sudo visudo -f /etc/sudoers.d/poweracorn` and add one line, replacing `powerdown` with the account name:

  ```text
  powerdown ALL=(root) NOPASSWD: /usr/bin/systemctl poweroff
  ```

  On TrueNAS SCALE, add `/usr/bin/systemctl poweroff` to the user's allowed sudo commands without a password in the TrueNAS web interface instead.

  If you can't easily set up sudo without a password, and sudo normally asks for the account's password, turn on **Use the saved SSH password for sudo** for that device. PowerAcorn then answers the sudo prompt with the saved password over the encrypted SSH connection. The account still needs permission to run the command.
- **Where the device has a single admin account,** as on UniFi consoles, the saved password is a full administrator login. Use a long SSH password that you don't use anywhere else, including your UniFi account. If the device's firewall allows it, accept SSH only from the PowerAcorn server.

**Verify SSH login** runs during setup and when you replace a device password. Your browser compares the two password entries locally. **Show passwords** reveals only the entries you’re typing. Leaving the SSH connection step hides them again. You can’t reveal a saved password. PowerAcorn checks the host key before sending the password, signs in and disconnects without opening a shell or running a command. Cancelling setup leaves the saved login unchanged.

**Test connection** checks the SSH login and looks for permission to run the saved command. It never runs the shutdown command. Some devices let PowerAcorn sign in but don't give enough information to confirm that shutdown is allowed. Test connection then says it couldn't confirm the permission.

**Test shutdown…** sends the saved command once, even if automatic shutdown is off. Each test requires your administrator password over HTTPS and fresh readings showing utility power on the local UPS. PowerAcorn checks the saved SSH host key and records the attempt in History. [How to test a shutdown](INSTALL.md#test-a-device-shutdown)

## What leaves your server

PowerAcorn doesn't collect analytics or telemetry. Once installed, PowerAcorn connects to these places:

- **GitHub,** to check for updates and to download them. Automatic checks run once a day and send no installed version, UPS readings, settings or credentials. GitHub can see your server's public IP address. You can turn automatic checks off under **Settings → About** and still check by hand.
- **Your email provider,** when you check your email settings, send a test message or get an alert. The provider receives whatever that alert reports.
- **Devices with automatic shutdown on,** to check whether they respond to ping. If there’s no reply, PowerAcorn tries the saved SSH port and closes the connection without signing in. This may leave a connection entry in the device’s SSH log. These checks never trigger shutdown. Only signed-in users see device details. If you enable recovery emails, they may include device names.
- **Your devices over SSH,** to read the host fingerprint, verify a new login, check permissions and send shutdown commands.
- **A remote NUT server,** only if you set up optional remote monitoring.

The installed monitor loads without contacting GitHub. The public project website asks GitHub for release notes and uses Cloudflare Web Analytics to measure page visits and loading times. The installed dashboard has no analytics script.

## Verify a release

Each release includes a signed list of checksums (`SHA256SUMS` and `SHA256SUMS.sig`) and the public key `poweracorn-preview.pem`. The installer and `poweracorn -up` check the signature before installing anything. The [installation guide](INSTALL.md#verify-and-install) shows how to check the files yourself.

To confirm you have the right key, compare its fingerprint with the one below:

```sh
openssl pkey -pubin -in poweracorn-preview.pem -outform DER | sha256sum
```

```text
868e9811e710b4439ba059f3edc80a8186803afe836869bce68797a65274c8e3
```

Since Build 32, each release also includes:

- **Build provenance** from GitHub Actions, which shows the source commit and workflow that built each archive. Check it with `gh attestation verify` and `--repo JustASquirrelinAround/PowerAcorn-Dev`, because the application is built in the development repository. See [Verify build provenance](INSTALL.md#verify-build-provenance).
- **A software bill of materials,** `poweracorn.cdx.json`, in CycloneDX format. It lists the Go modules, SQLite and the dashboard's packages. It's in the signed `SHA256SUMS`, so the same signature covers it. The same list is searchable under **Settings → About → Software components**.

## Automated checks

Changes to the [development repository](https://github.com/JustASquirrelinAround/PowerAcorn-Dev) run checks in [continuous integration](https://github.com/JustASquirrelinAround/PowerAcorn-Dev/actions/workflows/foundation.yml). Releases and changes to the program, installer or dependencies run the full set:

- `govulncheck` for known vulnerabilities in Go dependencies
- `gosec` static security analysis
- `npm audit` for the dashboard's JavaScript dependencies
- Go tests with the race detector
- Browser and accessibility tests of the dashboard
- Installer and native NUT tests in virtual machines, when the installer or packaging changes

Changes that only touch the dashboard's look run a shorter set, including `npm audit` and the browser and accessibility tests.

Dependabot checks the Go modules, dashboard packages and GitHub Actions in the development repository every week. GitHub secret scanning and push protection help catch supported types of credentials before they reach either repository.

## Protect your dashboard

Keep PowerAcorn on a trusted network. Don't forward the dashboard port through your router. Use the HTTPS address the installer prints. If the address looks unfamiliar or a new warning appears unexpectedly, check the server before signing in. To hide readings from people who aren't signed in, open **Settings → Sharing and access → Monitor access**.

If PowerAcorn reports that a device's SSH host key has changed, confirm the new fingerprint directly on the device before updating the saved connection.
