"""
Categorias do bot: o único sítio onde são definidas.

O bot (bot.py) e a migração (migrate_categories.py) leem tudo daqui.
"""
import unicodedata

# Nomes internos: o código usa-os para escolher a tabela. Não mudar.
INCOME_CATEGORY = "Incomes"
INVEST_CATEGORY = "Invest"

# Nomes mostrados no ecrã em vez dos internos
DISPLAY_NAMES = {
    INCOME_CATEGORY: "Receitas",
    INVEST_CATEGORY: "Investimentos",
}

# Subcategorias de cada categoria, já organizadas em linhas de botões
SUBCATEGORIES = {
    "Casa": [
        ["Renda", "Luz"],
        ["Água", "Net"],
        ["Mimei-me", "Compras"],
    ],
    "Carro": [
        ["Gasóleo", "Manutenção"],
        ["Via Verde/Parques"],
    ],
    "Subscrições": [
        ["Prime", "Netflix"],
        ["Disney+", "iCloud"],
        ["Spotify", "Telemóvel"],
        ["Outra"],
    ],
    "Lazer": [
        ["Restauração", "Café"],
        ["Saídas"],
    ],
    "Viagens": [
        ["Voo", "Estadia"],
        ["Outros"],
    ],
    "Necessidades": [
        ["Barbeiro", "Roupa"],
        ["Supermercado", "Outros"],
    ],
    "Saúde": [
        ["Farmácia", "Suplementos"],
        ["Hospital"],
    ],
    "Outros": [
        ["Be", "Mi mimei"],
        ["Prendas", "Pet"],
        ["Outros"],
    ],
    INCOME_CATEGORY: [
        ["Salário", "Coverflex"],
        ["Vinted", "Cashback"],
        ["Juros Revolut", "Juros P2P"],
        ["Juros TR", "Dividendos XTB"],
        ["Outros"],
    ],
    INVEST_CATEGORY: [
        ["XTB", "Go Parity"],
        ["Emergência", "Poupança"],
    ],
}

# Categorias de despesa, em linhas de botões
EXPENSE_CATEGORIES = [
    ["Casa", "Carro"],
    ["Subscrições", "Lazer"],
    ["Viagens", "Necessidades"],
    ["Saúde", "Outros"],
]

CATEGORY_EMOJIS = {
    "Casa": "🏠",
    "Carro": "🚗",
    "Subscrições": "📺",
    "Lazer": "🎮",
    "Viagens": "✈️",
    "Necessidades": "🛒",
    "Saúde": "🏥",
    "Outros": "📦",
    INCOME_CATEGORY: "💵",
    INVEST_CATEGORY: "📈",
}

# Pedem sempre descrição
DESCRIPTION_REQUIRED_CATEGORIES = {"Lazer", "Necessidades", "Outros"}
DESCRIPTION_REQUIRED_SUBCATEGORIES = {(INVEST_CATEGORY, "Emergência")}

# Opção que pede o nome em texto livre
TEXT_SUBCATEGORY_OPTIONS = {"Subscrições": "Outra"}

# --- Nomes antigos (usados só pela migração) --------------------------------

