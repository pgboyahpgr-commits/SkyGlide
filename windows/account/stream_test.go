package main

import (
	"strings"
	"testing"
)

func TestRequiresCompleteText(t *testing.T) {
	part := "data: {\"type\":\"response.output_text.delta\",\"delta\":\"Hello\"}\n\n"
	if text, err := stream(strings.NewReader(part + "data: {\"type\":\"response.completed\"}\n")); err != nil || text != "Hello" {
		t.Fatal("valid stream not returned")
	}
	for _, event := range []string{"", "data: {\"type\":\"response.failed\"}\n", "data: {\"type\":\"response.incomplete\"}\n"} {
		if text, err := stream(strings.NewReader(part + event)); err == nil || text != "" {
			t.Fatal("incomplete reply returned")
		}
	}
}
