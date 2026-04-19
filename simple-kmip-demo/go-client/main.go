// Go KMIP client demo — creates keys, activates, fetches on a loop.
package main

import (
	"encoding/hex"
	"fmt"
	"log"
	"os"
	"time"

	kmip "github.com/cyphera-labs/kmip-go"
)

func main() {
	host := envOr("KMIP_HOST", "kmip-server")
	certFile := envOr("KMIP_CLIENT_CERT", "/certs/client.pem")
	keyFile := envOr("KMIP_CLIENT_KEY", "/certs/client-key.pem")
	caFile := envOr("KMIP_CA_CERT", "/certs/ca.pem")

	log.Println("[Go Client] Connecting to KMIP server at", host)

	// Wait for server to be ready.
	var client *kmip.KmipClient
	for i := 0; i < 30; i++ {
		c, err := kmip.NewClient(kmip.ClientOptions{
			Host:       host,
			Port:       5696,
			ClientCert: certFile,
			ClientKey:  keyFile,
			CACert:     caFile,
		})
		if err == nil {
			_, locErr := c.Locate("test-connectivity")
			if locErr == nil {
				client = c
				break
			}
			c.Close()
		}
		log.Println("[Go Client] Waiting for server...")
		time.Sleep(2 * time.Second)
	}
	if client == nil {
		log.Fatal("[Go Client] Could not connect to KMIP server")
	}
	defer client.Close()

	log.Println("[Go Client] Connected!")

	// Create and activate a key.
	keyName := fmt.Sprintf("go-demo-key-%d", time.Now().Unix())
	created, err := client.Create(keyName, kmip.AlgorithmAES, 256)
	if err != nil {
		log.Fatalf("[Go Client] Create failed: %v", err)
	}
	log.Printf("[Go Client] Created AES-256 key: UID=%s name=%s", created.UniqueIdentifier, keyName)

	if err := client.Activate(created.UniqueIdentifier); err != nil {
		log.Printf("[Go Client] Activate error: %v", err)
	} else {
		log.Printf("[Go Client] Activated key UID=%s", created.UniqueIdentifier)
	}

	// Loop: fetch key, create + activate more, sleep.
	for {
		material, err := client.FetchKey(keyName)
		if err != nil {
			log.Printf("[Go Client] FetchKey error: %v", err)
		} else {
			log.Printf("[Go Client] Fetched key %s: %d bytes [%s...]",
				keyName, len(material), hex.EncodeToString(material)[:16])
		}

		// Create and activate a temp key.
		tempName := fmt.Sprintf("go-temp-%d", time.Now().UnixMilli())
		temp, err := client.Create(tempName, kmip.AlgorithmAES, 128)
		if err != nil {
			log.Printf("[Go Client] Create temp key error: %v", err)
		} else {
			log.Printf("[Go Client] Created temp key: UID=%s", temp.UniqueIdentifier)
			if err := client.Activate(temp.UniqueIdentifier); err != nil {
				log.Printf("[Go Client] Activate temp error: %v", err)
			} else {
				log.Printf("[Go Client] Activated temp key UID=%s", temp.UniqueIdentifier)
			}
		}

		time.Sleep(20 * time.Second)
	}
}

func envOr(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}
