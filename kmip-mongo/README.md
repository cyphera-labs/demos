# kmip-mongo demo

Demonstrates KMIP interoperability using a real client (Percona Server for
MongoDB) against the Cyphera KMIP server. Validates mTLS, key creation, and
retrieval flows end-to-end.

## What it proves

- The Cyphera KMIP server speaks enough of KMIP 1.4 to satisfy a production
  client's encryption-at-rest handshake.
- mTLS with a locally-minted CA works.
- MongoDB boots with `enableEncryption: true` and keys its WiredTiger
  keystore from the KMIP server.

## Run

```
cd demos/kmip-mongo
docker compose up --build
```

First run takes ~30 s for Mongo to initialize an encrypted data directory.

Expected KMIP ops on first boot (verified against Percona MongoDB 8.0):

| # | Operation      | Why MongoDB calls it                                       |
|---|----------------|------------------------------------------------------------|
| 1 | `Register`     | Uploads an existing 32-byte master key to the KMIP server  |
| 2 | `Activate`     | Transitions the key to the `Active` state                  |
| 3 | `GetAttributes`| Polls key state / attributes (background `KeyStateMonitor`)|

Confirm by inspecting the server's audit log after first boot:

```
docker cp kmip-server:/data/kmip.db /tmp/kmip.db
sqlite3 /tmp/kmip.db "SELECT id, operation, client_id, status FROM audit_log;"
```

Expected:
```
1|Register|mongo-client|success
2|Activate|mongo-client|success
3|GetAttributes|mongo-client|success
```

> Note: Percona MongoDB generates the key client-side and uploads it via
> KMIP `Register` — the opposite direction from server-side `Create`.
> Both paths exercise the same mTLS + TTLV payload handling.
>
> You will see one stray `KMIP session failed: malformed response` warning
> in the Mongo log as the `KeyStateMonitor` racing Activate polls a key
> that's still finalizing. The main encryption-at-rest handshake is
> unaffected — Mongo continues to run and serves reads/writes normally.

## Verify

In another terminal, connect to MongoDB and write something:

```
docker exec -it kmip-mongo mongosh
> db.test.insertOne({ hello: "kmip" })
> db.test.find()
```

If that returns the document, WiredTiger successfully decrypted its
keystore using a key fetched from our KMIP server.

## Success criteria

- [x] Both containers reach `Up` state (no crash loop)
- [x] KMIP audit log shows `Register`, `Activate`, `GetAttributes` all
      `success` with `client_id=mongo-client`
- [x] `mongosh --quiet --eval "db.runCommand({ping:1})"` returns `{ ok: 1 }`
- [x] `db.test.insertOne(...)` and `db.test.find()` round-trip a document

## Shut down

```
docker compose down          # keeps encrypted data + KMIP DB
docker compose down -v       # wipes everything (fresh demo)
```

## Layout

```
demos/kmip-mongo/
  docker-compose.yml         # orchestration
  README.md                  # this file
  mongo/
    mongod.conf              # enableEncryption + KMIP settings
  scripts/
    generate-certs.sh        # CA + server + client PEMs (idempotent)
```

Certs and persistent data live in named Docker volumes (`certs`, `kmip_data`,
`mongo_data`) — nothing is written outside the volume, and nothing is
committed to the repo.

## Constraints

- **No PyKMIP.** This demo runs entirely against the Cyphera server.
- **No vendor software.** Percona MongoDB is the only external dependency;
  everything else is built from the repo.
- **Self-contained.** `docker compose up` is enough.
