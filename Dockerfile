FROM alpine:latest

RUN apk add --no-cache sqlite python3 curl dcron ca-certificates

COPY --from=twinproduction/gatus:latest /gatus /gatus

COPY gatus/config.yaml /config/config.yaml
COPY backup.sh /backup.sh
COPY backup.py /backup.py
RUN chmod +x /backup.sh /backup.py

RUN echo '*/30 * * * * /backup.sh' > /var/spool/cron/crontabs/root

EXPOSE 8080
CMD crond -b && /gatus
