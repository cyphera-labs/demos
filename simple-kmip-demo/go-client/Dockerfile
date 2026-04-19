FROM golang:latest AS build
WORKDIR /app
COPY go.mod ./
RUN go mod download
COPY main.go ./
RUN CGO_ENABLED=0 go build -o /go-client .

FROM cgr.dev/chainguard/static:latest
COPY --from=build /go-client /go-client
ENTRYPOINT ["/go-client"]
