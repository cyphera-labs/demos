#!/bin/sh
set -e

# Skip if certs already exist
if [ -f /certs/server.pem ]; then
  echo "Certs already exist, skipping generation"
  exit 0
fi

echo "Generating mTLS certificates..."

# CA
openssl req -x509 -newkey rsa:2048 -keyout /certs/ca-key.pem \
  -out /certs/ca.pem -days 365 -nodes -subj "/CN=Cyphera-Demo-CA"

# Server cert
openssl req -newkey rsa:2048 -keyout /certs/server-key.pem \
  -out /certs/server.csr -nodes -subj "/CN=kmip-server"
openssl x509 -req -in /certs/server.csr \
  -CA /certs/ca.pem -CAkey /certs/ca-key.pem \
  -CAcreateserial -out /certs/server.pem -days 365 \
  -extfile <(printf "subjectAltName=DNS:kmip-server,DNS:localhost,IP:127.0.0.1")

# Client cert
openssl req -newkey rsa:2048 -keyout /certs/client-key.pem \
  -out /certs/client.csr -nodes -subj "/CN=demo-client"
openssl x509 -req -in /certs/client.csr \
  -CA /certs/ca.pem -CAkey /certs/ca-key.pem \
  -CAcreateserial -out /certs/client.pem -days 365 \
  -extfile <(printf "extendedKeyUsage=clientAuth")

chmod 644 /certs/*.pem
rm -f /certs/*.csr /certs/*.srl

echo "Certificates generated in /certs/"
ls -la /certs/
