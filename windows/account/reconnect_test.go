package main

import (
	"io"
	"net/http"
	"net/url"
	"strings"
	"testing"
)

// Use the actual random loopback listener. No outbound request, account or token.
func TestReconnectDeclined(t *testing.T) {
	p := profile{Host: "urn:uuid:sample", Client: "registered", Subject: "first", Access: "original"}
	defer func() {
		if msg := failureNotice(recover()); !strings.Contains(msg, "declined") {
			t.Fatal(msg)
		}
		if p.Access != "original" || p.sharing() {
			t.Fatal("changed account after rejected consent")
		}
	}()
	p.connect(func(link string) {
		u, err := url.Parse(link)
		if err != nil {
			t.Fatal(err)
		}
		q := u.Query()
		if u.Host != "auth.openai.com" || q.Get("client_id") != "registered" || q.Has("agent_name_hint") || !strings.Contains(q.Get("scope"), "chatgpt.tokens.use.direct") || q.Get("code_challenge_method") != "S256" {
			t.Fatal("incorrect request")
		}
		for _, state := range []string{"other", q.Get("state")} {
			resp, err := http.Get(q.Get("redirect_uri") + "?error=access_denied&state=" + url.QueryEscape(state))
			if err != nil {
				t.Fatal(err)
			}
			data, _ := io.ReadAll(resp.Body)
			resp.Body.Close()
			if (resp.StatusCode == 200) != (state == q.Get("state")) || strings.Contains(string(data), q.Get("state")) {
				t.Fatal("unsafe callback")
			}
		}
	})
}
func TestAccountErrors(t *testing.T) {
	if strings.Contains(failureNotice(io.ErrUnexpectedEOF), "EOF") || httpNotice(401) == httpNotice(403) || httpNotice(429) == httpNotice(500) {
		t.Fatal("wrong notice")
	}
}
