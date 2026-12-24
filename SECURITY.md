# Security

PowerAcorn is built for a home or small office network. It can shut down your other devices, so it treats power readings, device passwords and administrator access with care. This page explains how to report a problem, what PowerAcorn protects and what it sends off your server.

## Report a security issue

Report security problems privately through **Security → Report a vulnerability** on GitHub. Please keep the details out of public issues.

Include the version and short source ref shown below the sidebar or at the bottom of the monitor. You can also find the build under **Settings → About**.

Describe what happened, who could be affected and how to reproduce it with simulated data. Leave live equipment running. Remove credentials, addresses, UPS identifiers and device names from examples. Backups, shutdown exports, logs and screenshots can contain private information. Review the contents before sharing anything.

## Supported versions

PowerAcorn is in beta. Security fixes ship in the next release, and older releases don't get separate fixes. To update, sign in and select **Update available**. Reports about older releases are still welcome.

## How PowerAcorn protects you

- **Only real outages trigger shutdowns.** PowerAcorn shuts down a device only when fresh NUT readings show the UPS is on battery and your threshold is met. A restart, missing readings or a lost connection never counts. A command that may have reached a device is never sent again during the same outage.
- **The server protects itself without PowerAcorn.** Native NUT shuts down the computer running PowerAcorn, even if every PowerAcorn service has stopped.
- **SSH host keys are checked.** PowerAcorn saves each device's SSH fingerprint on the first connection and shows it to you. If the key changes later, PowerAcorn blocks the connection before sending a password and explains why.
- **Saved passwords are encrypted.** Device and email passwords are encrypted with AES-256-GCM using a key created on your server. PowerAcorn never shows them again and keeps them out of logs, settings backups and previews. [How saved passwords are encrypted](#how-saved-passwords-are-encrypted) has the details.
- **Settings need an administrator.** Changing settings requires signing in. Turning on shutdown for a device asks for the administrator password again. So does changing an active device's address, login or command. The administrator password is stored as an Argon2 hash, and repeated sign-in attempts are limited.
- **Services are kept apart.** The web, automation and mail services run as separate Linux accounts with systemd restrictions. The web service can't read the SSH key, and the browser can't run shell commands on the server.
- **HTTPS from the start.** The installer creates a certificate for your server and prints its fingerprint, so you can confirm your browser is talking to the right computer.

## How saved passwords are encrypted

- **Algorithm:** AES-256-GCM. It's authenticated encryption, so PowerAcorn rejects a saved value that was changed or damaged instead of using it.
- **Key:** a random 256-bit key, created on your server during installation with Go's `crypto/rand`. It never leaves your server.
- **Each value is sealed separately.** Every encryption uses a new random nonce. Each value is tied to its field, record and version, so an encrypted password can't be copied into another device's entry.
- **Separate keys:** SSH passwords and email passwords use different keys.
- **Where the key lives:** in its own file, apart from the database. Only root and the automation service can read it. The web service can't read saved passwords, and no command or environment variable prints the key.
- **Backups:** the settings export leaves out passwords. The updater's root-only archive `/var/backups/poweracorn-config.tar` includes the keys, so keep that file private.
- **Replacing the key:** root can replace a key with a local maintenance command. Passwords on your devices stay the same. If a device password was exposed, change it on the device.
- **Administrator password:** it's stored as an Argon2 hash, not encrypted, so it can't be turned back into the password.

**What this doesn't protect against:** someone with root access to the server, or with a copy of its disk that includes the key file, can decrypt saved passwords. To protect a stolen disk, use full-disk encryption such as LUKS. NUT keeps its own configuration files, and this encryption doesn't cover them.

## Device accounts

PowerAcorn signs in to each device with the account you give it. If that password leaked, someone could do anything the account can do. Give PowerAcorn as little access as the device allows.

- **Where you can add a limited account,** as on most Linux computers, create a user only for PowerAcorn and let it run just the shutdown command. The Generic Linux, Linux · systemd and Proxmox VE presets run `sudo -n /usr/bin/systemctl poweroff`. On those systems, run `sudo visudo -f /etc/sudoers.d/poweracorn` and add one line, replacing `powerdown` with the account name:

  ```text
  powerdown ALL=(root) NOPASSWD: /usr/bin/systemctl poweroff
  ```

  On TrueNAS SCALE, add `/usr/bin/systemctl poweroff` to the user's allowed sudo commands without a password in the TrueNAS web interface instead. **Test connection** checks that the account can run the saved command without a password.
- **Where the device has a single admin account,** as on UniFi consoles, the saved password is a full administrator login. Use a long SSH password that you don't use anywhere else, including your UniFi account. If the device's firewall allows it, accept SSH only from the PowerAcorn server.

## What leaves your server

PowerAcorn sends no analytics or telemetry. It makes these connections:

- **GitHub, once a day,** to check for a new release. The request carries no version, readings, settings or credentials. GitHub sees your server's IP address. Turn the check off under **Settings → About**.
- **Your email provider,** when it sends an alert you set up.
- **Your devices over SSH,** for Test connection and during an outage.

The monitor page loads without contacting GitHub.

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

Code changes in the [development repository](https://github.com/JustASquirrelinAround/PowerAcorn-Dev) run these checks in [continuous integration](https://github.com/JustASquirrelinAround/PowerAcorn-Dev/actions/workflows/foundation.yml):

- `govulncheck` for known vulnerabilities in Go dependencies
- `gosec` static security analysis
- `npm audit` for the dashboard's JavaScript dependencies
- Go tests with the race detector

Dependabot checks the Go modules, dashboard packages and GitHub Actions in the development repository every week. Both repositories have GitHub secret scanning with push protection turned on, so a push containing a known credential format is blocked.

## Protect your dashboard

Keep PowerAcorn on a trusted network. Don't forward the dashboard port through your router. Use HTTPS for administration and compare the browser certificate fingerprint with the one printed by the installer. To hide readings from people who aren't signed in, open **Settings → Sharing and access → Monitor access**.

If PowerAcorn reports that a device's SSH host key has changed, confirm the new fingerprint directly on the device before updating the saved connection.
