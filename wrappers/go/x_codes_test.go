package iso4217

// The `x_codes` group of tests/cross_language_consistency.json (v2.0.0 B; ADR 0018 decision 1, ADR 0003 Amendment 1):
// List One's X-codes are active ISO codes. Every record is found by Currency and Active only, every field reads the
// value given (null as nil), a currency without a symbol formats with its code, and converting an amount whose minor unit
// is unknown returns ErrUnknownMinorUnits. The same file is read by the Python, JavaScript and Rust suites.

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"reflect"
	"strings"
	"testing"
)

type xCodesGroup struct {
	Fields  []string    `json:"fields"`
	Records []adrRecord `json:"records"`
	Format  []struct {
		Code      string  `json:"code"`
		Amount    float64 `json:"amount"`
		Formatted string  `json:"formatted"`
	} `json:"format"`
	UnknownMinorUnits struct {
		Codes   []string `json:"codes"`
		Call    string   `json:"call"`
		Amount  float64  `json:"amount"`
		Message string   `json:"message"`
	} `json:"unknown_minor_units"`
	VectorCount int `json:"vector_count"`
}

// xCodeFields reads every field the fixture names, in JSON's types (a number is float64, a null is nil).
func xCodeFields(c *Currency) map[string]interface{} {
	out := map[string]interface{}{
		"numeric": str(c.Numeric), "name": c.Name, "classification": str(c.Classification), "minor_units": nil,
		"symbol": str(c.Symbol), "central_bank": str(c.CentralBank), "is_independent": nil,
		"country_count": float64(len(c.Countries)), "iso_name": str(c.IsoName),
	}
	if c.MinorUnits != nil {
		out["minor_units"] = float64(*c.MinorUnits)
	}
	if c.IsIndependent != nil {
		out["is_independent"] = *c.IsIndependent
	}
	return out
}

func TestXCodesFixture(t *testing.T) {
	raw, err := os.ReadFile(filepath.Join("..", "..", "tests", "cross_language_consistency.json"))
	if err != nil {
		t.Fatal(err)
	}
	var fixture struct {
		Group *xCodesGroup `json:"x_codes"`
	}
	if err := json.Unmarshal(raw, &fixture); err != nil {
		t.Fatal(err)
	}
	g := fixture.Group
	if g == nil {
		t.Fatal("tests/cross_language_consistency.json has no x_codes group")
	}
	r := testRegistry(t)
	lookups := map[string]func(string) *Currency{
		"active": r.Active, "withdrawn": r.Withdrawn, "non_iso": r.NonISO, "historical_non_iso": r.HistoricalNonISO,
	}
	vectors := 0
	for _, rec := range g.Records {
		vectors++
		c := r.Currency(rec.Code)
		if c == nil {
			t.Errorf("%s: Currency() did not find it", rec.Code)
			continue
		}
		for section, lookup := range lookups {
			vectors++
			if found := lookup(rec.Code) != nil; found != (section == rec.Section) {
				t.Errorf("%s: %s found=%v, section %s", rec.Code, section, found, rec.Section)
			}
		}
		got := xCodeFields(c)
		for _, name := range g.Fields {
			vectors++
			if !reflect.DeepEqual(got[name], rec.Fields[name]) {
				t.Errorf("%s.%s = %#v, expected %#v", rec.Code, name, got[name], rec.Fields[name])
			}
		}
	}
	for _, v := range g.Format {
		vectors++
		if got := r.Currency(v.Code).Format(v.Amount); got != v.Formatted {
			t.Errorf("%s.Format(%v) = %q, expected %q", v.Code, v.Amount, got, v.Formatted)
		}
	}
	u := g.UnknownMinorUnits
	for _, code := range u.Codes {
		vectors++
		c := r.Currency(code)
		var err error
		switch u.Call {
		case "to_minor":
			_, err = c.ToMinorChecked(u.Amount)
		case "from_minor":
			_, err = c.FromMinorChecked(int64(u.Amount))
		case "format":
			_, err = c.FormatChecked(u.Amount)
		default:
			t.Fatalf("unknown call %q", u.Call)
		}
		want := strings.ReplaceAll(u.Message, "{code}", code)
		if !errors.Is(err, ErrUnknownMinorUnits) || err.Error() != want {
			t.Errorf("%s.%s(%v): err = %v, want %q", code, u.Call, u.Amount, err, want)
		}
	}
	if vectors != g.VectorCount {
		t.Errorf("the fixture declares vector_count=%d but this suite ran %d", g.VectorCount, vectors)
	}
	fmt.Printf("X_CODES go vectors=%d\n", vectors)
}
