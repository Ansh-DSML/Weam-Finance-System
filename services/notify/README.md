# notify service (internal only)

Called only by the lead service (header `X-Internal-Key`); the gateway never routes to it.

| Path | Purpose |
|---|---|
| `POST /internal/lead` | one lead: (1) email to the team owner for the lead's size (`NOTIFY_TEAM_EMAIL_ENTERPRISE` over 100 locations, `NOTIFY_TEAM_EMAIL_SMB` otherwise, else `NOTIFY_TEAM_EMAIL`) with Reply-To set to the lead, (2) acknowledgement to the lead (offers `WEAM_BOOKING_URL` when set), (3) Slack message when `NOTIFY_SLACK_WEBHOOK_URL` is set, (4) HubSpot contact upsert when `NOTIFY_HUBSPOT_TOKEN` is set |
| `POST /internal/alert` | a plain alert (subject, text) to the team address and Slack; used for the leads-per-hour spike |

The channels run at the same time, so a slow CRM never delays the acknowledgement. The answer is `{channel: "sent" | "skipped" | "failed: Reason"}`; one failing channel never stops another, and
`channels: [...]` in the request limits a retry to the channels that are still missing.
Safety: email headers are one line (a visitor cannot add `Bcc:`), Slack text is escaped (`<!channel>` cannot ping everyone), the EHLO name is the sending domain (no reverse-DNS lookup per email).
Dev: the mail sink from `scripts/smtp_sink.py` catches all mail at http://127.0.0.1:8025/messages (Mailhog in Docker setups).
