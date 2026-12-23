package iso4217

// The `withdrawn_format` group of tests/cross_language_consistency.json (2.0.0 C10, owner decision P3): a withdrawn code
// whose symbol is nil formats with its code in the symbol's place (README). The same group is read by the Python,
// JavaScript and Rust suites.

import (
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

func TestWithdrawnFormatFixture(t *testing.T) {
	raw, err := os.ReadFile(filepath.Join("..", "..", "tests", "cross_language_consistency.json"))
	if err != nil {
		t.Fatal(err)
	}
	var fixture struct {
		Group *struct {
			Format []struct {
				Code      string  `json:"code"`
				Amount    float64 `json:"amount"`
				Formatted string  `json:"formatted"`
			} `json:"format"`
		} `json:"withdrawn_format"`
	}
	if err := json.Unmarshal(raw, &fixture); err != nil {
		t.Fatal(err)
	}
	if fixture.Group == nil || len(fixture.Group.Format) == 0 {
		t.Fatal("tests/cross_language_consistency.json has no withdrawn_format group")
	}
	r := testRegistry(t)
	for _, v := range fixture.Group.Format {
		c := r.Withdrawn(v.Code)
		if c == nil {
			t.Fatalf("Withdrawn(%q) returned nil", v.Code)
		}
		if c.Symbol != nil {
			t.Errorf("%s.Symbol = %q, want nil", v.Code, *c.Symbol)
		}
		if got := c.Format(v.Amount); got != v.Formatted {
			t.Errorf("%s.Format(%v) = %q, expected %q", v.Code, v.Amount, got, v.Formatted)
		}
	}
}
