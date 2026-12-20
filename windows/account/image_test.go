package main

import (
	"strings"
	"testing"
)

func TestWindowInput(t *testing.T) {
	q := request{Text: "Describe this chart"}
	if c, e := userContent(q); e != nil || c != q.Text {
		t.Fatal("unexpected attachment")
	}
	for _, img := range []string{"https://example.com/x", "bXk=", "/9j/AA==", strings.Repeat("a", 1900001)} {
		q.Image = img
		if _, e := userContent(q); e == nil {
			t.Fatal("invalid image accepted")
		}
	}
	q.Image = "/9j/2Q=="
	c, e := userContent(q)
	if e != nil {
		t.Fatal(e)
	}
	parts := c.([]map[string]string)
	if len(parts) != 2 || parts[0]["text"] != q.Text || parts[1]["image_url"] != "data:image/jpeg;base64,"+q.Image {
		t.Fatal(parts)
	}
}
