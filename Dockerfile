FROM alpine:latest

RUN apk add --no-cache sqlite python3 curl dcron ca-certificates

COPY --from=twinproduction/gatus:latest /gatus /gatus

COPY gatus/config.yaml /config/config.yaml
COPY maintain.sh /maintain.sh
COPY maintain.py /maintain.py
COPY archive.sh /archive.sh
COPY archive.py /archive.py
RUN chmod +x /maintain.sh /maintain.py /archive.sh /archive.py

RUN printf '*/30 * * * * /maintain.sh\n17 * * * * /archive.sh\n' > /var/spool/cron/crontabs/root

EXPOSE 8080

HEALTHCHECK --interval=60s --timeout=5s --start-period=30s \
  CMD curl -fsS -o /dev/null http://127.0.0.1:8080/api/v1/endpoints/statuses || exit 1

CMD crond -b && /gatus
