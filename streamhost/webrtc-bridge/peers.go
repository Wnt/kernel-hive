// Who the bridge talks to, and which of its own addresses it names.
//
// The browser always speaks first: it gets the bridge's address from the
// answer and sends the first connectivity check, from which the bridge learns
// the peer (a peer-reflexive candidate). The candidates in an offer are
// therefore never needed, and the bridge does not use them. Peers are accepted
// from two networks only: the edge tunnel, where every relayed visitor appears
// as the edge's own tunnel address, and the box's LAN. Both come from flags
// that deploy/install-bridge.sh fills in on the box.
package main

import (
	"errors"
	"fmt"
	"net"
	"net/netip"
	"strings"

	"github.com/pion/sdp/v3"
)

type peerNets struct {
	tunnel   netip.Prefix
	lan      netip.Prefix
	publicIP netip.Addr
}

// parsePeerNets reads the -tunnel-net, -lan-net and -public-ip flags. Either
// network may be empty, but not both: a bridge that accepts nobody is a
// configuration mistake.
func parsePeerNets(tunnel, lan, publicIP string) (peerNets, error) {
	var nets peerNets
	for _, f := range []struct {
		name, value string
		to          *netip.Prefix
	}{{"-tunnel-net", tunnel, &nets.tunnel}, {"-lan-net", lan, &nets.lan}} {
		if f.value == "" {
			continue
		}
		prefix, err := netip.ParsePrefix(f.value)
		if err != nil || !prefix.Addr().Is4() || prefix.Bits() == 0 {
			return nets, fmt.Errorf("%s %q is not an IPv4 network", f.name, f.value)
		}
		*f.to = prefix.Masked()
	}
	if !nets.tunnel.IsValid() && !nets.lan.IsValid() {
		return nets, errors.New("one of -tunnel-net and -lan-net is required")
	}
	if publicIP != "" {
		addr, err := netip.ParseAddr(publicIP)
		if err != nil {
			return nets, fmt.Errorf("-public-ip %q is not an IP address", publicIP)
		}
		nets.publicIP = addr.Unmap()
	}
	return nets, nil
}

func (n peerNets) acceptsPeer(ip net.IP) bool {
	addr, ok := netip.AddrFromSlice(ip)
	if !ok {
		return false
	}
	addr = addr.Unmap()
	return n.tunnel.Contains(addr) || n.lan.Contains(addr)
}

// names reports whether an answer may carry this address of the bridge: the
// public one for everybody, the LAN one only for a visitor on the LAN.
func (n peerNets) names(address string, lanVisitor bool) bool {
	addr, err := netip.ParseAddr(address)
	if err != nil {
		return false
	}
	addr = addr.Unmap()
	return addr == n.publicIP || (lanVisitor && n.lan.Contains(addr))
}

// withoutCandidates returns the offer with every candidate removed. A carriage
// return is only ever half of a line end; elsewhere it would let two parsers
// see different lines, so such an offer is refused.
func withoutCandidates(offer string) (string, error) {
	if strings.Contains(strings.ReplaceAll(offer, "\r\n", "\n"), "\r") {
		return "", errors.New("offer has a stray carriage return")
	}
	return filterCandidates(offer, func(string) bool { return false })
}

// filterCandidates keeps the candidates whose address satisfies keep. It works
// on the parsed description, so it sees exactly the lines pion sees.
func filterCandidates(raw string, keep func(address string) bool) (string, error) {
	var desc sdp.SessionDescription
	if err := desc.UnmarshalString(raw); err != nil {
		return "", err
	}
	desc.Attributes = keepCandidates(desc.Attributes, keep)
	for _, m := range desc.MediaDescriptions {
		m.Attributes = keepCandidates(m.Attributes, keep)
	}
	out, err := desc.Marshal()
	return string(out), err
}

func keepCandidates(attrs []sdp.Attribute, keep func(address string) bool) []sdp.Attribute {
	kept := make([]sdp.Attribute, 0, len(attrs))
	for _, a := range attrs {
		if isCandidate(a) {
			// foundation component transport priority ADDRESS port typ ...
			fields := strings.Fields(a.Value)
			if len(fields) < 5 || !keep(fields[4]) {
				continue
			}
		}
		kept = append(kept, a)
	}
	return kept
}

func isCandidate(a sdp.Attribute) bool {
	return strings.EqualFold(strings.TrimSpace(a.Key), "candidate")
}
