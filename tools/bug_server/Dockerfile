# kilim's report receiver. iyi has no public image, so the binary is built on the host
# first (see README.md) and copied in:
#   iyi build --release tools/bug_server/main.iyi -o tools/bug_server/bug-server
FROM debian:bookworm-slim
RUN useradd --system --uid 10001 --no-create-home bugs && mkdir /data && chown bugs /data
COPY bug-server /usr/local/bin/bug-server
USER bugs
VOLUME /data
EXPOSE 8787
ENV BUG_DATA=/data BUG_PORT=8787
CMD ["/usr/local/bin/bug-server"]
