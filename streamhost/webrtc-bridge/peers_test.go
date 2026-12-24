package main

import (
	"bytes"
	"encoding/json"
	"net"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"github.com/pion/webrtc/v4"
)

func testNets(t *testing.T, tunnel, lan, public string) peerNets {
	t.Helper()
	nets, err := parsePeerNets(tunnel, lan, public)
	if err != nil {
		t.Fatal(err)
	}
	return nets
}

func TestParsePeerNets(t *testing.T) {
	for _, bad := range [][3]string{
		{"", "", "203.0.113.7"},
		{"198.51.100.0", "", ""},
		{"0.0.0.0/0", "", ""},
		{"", "2001:db8::/32", ""},
		{"198.51.100.0/24", "", "kernelhive.example"},
	} {
		if _, err := parsePeerNets(bad[0], bad[1], bad[2]); err == nil {
			t.Errorf("accepted %q", bad)
		}
	}
	nets := testNets(t, "198.51.100.3/24", "192.0.2.0/24", "")
	for address, want := range map[string]bool{
		"198.51.100.1": true, "192.0.2.77": true, "::ffff:192.0.2.77": true,
		"203.0.113.9": false, "127.0.0.1": false, "10.99.0.1": false, "2001:db8::1": false,
	} {
		if got := nets.acceptsPeer(net.ParseIP(address)); got != want {
			t.Errorf("acceptsPeer(%s) = %v, want %v", address, got, want)
		}
	}
	if nets.acceptsPeer(nil) {
		t.Error("accepted an empty address")
	}
}

const candidateLine = "candidate:1 1 udp 2130706431 192.0.2.50 40000 typ host"

func TestOfferCandidatesAreRemoved(t *testing.T) {
	head := "v=0\r\no=- 1 1 IN IP4 0.0.0.0\r\ns=-\r\nt=0 0\r\n"
	media := "m=video 9 UDP/TLS/RTP/SAVPF 96\r\nc=IN IP4 0.0.0.0\r\na=mid:0\r\na=ice-ufrag:abcd\r\n"
	refused := map[string]bool{"bare CR": true, "CR in a value": true}
	for name, offer := range map[string]string{
		"session level": head + "a=" + candidateLine + "\r\n" + media,
		"media level":   head + media + "a=" + candidateLine + "\r\na=rtcp-mux\r\n",
		"bare CR":       head + media + "\ra=" + candidateLine + "\r\n",
		"LF only":       strings.ReplaceAll(head+media+"a="+candidateLine+"\r\n", "\r\n", "\n"),
		"CR in a value": head + media + "a=x:y\ra=" + candidateLine + "\r\n",
		"mDNS name":     head + media + "a=candidate:1 1 udp 1 name.local 40000 typ host\r\n",
	} {
		out, err := withoutCandidates(offer)
		if (err != nil) != refused[name] {
			t.Errorf("%s: err = %v", name, err)
		}
		if err != nil {
			continue
		}
		if strings.Contains(out, "candidate:") {
			t.Errorf("%s: a candidate survived in %q", name, out)
		}
		if !strings.Contains(out, "a=ice-ufrag:abcd") || !strings.Contains(out, "a=mid:0") {
			t.Errorf("%s: other attributes were lost in %q", name, out)
		}
	}
	if _, err := withoutCandidates("not sdp"); err == nil {
		t.Error("accepted text that is not SDP")
	}
}

// offerTo posts an offer to a bridge that serves one station feed and returns
// the answer.
func offerTo(t *testing.T, server *httptest.Server, query, sdp string) string {
	t.Helper()
	body, _ := json.Marshal(offerRequest{Type: "offer", SDP: sdp})
	res, err := http.Post(server.URL+"/offer/win95"+query, "application/json", bytes.NewReader(body))
	if err != nil {
		t.Fatal(err)
	}
	defer res.Body.Close()
	var answer answerResponse
	if err := json.NewDecoder(res.Body).Decode(&answer); err != nil || res.StatusCode != 200 {
		t.Fatalf("offer: status %d, %v", res.StatusCode, err)
	}
	return answer.SDP
}

