#!/bin/bash
# =================================================
# VPN Auto Provisioning Script
# Generates WireGuard keypair and registers new peer
# =================================================

# Cleanup temp files
rm -f /tmp/client_priv.key /tmp/client_pub.key

# Generate keypair
wg genkey > /tmp/client_priv.key
wg pubkey < /tmp/client_priv.key > /tmp/client_pub.key

# Get public key
CLIENT_PUBKEY=$(cat /tmp/client_pub.key)

# Assign IP based on peer count
PEER_COUNT=$(wg show wg0 peers | wc -l)
NEW_IP="10.10.0.$((PEER_COUNT + 2))"

# Register peer to WireGuard
wg set wg0 peer $CLIENT_PUBKEY allowed-ips ${NEW_IP}/32
wg-quick save wg0

# Output for bot to parse
cat /tmp/client_priv.key
echo "---"
cat /tmp/client_pub.key
echo "---"
echo $NEW_IP

# Cleanup
rm -f /tmp/client_priv.key /tmp/client_pub.key
