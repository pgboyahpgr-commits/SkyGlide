package main

import (
	"net/http/httptest"
	"testing"
)

func TestBrowserReturn(t *testing.T) {
	const host = "127.0.0.1:60411"
	for _, tt := range []struct {
		url, client string
		ok          bool
	}{
		{"/auth/callback?state=s&code=c&client_id=new", "", true},
		{"/auth/callback?state=s&code=c", "registered", true},
		{"/auth/callback?state=s&error=access_denied", "", true},
		{"/auth/callback?state=s&code=c", "", false},
		{"/auth/callback?state=s&code=c&client_id=other", "registered", false},
		{"/auth/callback?state=s&code=c&client_id=a&client_id=b", "", false},
		{"/auth/callback?state=s&code=c&code=x", "registered", false},
		{"/auth/callback?state=s&state=s&code=c", "registered", false},
		{"/auth/callback?state=z&code=c", "registered", false},
		{"/auth/callback?state=s&code=c&error=cancel", "registered", false},
	} {
		r := httptest.NewRequest("GET", tt.url, nil)
		r.Host = host
		if _, ok := callbackQuery(r, host, "s", tt.client); ok != tt.ok {
			t.Errorf("unexpected callback decision: %s", tt.url)
		}
		if _, ok := callbackQuery(r, "localhost", "s", tt.client); ok {
			t.Error("wrong host accepted")
		}
	}
}
func TestPlanPermission(t *testing.T) {
	p := profile{Access: "sample", Client: "test", Subject: "example"}
	for _, s := range []string{"", "openid profile", "chatgpt.tokens.use.direct.other"} {
		p.Scope = s
		if p.sharing() {
			t.Fatal("identity is insufficient")
		}
	}
	p.Scope = "openid chatgpt.tokens.use.direct offline_access"
	if !p.sharing() {
		t.Fatal("missing direct plan access")
	}
	p.Access = ""
	if p.sharing() {
		t.Fatal("no grant after logout")
	}
}