func testBridge(t *testing.T, nets peerNets) (*platform, *httptest.Server) {
	t.Helper()
	video := webrtc.RTPCodecCapability{
		MimeType: webrtc.MimeTypeH264, ClockRate: videoClockRate,
		SDPFmtpLine: "level-asymmetry-allowed=1;packetization-mode=1;profile-level-id=64001f",
	}
	audio := webrtc.RTPCodecCapability{MimeType: webrtc.MimeTypeOpus, ClockRate: 48000, Channels: 2}
	p := &platform{
		videoCodec: video, audioCodec: audio, mtu: 1188,
		inputDir: t.TempDir(), nets: nets, hubs: make(map[string]*hub),
	}
	bridgeEnd, stationEnd := net.Pipe()
	go func() {
		discard := make([]byte, 64)
		for {
			if _, err := stationEnd.Read(discard); err != nil {
				return
			}
		}
	}()
	p.hub("win95").setFeed(bridgeEnd)
	mux := http.NewServeMux()
	mux.HandleFunc("POST /offer/{tile}", p.handleOffer(mustAPI(options{}, nets, video, audio)))
	server := httptest.NewServer(mux)
	t.Cleanup(func() {
		server.Close()
		for _, s := range p.hub("win95").sessionSnapshot() {
			s.close()
		}
		stationEnd.Close()
	})
	return p, server
}

func testClient(t *testing.T) (*webrtc.PeerConnection, string) {
	t.Helper()
	pc, err := webrtc.NewPeerConnection(webrtc.Configuration{})
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { pc.Close() })
	for _, kind := range []webrtc.RTPCodecType{webrtc.RTPCodecTypeVideo, webrtc.RTPCodecTypeAudio} {
		if _, err := pc.AddTransceiverFromKind(kind, webrtc.RTPTransceiverInit{
			Direction: webrtc.RTPTransceiverDirectionRecvonly,
		}); err != nil {
			t.Fatal(err)
		}
	}
	offer, err := pc.CreateOffer(nil)
	if err != nil {
		t.Fatal(err)
	}
	done := webrtc.GatheringCompletePromise(pc)
	if err := pc.SetLocalDescription(offer); err != nil {
		t.Fatal(err)
	}
	<-done
	return pc, pc.LocalDescription().SDP
}

func hostAddress(t *testing.T) string {
	t.Helper()
	addrs, _ := net.InterfaceAddrs()
	for _, a := range addrs {
		if n, ok := a.(*net.IPNet); ok && n.IP.To4() != nil && n.IP.IsGlobalUnicast() {
			return n.IP.String()
		}
	}
	t.Skip("no IPv4 interface besides loopback")
	return ""
}

// The bridge never opens the conversation, not even with an accepted network.
func TestBridgeDoesNotContactOfferedCandidates(t *testing.T) {
	listener, err := net.ListenUDP("udp4", &net.UDPAddr{IP: net.IPv4(127, 0, 0, 1)})
	if err != nil {
		t.Fatal(err)
	}
	defer listener.Close()
	_, server := testBridge(t, testNets(t, "", "127.0.0.0/8", ""))
	_, offer := testClient(t)
	port := strings.TrimPrefix(listener.LocalAddr().String(), "127.0.0.1:")
	line := "a=candidate:9 1 udp 2130706431 127.0.0.1 " + port + " typ host\r\n"
	offerTo(t, server, "", strings.Replace(offer, "a=mid:0\r\n", "a=mid:0\r\n"+line, 1))
	_ = listener.SetReadDeadline(time.Now().Add(1500 * time.Millisecond))
	if n, from, err := listener.ReadFromUDP(make([]byte, 1500)); err == nil {
		t.Fatalf("got %d bytes from %s", n, from)
	}
}

func TestBrowserConnectsAndAnswerNamesOnlyItsAddress(t *testing.T) {
	host := hostAddress(t)
	const public = "203.0.113.7"
	p, server := testBridge(t, testNets(t, "", host+"/32", public))

	_, offer := testClient(t)
	answer := offerTo(t, server, "", offer)
	if strings.Contains(answer, host) || !strings.Contains(answer, " "+public+" ") {
		t.Errorf("the public answer must name %s only:\n%s", public, answer)
	}

	pc, offer := testClient(t)
	answer = offerTo(t, server, "?via=lan", offer)
	if !strings.Contains(answer, " "+host+" ") {
		t.Fatalf("the LAN answer does not name the LAN address:\n%s", answer)
	}
	if err := pc.SetRemoteDescription(webrtc.SessionDescription{Type: webrtc.SDPTypeAnswer, SDP: answer}); err != nil {
		t.Fatal(err)
	}
	deadline := time.Now().Add(15 * time.Second)
	for p.hub("win95").connected.Load() == 0 {
		if time.Now().After(deadline) {
			t.Fatalf("never connected: %s", pc.ConnectionState())
		}
		time.Sleep(20 * time.Millisecond)
	}
}
