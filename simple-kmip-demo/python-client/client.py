#!/usr/bin/env python3
"""Python KMIP client demo — uses PyKMIP to talk to our KMIP server."""

import os
import sys
import time
import logging

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger(__name__)

def main():
    host = os.environ.get("KMIP_HOST", "kmip-server")
    port = int(os.environ.get("KMIP_PORT", "5696"))
    cert = os.environ.get("KMIP_CLIENT_CERT", "/certs/client.pem")
    key = os.environ.get("KMIP_CLIENT_KEY", "/certs/client-key.pem")
    ca = os.environ.get("KMIP_CA_CERT", "/certs/ca.pem")

    log.info(f"[Python Client] Connecting to KMIP server at {host}:{port}")

    from kmip.services.kmip_client import ProxyKmipClient
    from kmip import enums

    # Wait for server.
    client = None
    for i in range(30):
        try:
            c = ProxyKmipClient(
                hostname=host,
                port=port,
                cert=cert,
                key=key,
                ca=ca,
            )
            c.open()
            client = c
            break
        except Exception as e:
            log.info(f"[Python Client] Waiting for server... ({e})")
            time.sleep(2)

    if client is None:
        log.error("[Python Client] Could not connect to KMIP server")
        sys.exit(1)

    log.info("[Python Client] Connected!")

    # Create a key.
    key_name = f"python-demo-key-{int(time.time())}"
    try:
        uid = client.create(
            algorithm=enums.CryptographicAlgorithm.AES,
            length=256,
            name=key_name,
            cryptographic_usage_mask=[
                enums.CryptographicUsageMask.ENCRYPT,
                enums.CryptographicUsageMask.DECRYPT,
            ],
        )
        log.info(f"[Python Client] Created AES-256 key: UID={uid} name={key_name}")
    except Exception as e:
        log.error(f"[Python Client] Create failed: {e}")
        client.close()
        sys.exit(1)

    # Loop: fetch key, show it, sleep.
    while True:
        try:
            # Activate key first (required for Get in some servers).
            try:
                client.activate(uid)
                log.info(f"[Python Client] Activated key {uid}")
            except Exception:
                pass  # Already active.

            # Get key.
            key_obj = client.get(uid)
            material = key_obj.value
            log.info(
                f"[Python Client] Fetched key {key_name}: "
                f"{len(material)} bytes [{material[:8].hex()}...]"
            )

            # Create a temp key to show activity.
            temp_name = f"python-temp-{int(time.time() * 1000)}"
            temp_uid = client.create(
                algorithm=enums.CryptographicAlgorithm.AES,
                length=128,
                name=temp_name,
                cryptographic_usage_mask=[
                    enums.CryptographicUsageMask.ENCRYPT,
                    enums.CryptographicUsageMask.DECRYPT,
                ],
            )
            log.info(f"[Python Client] Created temp key: UID={temp_uid}")

        except Exception as e:
            log.error(f"[Python Client] Error: {e}")

        time.sleep(20)


if __name__ == "__main__":
    main()
