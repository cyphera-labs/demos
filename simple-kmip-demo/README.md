# Simple KMIP Demo

Two KMIP clients — one Go (ours), one Python (PyKMIP) — both talking to our KMIP server. Proves interoperability with the existing open source ecosystem.

## Run

```bash
docker compose up --build
```

## What Happens

1. **Cert generator** creates fresh mTLS certificates (CA + server + client)
2. **KMIP Server** starts on port 5696 (KMIP) + 8200 (REST API + UI)
3. **Go client** connects, creates an AES-256 key, then fetches it every 20s
4. **Python client** (PyKMIP) connects to the same server, creates its own key, fetches it every 20s

Both clients create and retrieve keys on the same server, proving KMIP protocol interoperability.

## View the Dashboard

Open http://localhost:8200/ui/ to see both clients' operations in the audit log.

## Architecture

```
┌─────────────────────┐
│    KMIP Server      │
│  (kmip-server-go)   │
│  :5696 KMIP/mTLS    │
│  :8200 REST + UI    │
└──────────┬──────────┘
           │
     ┌─────┴─────┐
     │           │
┌────┴───┐  ┌───┴────┐
│  Go    │  │ Python │
│ Client │  │ Client │
│ (ours) │  │(PyKMIP)│
└────────┘  └────────┘
```

## Stop

```bash
docker compose down -v
```
