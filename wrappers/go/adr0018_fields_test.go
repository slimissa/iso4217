package iso4217

// The `adr0018_fields` group of tests/cross_language_consistency.json (v2.0.0; ADR 0018, ADR 0015 Amendment 2): every
// record is found where the fixture says, every field reads the value given (null as nil), and converting an amount whose
// minor unit is unknown returns ErrUnknownMinorUnits. The same file is read by the Python, JavaScript and Rust suites.

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"reflect"
	"testing"
)

type adrRecord struct {
	Code    string                 `json:"code"`
	Section string                 `json:"section"`
	Fields  map[string]interface{} `json:"fields"`
}

type adrGroup struct {
	Fields            []string    `json:"fields"`
	Records           []adrRecord `json:"records"`
	UnknownMinorUnits struct {
		Code    string   `json:"code"`
		Calls   []string `json:"calls"`
		Amount  float64  `json:"amount"`
		Message string   `json:"message"`
	} `json:"unknown_minor_units"`
	VectorCount int `json:"vector_count"`
}

func str(p *string) interface{} {
	if p == nil {
		return nil
	}
	return *p
}

// goFields reads every field the fixture names, in JSON's types (a number is float64, a null is nil).
func goFields(c *Currency) map[string]interface{} {
	out := map[string]interface{}{
		"minor_units": nil, "replaced_by": str(c.ReplacedBy), "conversion_rate": nil,
		"legal_tender_end":        str(c.LegalTenderEnd),
		"legal_tender_end_source": str(c.LegalTenderEndSource), "recheck_date": str(c.RecheckDate),
		"iso_withdrawn_text": nil, "iso_withdrawn_to": nil, "code_lifetime_to": nil, "synthetic": nil,
		"iso_equivalent": str(c.IsoEquivalent), "origin_text": nil, "origin_source": nil,
		"iso_name":                str(c.IsoName),
		"numeric":                 str(c.Numeric),              // 2.0.0 C1: nil for XFU (SIX amendment 157), owner decision of 2026-12-08
		"conversion_rate_source":  str(c.ConversionRateSource), // 2.0.0 C3: a nil *string where unset
		"legal_tender_applicable": nil,                         // 2.0.0 C4: set below from a non-nil *bool
		"succession":              str(c.Succession),           // 2.0.0 C6: a nil *string where unset
	}
	if c.MinorUnits != nil {
		out["minor_units"] = float64(*c.MinorUnits)
	}
	if c.ConversionRate != nil {
		out["conversion_rate"] = *c.ConversionRate
	}
	if c.IsoWithdrawn != nil {
		out["iso_withdrawn_text"], out["iso_withdrawn_to"] = c.IsoWithdrawn.Text, c.IsoWithdrawn.To
	}
	if c.CodeLifetime != nil {
		out["code_lifetime_to"] = str(c.CodeLifetime.To)
	}
	if c.Synthetic != nil {
		out["synthetic"] = *c.Synthetic
	}
	if c.LegalTenderApplicable != nil {
		out["legal_tender_applicable"] = *c.LegalTenderApplicable
	}
	if c.Origin != nil {
		out["origin_text"], out["origin_source"] = c.Origin.Text, c.Origin.Source
	}
	return out
}

func TestADR0018FieldsFixture(t *testing.T) {
	raw, err := os.ReadFile(filepath.Join("..", "..", "tests", "cross_language_consistency.json"))
	if err != nil {
		t.Fatal(err)
	}
	var fixture struct {
		Group *adrGroup `json:"adr0018_fields"`
	}
	if err := json.Unmarshal(raw, &fixture); err != nil {
		t.Fatal(err)
	}
	g := fixture.Group
	if g == nil {
		t.Fatal("tests/cross_language_consistency.json has no adr0018_fields group")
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
		got := goFields(c)
		for _, name := range g.Fields {
			vectors++
			if !reflect.DeepEqual(got[name], rec.Fields[name]) {
				t.Errorf("%s.%s = %#v, expected %#v", rec.Code, name, got[name], rec.Fields[name])
			}
		}
	}
	u := g.UnknownMinorUnits
	c := r.Currency(u.Code)
	for _, call := range u.Calls {
		vectors++
		var err error
		switch call {
		case "to_minor":
			_, err = c.ToMinorChecked(u.Amount)
		case "from_minor":
			_, err = c.FromMinorChecked(int64(u.Amount))
		case "format":
			_, err = c.FormatChecked(u.Amount)
		default:
			t.Fatalf("unknown call %q", call)
		}
		if !errors.Is(err, ErrUnknownMinorUnits) || err.Error() != u.Message {
			t.Errorf("%s.%s(%v): err = %v", u.Code, call, u.Amount, err)
		}
	}
	if vectors != g.VectorCount {
		t.Errorf("the fixture declares vector_count=%d but this suite ran %d", g.VectorCount, vectors)
	}
	fmt.Printf("ADR0018_FIELDS go vectors=%d\n", vectors)
}
