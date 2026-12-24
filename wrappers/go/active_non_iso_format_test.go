package iso4217

// The `active_non_iso_format` group of tests/cross_language_consistency.json (2.0.0 R1, owner decision D2): an active
// or non_iso code whose symbol is nil formats with its code in the symbol's place, as a withdrawn one does. The same
// group is read by the Python, JavaScript and Rust suites.

import (
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

func TestActiveNonIsoFormatFixture(t *testing.T) {
	raw, err := os.ReadFile(filepath.Join("..", "..", "tests", "cross_language_consistency.json"))
	if err != nil {
		t.Fatal(err)
	}
	var fixture struct {
		Group *struct {
			Format []struct {
				Section   string  `json:"section"`
				Code      string  `json:"code"`
				Amount    float64 `json:"amount"`
				Formatted string  `json:"formatted"`
			} `json:"format"`
		} `json:"active_non_iso_format"`
	}
	if err := json.Unmarshal(raw, &fixture); err != nil {
		t.Fatal(err)
	}
	if fixture.Group == nil || len(fixture.Group.Format) == 0 {
		t.Fatal("tests/cross_language_consistency.json has no active_non_iso_format group")
	}
	r := testRegistry(t)
	for _, v := range fixture.Group.Format {
		var c *Currency
		switch v.Section {
		case "active":
			c = r.Active(v.Code)
		case "non_iso":
			c = r.NonISO(v.Code)
		default:
			t.Fatalf("%s: unknown section %q", v.Code, v.Section)
		}
		if c == nil {
			t.Fatalf("%s(%q) returned nil", v.Section, v.Code)
		}
		if c.Symbol != nil {
			t.Errorf("%s.Symbol = %q, want nil", v.Code, *c.Symbol)
		}
		if got := c.Format(v.Amount); got != v.Formatted {
			t.Errorf("%s.Format(%v) = %q, expected %q", v.Code, v.Amount, got, v.Formatted)
		}
	}
}
