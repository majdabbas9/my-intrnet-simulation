from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, List, Tuple

# ---------- Data models ----------

Mac = str   # e.g. "aa:bb:cc:dd:ee:ff"
Ip  = str   # e.g. "10.0.0.1"


@dataclass
class EthernetFrame:
    dst_mac: Mac
    src_mac: Mac
    eth_type: int         # 0x0800 IPv4, 0x0806 ARP (later)
    payload: bytes        # raw payload for now


@dataclass
class IPv4Packet:
    src_ip: Ip
    dst_ip: Ip
    ttl: int
    protocol: int
    payload: bytes


@dataclass
class Interface:
    name: str
    mac: Mac
    ip: Ip
    mask_len: int


@dataclass
class Route:
    prefix_ip: Ip          # network address like "10.0.0.0"
    prefix_len: int        # mask length like 24
    out_if: str            # interface name
    next_hop_ip: Optional[Ip] = None  # None => direct delivery


# ---------- Router core ----------

class Router:
    def __init__(self) -> None:
        self.interfaces: Dict[str, Interface] = {}
        self.routes: List[Route] = []

    def add_interface(self, iface: Interface) -> None:
        self.interfaces[iface.name] = iface

    def add_route(self, route: Route) -> None:
        self.routes.append(route)

    def receive(self, frame: EthernetFrame, in_if: str) -> None:
        """Entry point: router receives an Ethernet frame on interface in_if."""
        iface = self.interfaces[in_if]

        # TODO Step 2: L2 acceptance check (is frame for us / broadcast?)
        # For now assume it is.

        if frame.eth_type == 0x0800:
            pkt = self.parse_ipv4(frame.payload)
            self.handle_ipv4(pkt, in_if=in_if)
        else:
            # ignore everything else for now
            return

    def parse_ipv4(self, raw: bytes) -> IPv4Packet:
        """Parse raw bytes into an IPv4Packet.
        For now this can be a placeholder that you manually construct in tests.
        """
        raise NotImplementedError

    def handle_ipv4(self, pkt: IPv4Packet, in_if: str) -> None:
        """Core L3 logic: route/forward/drop."""
        # TODO Step 3: if packet is to router itself, handle locally (drop for now)
        if in_if in self.interfaces:
            return "in the router"
        if IPv4Packet.ttl == 0:
            return "droping this packet"
        IPv4Packet.ttl -= 1
        new_Route = self.route_lookup(pkt.dst_ip)
        old_mac = self.interfaces[in_if].mac
        new_mac = None
        raise NotImplementedError

    def route_lookup(self, dst_ip: Ip) -> Optional[Route]:
        """Return the best route for dst_ip (longest prefix match later)."""
        raise NotImplementedError
