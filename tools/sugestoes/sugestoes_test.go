package backend

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestSuggestions(t *testing.T) {
	f := newTestFixture(t)
	for _, c := range []struct {
		q      string
		status int
	}{{"  ", 400}, {"00042", 409}, {"Música ausente", 200}, {"musica   AUSENTE", 200}, {"=Teste;novo", 200}} {
		r := f.do(t, "POST", "/sugestoes", `{"busca":"`+c.q+`"}`, nil)
		if r.StatusCode != c.status {
			t.Fatal(c, r.StatusCode)
		}
		r.Body.Close()
	}
	b, err := os.ReadFile(filepath.Join(f.app.root, "dados", "sugestoes.csv"))
	if err != nil || !strings.Contains(string(b), "Música ausente;2;") || !strings.Contains(string(b), "'=Teste;novo") {
		t.Fatal(string(b), err)
	}
}
