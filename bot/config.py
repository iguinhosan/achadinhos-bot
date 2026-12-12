"""Configuração editável do robô: nichos, palavras-chave, ganchos e volume."""

# Quantos produtos postar em cada rodada (4 rodadas por dia).
POSTS_PER_ROUND = 5

# Intervalo aleatório entre uma mensagem e outra, em segundos.
# Intervalos maiores reduzem o risco de bloqueio do número.
DELAY_BETWEEN_POSTS = (90, 180)

# Não repetir o mesmo produto dentro deste período.
NO_REPEAT_DAYS = 7

# Ignorar produtos com comissão abaixo disso (fração: 0.03 = 3%).
MIN_COMMISSION = 0.03

# Ignorar produtos fora desta faixa de preço (R$).
MIN_PRICE = 10
MAX_PRICE = 3000

# Cada nicho: nome, emoji, frases de gancho e palavras-chave de busca.
# "kw" = busca em português (Shopee). "kw_en" = busca em inglês (AliExpress).
NICHES = [
    {
        "id": "moda",
        "name": "Moda e Vestuário",
        "emoji": "👗",
        "hooks": ["TÁ NA MODA", "LOOK NOVO POR POUCO", "ACHADINHO FASHION"],
        "kw": ["legging fitness", "conjunto academia feminino", "moda plus size",
               "camiseta básica", "tênis casual", "tênis esportivo"],
        "kw_en": ["fitness leggings women", "plus size dress", "basic t-shirt men",
                  "casual sneakers"],
    },
    {
        "id": "beleza",
        "name": "Beleza e Skincare",
        "emoji": "💄",
        "hooks": ["PELE DE RICA", "AUTOCUIDADO EM DIA", "BELEZA EM PROMO"],
        "kw": ["sérum facial", "kit skincare", "máscara capilar", "protetor solar facial",
               "kit maquiagem", "cosmético vegano"],
        "kw_en": ["face serum", "skincare set", "makeup kit", "hair mask"],
    },
    {
        "id": "saude",
        "name": "Saúde e Suplementos",
        "emoji": "💪",
        "hooks": ["SAÚDE EM DIA", "PROJETO VERÃO", "SUPLEMENTO BARATINHO"],
        "kw": ["creatina", "whey protein", "colágeno", "multivitamínico",
               "chá funcional", "elástico exercício"],
        "kw_en": ["resistance bands", "yoga mat", "massage gun"],
    },
    {
        "id": "casa",
        "name": "Casa, Cozinha e Organização",
        "emoji": "🏠",
        "hooks": ["CASA ORGANIZADA", "UTILIDADE DO DIA", "COZINHA PRÁTICA"],
        "kw": ["organizador", "utensílios cozinha", "jogo de panelas", "jogo de cama",
               "toalha de banho", "decoração minimalista"],
        "kw_en": ["kitchen organizer", "storage box", "kitchen gadgets", "led strip room"],
    },
    {
        "id": "tech_auto",
        "name": "Tecnologia e Automotivo",
        "emoji": "🚗",
        "hooks": ["ACHADO TECH", "PRO SEU CARRO", "UTILIDADE NA HORA"],
        "kw": ["carregador turbo", "fone bluetooth", "smartwatch", "ring light",
               "suporte celular carro", "acessórios moto"],
        "kw_en": ["fast charger", "car phone holder", "car vacuum cleaner", "ring light"],
    },
    {
        "id": "pet",
        "name": "Mercado Pet",
        "emoji": "🐶",
        "hooks": ["PRO SEU PET", "MIMO PET", "PET FELIZ"],
        "kw": ["brinquedo cachorro", "brinquedo gato", "comedouro automático",
               "coleira peitoral", "tapete higiênico"],
        "kw_en": ["dog toy", "cat toy", "automatic pet feeder", "pet grooming brush"],
    },
    {
        "id": "infantil",
        "name": "Infantil e Maternidade",
        "emoji": "🧸",
        "hooks": ["PRA CRIANÇADA", "MAMÃE AMA", "ACHADO DO BEBÊ"],
        "kw": ["brinquedo educativo", "roupa infantil", "acessórios bebê",
               "mordedor bebê", "montessori"],
        "kw_en": ["montessori toys", "baby accessories", "educational toys kids"],
    },
    {
        "id": "geek",
        "name": "Universo Geek",
        "emoji": "🦸",
        "hooks": ["MODO GEEK ON", "PRA QUEM É FÃ", "ACHADO NERD"],
        "kw": ["action figure", "funko", "caneca geek", "luminária geek", "camiseta anime"],
        "kw_en": ["anime figure", "gamer desk accessories", "geek lamp"],
    },
    {
        "id": "gadgets",
        "name": "Gadgets e Tecnologia",
        "emoji": "📱",
        "hooks": ["GADGET DO DIA", "TECNOLOGIA BARATINHA", "QUERO UM"],
        "kw": ["gadget", "mini projetor", "caixa de som bluetooth", "lâmpada inteligente",
               "power bank", "teclado mecânico"],
        "kw_en": ["mini projector", "bluetooth speaker", "smart bulb", "power bank"],
    },
]
