#!/usr/bin/env bash
# Source after defining run(node, command...). Same FRR setup/oracle for all flows.
for node in a b; do
  for attempt in $(seq 1 40); do
    if run "$node" ip link show eth1 >/dev/null 2>&1; then break; fi
    sleep 0.5
  done
  run "$node" ip link show eth1 >/dev/null
  run "$node" sh -c 'touch /etc/frr/bgpd.conf /etc/frr/frr.conf /etc/frr/vtysh.conf; chown frr:frr /etc/frr/bgpd.conf /etc/frr/frr.conf /etc/frr/vtysh.conf; chmod 640 /etc/frr/bgpd.conf /etc/frr/frr.conf /etc/frr/vtysh.conf; /usr/lib/frr/bgpd -d -A 127.0.0.1 >/tmp/bgpd-start.log 2>&1 </dev/null &'
  for attempt in $(seq 1 20); do
    if run "$node" sh -c 'test -S /var/run/frr/bgpd.vty' >/dev/null 2>&1; then break; fi
    sleep 0.25
  done
  run "$node" sh -c 'test -S /var/run/frr/bgpd.vty'
done

run a ip addr add 10.34.0.1/30 dev eth1
run b ip addr add 10.34.0.2/30 dev eth1
run a ip link set eth1 up
run b ip link set eth1 up
run a ip addr add 10.34.91.1/32 dev lo
run b ip addr add 10.34.91.2/32 dev lo
run a vtysh -c 'configure terminal' -c 'router bgp 65001' -c 'no bgp ebgp-requires-policy' -c 'neighbor 10.34.0.2 remote-as 65002' -c 'address-family ipv4 unicast' -c 'network 10.34.91.1/32'
run b vtysh -c 'configure terminal' -c 'router bgp 65002' -c 'no bgp ebgp-requires-policy' -c 'neighbor 10.34.0.1 remote-as 65001' -c 'address-family ipv4 unicast' -c 'network 10.34.91.2/32'

for attempt in $(seq 1 60); do
  if run a ip route get 10.34.91.2 2>/dev/null | grep -q 'via 10.34.0.2'; then break; fi
  sleep 0.5
done
run a vtysh -c 'show bgp ipv4 unicast summary'
route=$(run a ip route get 10.34.91.2)
printf '%s\n' "$route"
grep -q 'via 10.34.0.2' <<<"$route"
run a ping -I 10.34.91.1 -c 3 -W 2 10.34.91.2
echo 'CONTRACT_OK'
