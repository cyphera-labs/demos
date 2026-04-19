#!/usr/bin/env python3
"""Python KMIP client demo — uses PyKMIP (KMIPProxy) to talk to our KMIP server."""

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

    from kmip.services.kmip_client import KMIPProxy
    from kmip import enums
    from kmip.core import objects, primitives, attributes
    from kmip.core.factories import attributes as attr_factory

    # Wait for server.
    client = None
    for i in range(30):
        try:
            c = KMIPProxy(
                host=host,
                port=port,
                certfile=cert,
                keyfile=key,
                ca_certs=ca,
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

    # Create an AES-256 key using the low-level KMIPProxy API.
    try:
        result = client.create(
            object_type=enums.ObjectType.SYMMETRIC_KEY,
            template_attribute=None,
        )
        uid = result.uuid.value if hasattr(result.uuid, 'value') else str(result.uuid)
        log.info(f"[Python Client] Created key: UID={uid}")
    except Exception as e:
        log.error(f"[Python Client] Create failed: {e}")
        client.close()
        sys.exit(1)

    # Loop: get key every 20s.
    while True:
        try:
            result = client.get(uid=uid)
            if hasattr(result, 'secret') and result.secret is not None:
                log.info(f"[Python Client] Got key UID={uid} — has secret object")
            elif hasattr(result, 'uuid'):
                log.info(f"[Python Client] Got response for UID={uid}")
            else:
                log.info(f"[Python Client] Got result: {type(result)}")
        except Exception as e:
            log.error(f"[Python Client] Get error: {e}")

        # Create a temp key to show activity.
        try:
            temp = client.create(
                object_type=enums.ObjectType.SYMMETRIC_KEY,
                template_attribute=None,
            )
            temp_uid = temp.uuid.value if hasattr(temp.uuid, 'value') else str(temp.uuid)
            log.info(f"[Python Client] Created temp key: UID={temp_uid}")
        except Exception as e:
            log.error(f"[Python Client] Create temp error: {e}")

        time.sleep(20)


if __name__ == "__main__":
    main()
