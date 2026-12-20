package main

import (
	"strings"
	"testing"
)

func TestRequiresCompleteText(t *testing.T) {
	part := "data: {\"type\":\"response.output_text.delta\",\"delta\":\"Hello\"}\n\n"
	complete := `data: {"type":"response.completed","response":{"status":"completed","output":[{"type":"reasoning"},{"type":"message","role":"assistant","status":"completed","content":[{"type":"output_text","text":"Hello"}]}]}}` + "\n"
	for _, data := range []string{complete, part + complete} {
		if text, err := stream(strings.NewReader(data)); err != nil || text != "Hello" {
			t.Fatal("missing final answer")
		}
	}
	for _, event := range []string{"", `data: {"type":"response.completed"}`, `data: {"type":"response.failed"}`,
		strings.Replace(complete, "Hello", "No", 1), strings.ReplaceAll(complete, `"completed"`, `"incomplete"`),
		strings.Replace(complete, "output_text", "refusal", 1), strings.Replace(complete, "assistant", "user", 1)} {
		if text, err := stream(strings.NewReader(part + event)); err == nil || text != "" {
			t.Fatal("unverified reply returned")
		}
	}
}
