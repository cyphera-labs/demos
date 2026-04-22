#!/bin/sh
# Generate a self-contained PKI for the KMIP + Mongo demo.
#
# Outputs (all under /certs):
#   ca.pem, ca-key.pem            — demo CA
#   server.pem, server-key.pem    — KMIP server cert, CN = "kmip" (matches
#                                   compose service name used for TLS SNI)
#   client.pem, client-key.pem    — mTLS client cert used by MongoDB
#   mongo-client.pem              — combined cert+key PEM (Mongo requires
#                                   cert and key in one file)
#
# Re-running is a no-op once certs exist.

set -e

if [ -f /certs/server.pem ] && [ -f /certs/mongo-client.pem ]; then
  echo "Certs already present in /certs — skipping generation."
  exit 0
fi

echo "Generating KMIP demo certificates..."

# CA
openssl req -x509 -newkey rsa:4096 -days 365 -nodes \
  -keyout /certs/ca-key.pem -out /certs/ca.pem \
  -subj "/CN=kmip-demo-ca" 2>/dev/null

# Server cert — CN = "kmip" so it matches the compose service hostname
openssl req -newkey rsa:2048 -nodes \
  -keyout /certs/server-key.pem -out /tmp/server.csr \
  -subj "/CN=kmip" 2>/dev/null

cat > /tmp/server-ext.cnf <<'EOF'
subjectAltName=DNS:kmip,DNS:localhost,IP:127.0.0.1
extendedKeyUsage=serverAuth
EOF

openssl x509 -req -in /tmp/server.csr \
  -CA /certs/ca.pem -CAkey /certs/ca-key.pem -CAcreateserial \
  -out /certs/server.pem -days 365 \
  -extfile /tmp/server-ext.cnf 2>/dev/null

# Client cert — used by MongoDB to authenticate to the KMIP server
openssl req -newkey rsa:2048 -nodes \
  -keyout /certs/client-key.pem -out /tmp/client.csr \
  -subj "/CN=mongo-client" 2>/dev/null

cat > /tmp/client-ext.cnf <<'EOF'
extendedKeyUsage=clientAuth
EOF

openssl x509 -req -in /tmp/client.csr \
  -CA /certs/ca.pem -CAkey /certs/ca-key.pem -CAcreateserial \
  -out /certs/client.pem -days 365 \
  -extfile /tmp/client-ext.cnf 2>/dev/null

# Percona / MongoDB KMIP config expects a single PEM with cert + key.
cat /certs/client.pem /certs/client-key.pem > /certs/mongo-client.pem


# Demo certs live in an isolated Docker volume — readable by every
# container in the stack regardless of their UID (the KMIP server runs as
# 65532, MongoDB runs as 1001). Do NOT copy this perm scheme to prod.
chmod 644 /certs/*.pem

echo "Certs generated in /certs"
