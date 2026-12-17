# Task: give direct SSH access over the IITG VPN to two lab servers

You are an agent helping fix remote access to two lab machines at IIT Guwahati. Diagnose the problem and
propose (or, where you have the rights, apply) a fix. No passwords are in this file. Ask the operator for them if
you need them.

## Goal

From an off-campus laptop connected to the IITG VPN, `ssh <user>@172.16.116.31` and `ssh <user>@172.16.116.6`
should work directly, without hopping through another machine.

## Machines

| Name | Address | Notes |
|---|---|---|
| Laptop (off campus) | VPN address 172.18.18.2 (pool presumably 172.18.0.0/16) | macOS, VPN via `openfortivpn` (FortiGate SSL-VPN, gateway 14.139.196.11) |
| GPU login node | `gpu.iitg.ac.in` = 172.17.0.170 | Reachable over VPN ✅ |
| avslab | 172.16.116.31 | Ubuntu 24.04, account has sudo, has normal internet (GitHub/HTTPS works) |
| formal | 172.16.116.6 | Ubuntu 22.04, shared lab account, **no** direct internet (TLS to github.com is intercepted) |

## Observations (as of 2026-12-16)

1. VPN is up: the route to 172.16.116.x goes through `ppp0`. Campus host 172.17.1.1 answers ping and TCP/53.
2. `gpu.iitg.ac.in` (172.17.0.170) is reachable: traceroute = 172.18.18.2 → 192.168.193.2 → 172.17.0.170.
3. 172.16.116.6 and 172.16.116.31: ping and TCP/22 **time out**. Traceroute:
   `172.18.18.2 → 192.168.193.2 → 172.17.1.224 → * * *` (nothing after 172.17.1.224).
4. **From the GPU login node (172.17.0.170), TCP/22 to 172.16.116.6 and 172.16.116.31 works.** SSH through
   it as a jump host (`ssh -J ...`) succeeds for both servers.
5. Ruled out:
   - A duplicate `openfortivpn` process (killed; one instance now).
   - Cloudflare WARP also runs on the laptop (utun4, 172.16.0.2/32), but the 172.16.116.x routes still go via `ppp0`.

Our reading: campus hosts can reach the lab subnet 172.16.116.0/24, but traffic from the VPN pool can't.
Possible causes, not yet told apart:
- (a) A campus firewall/ACL at or after 172.17.1.224 blocks VPN-pool sources.
- (b) The lab subnet's router has no return route to 172.18.0.0/16.
- (c) Host firewalls on the servers allow only campus ranges.

## What to do

1. **Tell the causes apart.** On avslab (sudo available):
   - `sudo ufw status verbose`, `sudo iptables -S`, `sudo nft list ruleset`. Do they drop 172.18.0.0/16?
   - `sudo tcpdump -ni any 'tcp port 22 and net 172.18.0.0/16'` while the laptop runs `ssh <user>@172.16.116.31`.
     - SYNs arrive: the server or the return path is the problem. Check `ip route get 172.18.18.2`, and whether
       replies leave on the default gateway.
     - Nothing arrives: the block is in the campus network, so it's cause (a) or (b).
2. **Propose the least invasive fix for the cause found:**
   - Host firewall: allow TCP/22 from the VPN pool.
   - Campus ACL or route: draft a short, precise request to the lab in-charge / Computer Centre network team.
     Include source pool, destinations, port, and justification (research compute for a BTech thesis).
   - If an institutional fix isn't possible, evaluate alternatives and state the policy implications of each.
     For example: an overlay VPN on avslab (Tailscale/ZeroTier, outbound-only), a persistent reverse SSH tunnel,
     or a permanent jump host. Any of these needs the lab in-charge's approval.
3. **Don't:**
   - Change the network configuration of the GPU cluster or of other users' services.
   - Open ports to the internet.
   - Store credentials in files.
   - Disable firewalls entirely.

## Expected output

A short report with:
- The cause, and the evidence for it (command output).
- The fix you applied or recommend, with exact commands or the exact request text.
- How to verify it from the laptop: `nc -z -G 5 172.16.116.31 22`, then `ssh <user>@172.16.116.31`.
- Any risks.
