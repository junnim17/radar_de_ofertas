"""Descobre termos em alta no Google Trends (SerpApi) e grava site/dados.json."""
import json, os, urllib.parse, urllib.request

# Edite aqui o seu nicho
SEMENTES = {("Estados Unidos", "US"): ["supplement", "gummies", "drops"],
            ("Brasil", "BR"): ["suplemento", "gotas", "cápsulas"]}
POR_PAIS = 15  # candidatos analisados por país em cada execução
CHAVE = os.environ["SERPAPI_KEY"]

def api(q, geo, tipo):
    p = {"engine": "google_trends", "q": q, "geo": geo, "date": "today 3-m", "data_type": tipo, "api_key": CHAVE}
    with urllib.request.urlopen("https://serpapi.com/search.json?" + urllib.parse.urlencode(p), timeout=60) as r:
        return json.load(r)

def aviso(e):
    print("Falhou:", str(e).replace(CHAVE, "***"))

def main():
    saida = []
    for (pais, geo), sementes in SEMENTES.items():
        achados = {}
        for s in sementes:
            try:
                for x in api(s, geo, "RELATED_QUERIES").get("related_queries", {}).get("rising", []):
                    achados[x["query"]] = max(x.get("extracted_value", 0), achados.get(x["query"], 0))
            except Exception as e:
                aviso(e)
        for termo in sorted(achados, key=achados.get, reverse=True)[:POR_PAIS]:
            try:
                linhas = api(termo, geo, "TIMESERIES").get("interest_over_time", {}).get("timeline_data", [])
                serie = [x["values"][0].get("extracted_value", 0) for x in linhas if not x.get("partial_data")]
                if len(serie) >= 8:
                    saida.append({"nome": termo, "pais": pais, "rede": "", "vol": None, "comp": 55, "s": serie})
            except Exception as e:
                aviso(e)
    if not saida:
        raise SystemExit("Nenhum resultado. O site anterior foi mantido.")
    os.makedirs("site", exist_ok=True)
    with open("site/dados.json", "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False)
    print(len(saida), "termos salvos")

if __name__ == "__main__":
    main()
