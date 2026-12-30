# bug_server

The receiver for kilim's developer-experience reports ([docs/telemetry.md](../../docs/telemetry.md)),
at https://bug.kilim.tuntii.com. It accepts `POST /v1/events`, keeps events as one
JSON line each in a file per UTC day for 90 days, and shows them grouped at `/`
(basic auth). `/privacy` says what is collected; `/healthz` answers `ok`.

It takes only what kilim itself can say: a code from `kilim/report_catalogue.iyi`,
a message whose every word kilim's own messages use, and fixed values for the OS,
processor and backend. A report typed by hand (curl, Postman) can carry nothing else.
A code or backend this build does not know (a report from an older or newer kilim) is
stored as `unknown` or `other`, without its message.

## Run

```sh
iyi build --release tools/bug_server/main.iyi -o tools/bug_server/bug-server
docker build -t kilim-bugs tools/bug_server
docker run -d --name kilim-bugs --restart unless-stopped \
  -p 127.0.0.1:8790:8787 -v kilim-bugs:/data --env-file /root/kilim-bugs.env kilim-bugs
```

`/root/kilim-bugs.env` holds `BUG_USER=` and `BUG_PASS=` (the page's login: make the
password long and random; five wrong logins lock an address out for up to 15 minutes);
it is not in the repository.

## First install of the site

`nginx.conf` names a certificate that does not exist yet, so the first time:

1. Link a plain `listen 80` server for the name that serves
   `/.well-known/acme-challenge/` from `/var/www/html`; `nginx -t`, reload.
2. `certbot certonly --webroot -w /var/www/html -d bug.kilim.tuntii.com`
   (renewals then run on their own).
3. Replace it with `nginx.conf`; `nginx -t`, reload.

Both servers keep no access log and the error log takes only critical lines, so no
reporter's IP address is written.

## Test

`iyi run test/bug_server_events_test.iyi` and `iyi run test/bug_server_app_test.iyi`.
