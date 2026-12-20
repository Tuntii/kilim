# bug_server

The receiver for kilim's developer-experience reports ([docs/telemetry.md](../../docs/telemetry.md)),
at https://bug.kilim.rustapi.cloud. It accepts `POST /v1/events`, keeps events as one
JSON line each in a file per UTC day for 90 days, and shows them grouped at `/`
(basic auth). `/privacy` says what is collected; `/healthz` answers `ok`.

## Run

```sh
iyi build --release tools/bug_server/main.iyi -o tools/bug_server/bug-server
docker build -t kilim-bugs tools/bug_server
docker run -d --name kilim-bugs --restart unless-stopped \
  -p 127.0.0.1:8790:8787 -v kilim-bugs:/data --env-file /root/kilim-bugs.env kilim-bugs
```

`/root/kilim-bugs.env` holds `BUG_USER=` and `BUG_PASS=` (the page's login); it is not
in the repository. `nginx.conf` is the site file; after linking it, run `nginx -t`,
reload nginx, then `certbot --nginx -d bug.kilim.rustapi.cloud`.

The access log is off: nginx would otherwise keep every reporter's IP address.

## Test

`iyi run test/bug_server_events_test.iyi` and `iyi run test/bug_server_app_test.iyi`.
