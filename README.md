# Nafees Solutions website

Source for https://nafeessolutions.org, a static site with one shared theme.

## Edit content
All text, services and settings are in `src/content.json`.
- Show or hide a service: set its `"enabled"` to `true` or `false`.
- Add a service: copy an existing entry, give it a new `slug`, and set `"enabled": true`.
- Contact forms post to `form_endpoint` (Formspree). Inquiries are emailed to the address on the Formspree account, so no email address appears in the site's code.

## Build and preview locally
```
python3 src/build.py
python3 -m http.server -d docs 8000
```
Then open http://localhost:8000. No installs are needed: the build uses only the Python standard library, and the site loads no outside scripts, fonts or libraries.

## Publish
Every push to `main` runs `.github/workflows/deploy.yml`, which builds the site and publishes it to GitHub Pages. Dependabot checks the workflow's actions weekly.

## Security
- Strict Content-Security-Policy on every page: only the site's own files load, and forms post only to Formspree.
- No third-party scripts, trackers or fonts.
- Spam trap field on every form.
- HTTPS enforced through GitHub Pages.

## Brand files
`src/assets/img/`: `logo.svg` (full logo), `logo-white.svg` (for dark backgrounds), `logo-mark.svg` (icon only), `favicon.svg`.

## Visitor log (AWS, 90-day purge)
`aws/visitor-log.yaml` is a CloudFormation template that creates:
- a private DynamoDB table `nafeessolutions-visits` (encrypted, pay per request), where each record deletes itself after 90 days;
- a small Lambda function with a public address that accepts visit records only from nafeessolutions.org, shortens the IP address (IPv4 to /24, IPv6 to /48) and saves the record. It is capped at 2 concurrent runs to limit cost if flooded.
- a daily cap (default 100 visits, UTC day): past it, records pause until midnight UTC and one email with "Alert from NafeesSolution" in the subject goes to the alert address (via Amazon SNS; the address must confirm the subscription once);
- an AWS Budgets alert (default $11 USD a month, whole account) to the same address.

Each record holds: day, time, page, referring page, browser (user agent), language, screen size, time zone and the shortened IP. No cookies. Visitors whose browser sends Do Not Track or Global Privacy Control are not logged.

To switch it on: create the stack in CloudFormation (us-east-1), copy the `EndpointUrl` output into `visit_log_endpoint` in `src/content.json`, and commit. The privacy page gains a paragraph about the log automatically. To switch it off, empty that field.

To read the log: AWS console > DynamoDB > Explore items > `nafeessolutions-visits`.

## Maintenance switch
Set `"maintenance": true` in `src/content.json` and commit. Within about a minute every page shows a short "We'll be back shortly" notice (text in `maintenance_message`), with no contact forms and no visitor log. Set it back to `false` to restore the site.
