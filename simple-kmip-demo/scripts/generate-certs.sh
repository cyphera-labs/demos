#!/bin/sh
set -e

if [ -f /certs/server.pem ]; then
  echo "Certs already exist, skipping"
  exit 0
fi

echo "Generating mTLS certificates..."

# CA
openssl req -x509 -newkey rsa:2048 -keyout /certs/ca-key.pem \
  -out /certs/ca.pem -days 365 -nodes -subj "/CN=Demo-CA" 2>/dev/null

# Server cert
openssl req -newkey rsa:2048 -keyout /certs/server-key.pem \
  -out /tmp/server.csr -nodes -subj "/CN=kmip-server" 2>/dev/null

echo "subjectAltName=DNS:kmip-server,DNS:localhost,IP:127.0.0.1" > /tmp/server-ext.cnf
openssl x509 -req -in /tmp/server.csr \
  -CA /certs/ca.pem -CAkey /certs/ca-key.pem \
  -CAcreateserial -out /certs/server.pem -days 365 \
  -extfile /tmp/server-ext.cnf 2>/dev/null

# Client cert
openssl req -newkey rsa:2048 -keyout /certs/client-key.pem \
  -out /tmp/client.csr -nodes -subj "/CN=demo-client" 2>/dev/null

echo "extendedKeyUsage=clientAuth" > /tmp/client-ext.cnf
openssl x509 -req -in /tmp/client.csr \
  -CA /certs/ca.pem -CAkey /certs/ca-key.pem \
  -CAcreateserial -out /certs/client.pem -days 365 \
  -extfile /tmp/client-ext.cnf 2>/dev/null

chmod 644 /certs/*.pem
echo "Done — certs in /certs/"
