package iso4217

// v1.10.0: a withdrawn record may have minor_units null (no source gives it, AYM). MinorUnits is nil, the Checked
// conversions return ErrUnknownMinorUnits, and the plain ones panic instead of guessing a scale.

import (
	"errors"
	"math"
	"strings"
	"testing"
)

func unknownMinorUnitsCurrency(t *testing.T) *Currency {
	t.Helper()
	r, err := loadRegistryFrom([]byte(`{"currencies": {"withdrawn": [{"code": "ZZZ", "name": "Z", "minor_units": null}]}}`))
	if err != nil {
		t.Fatalf("a withdrawn null minor_units must load: %v", err)
	}
	z := r.Withdrawn("ZZZ")
	if z == nil {
		t.Fatal("ZZZ not found")
	}
	return z
}

func TestWithdrawnNullMinorUnitsIsNil(t *testing.T) {
	z := unknownMinorUnitsCurrency(t)
	if z.MinorUnits != nil {
		t.Fatalf("MinorUnits = %d, want nil", *z.MinorUnits)
	}
	if !strings.Contains(z.String(), "minor_units=null") {
		t.Errorf("String() = %q", z.String())
	}
}

func TestCheckedConversionsReturnErrUnknownMinorUnits(t *testing.T) {
	z := unknownMinorUnitsCurrency(t)
	_, e1 := z.ToMinorChecked(1)
	_, e2 := z.ToMinorChecked(math.NaN())
	_, e3 := z.FromMinorChecked(1)
	_, e4 := z.FormatChecked(1)
	_, e5 := z.FormatChecked(math.NaN())
	for i, err := range []error{e1, e2, e3, e4, e5} {
		if !errors.Is(err, ErrUnknownMinorUnits) || err.Error() != "ZZZ has no known minor unit" {
			t.Errorf("call %d: err = %v", i+1, err)
		}
	}
}

func TestPlainConversionsPanicOnUnknownMinorUnits(t *testing.T) {
	z := unknownMinorUnitsCurrency(t)
	for name, call := range map[string]func(){
		"ToMinor":   func() { z.ToMinor(1) },
		"FromMinor": func() { z.FromMinor(1) },
		"Format":    func() { z.Format(1) },
	} {
		func() {
			defer func() {
				if r := recover(); r == nil || !strings.Contains(r.(string), "has no known minor unit") {
					t.Errorf("%s: recover() = %v", name, r)
				}
			}()
			call()
		}()
	}
}

func TestActiveNullMinorUnitsIsMalformed(t *testing.T) {
	_, err := loadRegistryFrom([]byte(`{"currencies": {"active": [{"code": "ZZZ", "name": "Z", "minor_units": null}]}}`))
	if !errors.Is(err, ErrMalformedRegistry) || !strings.Contains(err.Error(), "$.currencies.active[0].minor_units") {
		t.Fatalf("err = %v", err)
	}
}