# (categoria antiga, subcategoria antiga) -> (categoria nova, subcategoria nova)
# Os nomes que não mudam (Invest/XTB e Invest/Poupança) não precisam de estar aqui.
LEGACY_MAP = {
    ("Home", "Rent"): ("Casa", "Renda"),
    ("Home", "Light"): ("Casa", "Luz"),
    ("Home", "Water"): ("Casa", "Água"),
    ("Home", "Net"): ("Casa", "Net"),
    ("Home", "Me Mimei"): ("Casa", "Mimei-me"),
    ("Home", "Other"): ("Casa", "Compras"),
    ("Home", "Groceries"): ("Necessidades", "Supermercado"),
    ("Car", "Fuel"): ("Carro", "Gasóleo"),
    ("Car", "Maintenance"): ("Carro", "Manutenção"),
    ("Car", "Insurance"): ("Carro", "Manutenção"),
    ("Car", "Other"): ("Carro", "Manutenção"),
    ("Car", "Parking"): ("Carro", "Via Verde/Parques"),
    ("Car", "Via Verde"): ("Carro", "Via Verde/Parques"),
    ("Lazer", "Dining Out"): ("Lazer", "Restauração"),
    ("Lazer", "Coffees"): ("Lazer", "Café"),
    ("Lazer", "Movies/Shows"): ("Lazer", "Saídas"),
    ("Lazer", "Hobbies"): ("Lazer", "Saídas"),
    ("Lazer", "Other"): ("Lazer", "Saídas"),
    ("Travel", "Flights"): ("Viagens", "Voo"),
    ("Travel", "Hotels"): ("Viagens", "Estadia"),
    ("Travel", "Transportation"): ("Viagens", "Outros"),
    ("Travel", "Food"): ("Viagens", "Outros"),
    ("Travel", "Activities"): ("Viagens", "Outros"),
    ("Travel", "Other"): ("Viagens", "Outros"),
    ("Needs", "Groceries"): ("Necessidades", "Supermercado"),
    ("Needs", "Clothing"): ("Necessidades", "Roupa"),
    ("Needs", "Personal Care"): ("Necessidades", "Barbeiro"),
    ("Needs", "Other"): ("Necessidades", "Outros"),
    ("Health", "Pharmacy"): ("Saúde", "Farmácia"),
    ("Health", "Supplements"): ("Saúde", "Suplementos"),
    ("Health", "Hospital_Urgency"): ("Saúde", "Hospital"),
    ("Health", "Doctor"): ("Saúde", "Hospital"),
    ("Health", "Gym"): ("Outros", "Outros"),
    ("Health", "Other"): ("Outros", "Outros"),
    ("Others", "Gifts"): ("Outros", "Prendas"),
    ("Others", "Pet"): ("Outros", "Pet"),
    ("Others", "Mi Mimei"): ("Outros", "Mi mimei"),
    ("Others", "Maomao"): ("Outros", "Be"),
    ("Others", "Other"): ("Outros", "Outros"),
    (INCOME_CATEGORY, "Salary"): (INCOME_CATEGORY, "Salário"),
    (INCOME_CATEGORY, "Refeição"): (INCOME_CATEGORY, "Coverflex"),
    (INCOME_CATEGORY, "Interest"): (INCOME_CATEGORY, "Juros Revolut"),
    (INCOME_CATEGORY, "Bónus"): (INCOME_CATEGORY, "Outros"),
    (INCOME_CATEGORY, "Subsídio"): (INCOME_CATEGORY, "Outros"),
    (INCOME_CATEGORY, "Others"): (INCOME_CATEGORY, "Outros"),
    (INVEST_CATEGORY, "GoParity"): (INVEST_CATEGORY, "Go Parity"),
    (INVEST_CATEGORY, "Ajuntamento"): (INVEST_CATEGORY, "Emergência"),
}

LEGACY_SUBSCRIPTIONS = "Subscriptions"

# Outras formas de escrever as subscrições da lista
SUBSCRIPTION_ALIASES = {
    "amazon prime": "Prime",
    "prime video": "Prime",
    "amazon prime video": "Prime",
    "disney": "Disney+",
    "disney plus": "Disney+",
    "icloud+": "iCloud",
}


def fold(text: str) -> str:
    """Minúsculas, sem acentos e sem espaços a mais, para comparar nomes."""
    decomposed = unicodedata.normalize("NFD", text or "")
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    return " ".join(plain.casefold().split())


def flatten(rows: list) -> list:
    """Transforma linhas de botões numa lista simples."""
    return [name for row in rows for name in row]


def display_category(category: str) -> str:
    """Nome a mostrar no ecrã."""
    return DISPLAY_NAMES.get(category, category)


def find_option(text: str, rows: list):
    """Devolve a opção com o nome exato, mesmo escrita sem acentos, ou None."""
    wanted = fold(text)
    return next((name for name in flatten(rows) if fold(name) == wanted), None)


def match_subscription(name: str):
    """Associa um nome livre a uma subscrição da lista, ou devolve None."""
    compact = fold(name).replace(" ", "")
    for known in flatten(SUBCATEGORIES["Subscrições"]):
        if known != TEXT_SUBCATEGORY_OPTIONS["Subscrições"] and fold(known).replace(" ", "") == compact:
            return known
    for alias, known in SUBSCRIPTION_ALIASES.items():
        if alias.replace(" ", "") == compact:
            return known
    return None


def should_require_description(category: str, subcategory: str) -> bool:
    """Indica se esta categoria/subcategoria pede descrição."""
    return (
        category in DESCRIPTION_REQUIRED_CATEGORIES
        or (category, subcategory) in DESCRIPTION_REQUIRED_SUBCATEGORIES
    )
