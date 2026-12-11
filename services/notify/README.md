# notify service (internal only)

`POST /internal/lead` with header `X-Internal-Key`. Called by the lead service after a submission.
Sends (1) an internal email to `NOTIFY_TEAM_EMAIL`, (2) an acknowledgement to the lead, (3) an optional Slack message to `NOTIFY_SLACK_WEBHOOK_URL`.
Channel failures are logged and reported in the response; they never raise to the caller.
Dev: Mailhog catches all mail at http://localhost:8025. The gateway does not route to this service.
