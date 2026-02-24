from prometheus_client import start_http_server, Gauge
import subprocess
import time

# Metrics
sent = Gauge('wireguard_sent_bytes', 'Bytes sent to peer', ['peer'])
received = Gauge('wireguard_received_bytes', 'Bytes received from peer', ['peer'])
handshake = Gauge('wireguard_handshake', 'Last handshake timestamp', ['peer'])


def collect():
    result = subprocess.run(
        ['wg', 'show', 'all', 'dump'],
        capture_output=True, text=True
    )
    for line in result.stdout.strip().split('\n'):
        parts = line.split('\t')
        if len(parts) >= 8:
            try:
                peer = parts[1][:16]
                handshake.labels(peer=peer).set(float(parts[5]))
                received.labels(peer=peer).set(float(parts[6]))
                sent.labels(peer=peer).set(float(parts[7]))
            except Exception:
                pass


if __name__ == "__main__":
    start_http_server(9586)
    print("WG Exporter running on port 9586")
    while True:
        collect()
        time.sleep(15)
