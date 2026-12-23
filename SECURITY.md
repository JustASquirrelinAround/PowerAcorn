# Report a security issue

If you find a security problem in PowerAcorn, please report it privately. Use **Security → Report a vulnerability** on GitHub if available, or contact the maintainer through your existing private channel. If neither is available, open an issue asking for a private contact method. Keep the details out of the issue.

Include the version and short source ref shown below the sidebar or at the bottom of the monitor. You can also find the build under **Settings → About**. Reports about older releases are welcome.

Describe what happened, who could be affected and how to reproduce it with simulated data. Leave live equipment running. Remove credentials, addresses, UPS identifiers and device names from examples. Backups, shutdown exports, logs and screenshots can contain private information. Review the contents before sharing anything.

## Protect your dashboard

Keep PowerAcorn on a trusted network. Avoid forwarding the dashboard port through your router. Use HTTPS for administration and compare the browser certificate fingerprint with the one printed by the installer. To restrict access to readings as well, open **Settings → Sharing and access → Monitor access**.

If PowerAcorn reports that a device’s SSH host key has changed, confirm the new fingerprint directly on the device before updating the saved connection.
