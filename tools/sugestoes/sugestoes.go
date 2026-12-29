package backend

import (
	"encoding/csv"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"
)

func (a *App) handleSuggestion(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		methodNotAllowed(w, "POST")
		return
	}
	var req struct {
		Busca string `json:"busca"`
	}
	if decodeJSON(w, r, &req) != nil {
		writeJSONError(w, 400, "Busca inválida.")
		return
	}
	term := strings.Join(strings.Fields(req.Busca), " ")
	if Normalize(term) == "" || utf8.RuneCountInString(term) > 200 || strings.ContainsRune(term, 0) {
		writeJSONError(w, 400, "Informe uma busca com até 200 caracteres.")
		return
	}
	hits, err := a.catalog.Search(r.Context(), term, 0)
	if err != nil {
		writeJSONError(w, 503, "Não foi possível consultar o catálogo.")
		return
	}
	if len(hits) > 0 {
		writeJSONError(w, 409, "Essa busca já tem resultados.")
		return
	}
	count, err := saveSuggestion(filepath.Join(a.root, "dados"), term)
	if err != nil {
		writeJSONError(w, 503, "Não foi possível salvar. Confira a permissão de escrita no HD e feche o CSV se estiver aberto.")
		return
	}
	writeJSON(w, 200, map[string]int{"pedidos": count})
}

// Serializa gravações inclusive entre dois computadores usando o mesmo HD.
func saveSuggestion(dir, term string) (int, error) {
	name := filepath.Join(dir, "sugestoes.csv")
	lock := name + ".lock"
	for i := 0; ; i++ {
		err := os.Mkdir(lock, 0700)
		if err == nil {
			break
		}
		if !os.IsExist(err) || i >= 30 {
			return 0, err
		}
		time.Sleep(100 * time.Millisecond)
	}
	defer os.Remove(lock)
	header := []string{"Busca", "Pedidos", "Primeiro pedido", "Último pedido"}
	rows := [][]string{header}
	file, err := os.Open(name)
	if err == nil {
		reader := csv.NewReader(file)
		reader.Comma = ';'
		reader.FieldsPerRecord = 4
		data, e := reader.ReadAll()
		file.Close()
		if e != nil {
			return 0, e
		}
		if len(data) > 0 {
			data[0][0] = strings.TrimPrefix(data[0][0], "\ufeff")
			if strings.Join(data[0], ";") != strings.Join(header, ";") {
				return 0, errors.New("cabeçalho inválido")
			}
			rows = data
		}
	} else if !os.IsNotExist(err) {
		return 0, err
	}
	key := Normalize(term)
	if strings.ContainsAny(term[:1], "=+-@") {
		term = "'" + term
	}
	now := time.Now().Format("02/01/2006 15:04")
	count := 1
	for _, row := range rows[1:] {
		if Normalize(row[0]) == key {
			n, e := strconv.Atoi(row[1])
			if e != nil || n < 1 || n >= 1000000000 {
				return 0, fmt.Errorf("contagem inválida")
			}
			count = n + 1
			row[1] = strconv.Itoa(count)
			row[3] = now
			break
		}
	}
	if count == 1 {
		rows = append(rows, []string{term, "1", now, now})
	}
	tmp, err := os.CreateTemp(dir, ".sugestoes-*")
	if err != nil {
		return 0, err
	}
	defer os.Remove(tmp.Name())
	_, err = io.WriteString(tmp, "\ufeff")
	writer := csv.NewWriter(tmp)
	writer.Comma = ';'
	writer.UseCRLF = true
	if err == nil {
		err = writer.WriteAll(rows)
	}
	if err == nil {
		err = tmp.Sync()
	}
	if e := tmp.Close(); err == nil {
		err = e
	}
	if err != nil {
		return 0, err
	}
	return count, os.Rename(tmp.Name(), name)
}
