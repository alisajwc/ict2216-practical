FROM alpine:3.22

RUN apk add --no-cache git git-daemon

RUN addgroup -S git && adduser -S -G git git

EXPOSE 9418

