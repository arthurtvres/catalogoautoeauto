"""Filtro por montadora (Fiat, Nissan...) feito por busca de texto.

O Age não guarda a montadora do carro, só o nome/aplicação do produto. Então
procuramos, em nome + aplicação + ref. montadora, o nome da montadora OU modelos
dela (ex.: "GOL" -> Volkswagen). Palavra inteira, sem diferenciar maiúscula.

Para ajustar: edite a lista abaixo. Cuidado com apelido curto/comum (ex.: "tipo",
"master"): pode pegar produto que não é do carro.
"""

MONTADORAS = {
    "Volkswagen": "vw volkswagen volks gol golf polo voyage saveiro parati santana kombi fox spacefox jetta passat amarok tiguan virtus nivus fusca brasilia quantum logus pointer apollo gacel up",
    "Chevrolet (GM)": "gm chevrolet chev corsa celta prisma onix s10 s-10 blazer astra vectra montana meriva zafira cruze tracker spin cobalt agile kadett omega captiva chevette opala ipanema",
    "Fiat": "fiat uno palio siena strada fiorino doblo punto linea toro mobi argo cronos ducato tempra elba premio marea stilo bravo",
    "Ford": "ford fiesta ecosport focus escort ranger f250 f-250 f350 f-350 f1000 f-1000 f4000 f-4000 cargo courier fusion verona pampa mondeo belina corcel ka",
    "Toyota": "toyota corolla hilux etios sw4 yaris camry bandeirante rav4",
    "Mitsubishi": "mitsubishi l200 triton pajero outlander asx lancer",
    "Renault": "renault clio sandero logan duster megane scenic kangoo fluence captur kwid oroch",
    "Nissan": "nissan frontier kicks march versa sentra livina tiida",
    "Hyundai": "hyundai hb20 tucson ix35 i30 azera elantra creta hr",
    "Mercedes-Benz": "mercedes benz mb sprinter",
    "Jeep": "jeep renegade compass cherokee wrangler",
    "Honda": "honda civic fit city hrv hr-v crv cr-v accord wrv wr-v",
    "Kia": "kia sportage sorento cerato picanto bongo",
    "Peugeot": "peugeot partner boxer",
    "Citroën": "citroen citroën xsara picasso jumper aircross",
    "Audi": "audi",
    "Scania": "scania",
    "Volvo": "volvo",
    "Iveco": "iveco",
    "Agrale": "agrale",
    "Troller": "troller",
    "Suzuki": "suzuki vitara jimny",
    "Chery": "chery",
    "BMW": "bmw",
    "DAF": "daf",
}

# Onde procurar o texto (mesma expressão usada nas consultas)
TEXTO_VEICULO = "lower(concat_ws(' ', nome, aplicacao, ref_montadora))"


def _escapar(palavra: str) -> str:
    # Só letras, números e hífen entram; qualquer outro símbolo é descartado.
    return "".join(c for c in palavra if c.isalnum() or c == "-")


def padrao(nome: str) -> str | None:
    """Expressão regular (Postgres) da montadora, ou None se ela não existe."""
    palavras = MONTADORAS.get(nome)
    if palavras is None:
        return None
    return r"\y(" + "|".join(_escapar(p) for p in palavras.split()) + r")\y"


def todos() -> tuple[list[str], list[str]]:
    """(nomes, padrões), na ordem alfabética, para a contagem."""
    nomes = sorted(MONTADORAS)
    return nomes, [padrao(n) for n in nomes]
