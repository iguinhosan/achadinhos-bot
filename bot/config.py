"""Configuração editável do robô: nichos, palavras-chave, ganchos e volume."""

# Uma rodada por hora, das 8h às 22h (horário de Brasília). Cada hora lista os nichos
# que saem nela; "*" = próximo nicho do rodízio dos demais (moda, saúde, tech, pet...).
# Público do grupo é majoritariamente feminino (dez/2026): foco em casa, depois beleza.
# Total: 19 posts/dia (9 casa, 4 beleza, 6 rodízio entre eletrônicos e bebê/brinquedos). Picos com 2 posts: 12h, 18h, 20h, 21h.
HOURLY_PLAN = {
    8: ["casa"],
    9: ["beleza"],
    10: ["casa"],
    11: ["*"],
    12: ["casa", "beleza"],
    13: ["*"],
    14: ["casa"],
    15: ["*"],
    16: ["beleza"],
    17: ["casa"],
    18: ["casa", "*"],
    19: ["beleza"],
    20: ["casa", "*"],
    21: ["casa", "*"],
    22: ["casa"],
}
# Nichos que entram no rodízio só em dias alternados.
ROTATION_EVERY_OTHER_DAY = []

# Só estes nichos são postados (Igor, 17/12): utensílios de casa, eletrônicos, beleza e
# bebê/brinquedos. Moda, saúde, pet e geek ficam de fora.
ACTIVE_NICHES = ["casa", "beleza", "tech_auto", "gadgets", "infantil"]

# Produto com qualquer destas palavras no título nunca é postado (vale para todas as fontes).
BLOCKED_WORDS = ["halloween", "fantasia", "cosplay", "traje", "costume", "carnaval", "vestido"]
# Buscar também pela API do AliExpress? A busca por palavra traz muito produto aleatório
# (fantasia de Halloween, acessório de Tesla...). Desligado: o robô posta só os produtos
# garimpados na planilha, que foram escolhidos a dedo.
USE_ALIEXPRESS_SEARCH = False

# Rodada fora desses horários (teste manual): usa isto.
DEFAULT_ROUND = ["casa"]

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
# "match" = o título do produto precisa ter pelo menos uma dessas palavras (sem acento),
# para evitar produto fora do nicho (ex.: broche aparecendo em "acessórios de bebê").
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
        "match": ['legging', 'conjunto', 'vestido', 'camiseta', 'camisa', 'blusa', 'calca', 'short', 'tenis', 'sapato', 'sandalia', 'plus size', 'moda', 'saia', 'jaqueta', 'top', 'roupa'],
    },
    {
        "id": "beleza",
        "name": "Beleza e Skincare",
        "emoji": "💄",
        "hooks": ["PELE DE RICA", "AUTOCUIDADO EM DIA", "BELEZA EM PROMO"],
        "kw": ["sérum facial", "kit skincare", "máscara capilar", "protetor solar facial",
               "kit maquiagem", "cosmético vegano"],
        "kw_en": ["face serum", "skincare set", "makeup kit", "hair mask"],
        "match": ['serum', 'skincare', 'facial', 'maquiagem', 'batom', 'base', 'capilar', 'cabelo', 'shampoo', 'creme', 'protetor', 'pele', 'rosto', 'cilios', 'unha', 'perfume', 'hidratante'],
    },
    {
        "id": "saude",
        "name": "Saúde e Suplementos",
        "emoji": "💪",
        "hooks": ["SAÚDE EM DIA", "PROJETO VERÃO", "SUPLEMENTO BARATINHO"],
        "kw": ["creatina", "whey protein", "colágeno", "multivitamínico",
               "chá funcional", "elástico exercício"],
        "kw_en": ["resistance bands", "yoga mat", "massage gun"],
        "match": ['creatina', 'whey', 'colageno', 'vitamina', 'suplemento', 'cha', 'elastico', 'yoga', 'academia', 'exercicio', 'massag', 'fitness', 'treino', 'halter', 'garrafa'],
    },
    {
        "id": "casa",
        "name": "Casa, Cozinha e Organização",
        "emoji": "🏠",
        "hooks": ["CASA ORGANIZADA", "UTILIDADE DO DIA", "COZINHA PRÁTICA", "CASA LINDA GASTANDO POUCO",
                  "AMEI PRA MINHA CASA", "ACHADINHO DO LAR"],
        "kw": ["organizador", "utensílios cozinha", "jogo de panelas", "jogo de cama",
               "toalha de banho", "decoração minimalista", "pote hermético", "organizador geladeira",
               "mop giratório", "acessórios airfryer", "cesto organizador", "jogo de copos",
               "tapete sala", "cortina blackout", "kit banheiro", "porta temperos",
               "escorredor de louça", "luminária decorativa"],
        "kw_en": ["kitchen organizer", "storage box", "kitchen gadgets", "led strip room",
                  "fridge organizer", "air fryer accessories", "bathroom organizer", "spice rack"],
        "match": ['organizador', 'cozinha', 'panela', 'cama', 'toalha', 'decora', 'banheiro', 'armazen', 'prateleira', 'utensil', 'faca', 'pote', 'luminaria', 'lencol', 'tapete', 'cortina',
                  'geladeira', 'mop', 'limpeza', 'vassoura', 'lixeira', 'cesto', 'copo', 'taca', 'jarra', 'garrafa', 'assadeira', 'forma', 'airfryer', 'air fryer', 'tempero', 'escorredor', 'louca', 'travesseiro', 'edredom', 'casa', 'lar', 'mesa', 'vaso'],
    },
    {
        "id": "tech_auto",
        "name": "Tecnologia e Automotivo",
        "emoji": "🚗",
        "hooks": ["ACHADO TECH", "PRO SEU CARRO", "UTILIDADE NA HORA"],
        "kw": ["carregador turbo", "fone bluetooth", "smartwatch", "ring light",
               "suporte celular carro", "acessórios moto"],
        "kw_en": ["fast charger", "car phone holder", "car vacuum cleaner", "ring light"],
        "match": ['carregador', 'fone', 'smartwatch', 'relogio', 'ring light', 'carro', 'moto', 'automotiv', 'veicul', 'cabo', 'suporte', 'bluetooth', 'usb'],
    },
    {
        "id": "pet",
        "name": "Mercado Pet",
        "emoji": "🐶",
        "hooks": ["PRO SEU PET", "MIMO PET", "PET FELIZ"],
        "kw": ["brinquedo cachorro", "brinquedo gato", "comedouro automático",
               "coleira peitoral", "tapete higiênico"],
        "kw_en": ["dog toy", "cat toy", "automatic pet feeder", "pet grooming brush"],
        "match": ['cachorro', 'gato', 'pet', 'caes', 'coleira', 'comedouro', 'bebedouro', 'racao', 'arranhador', 'animal de estimacao'],
    },
    {
        "id": "infantil",
        "name": "Infantil e Maternidade",
        "emoji": "🧸",
        "hooks": ["PRA CRIANÇADA", "MAMÃE AMA", "ACHADO DO BEBÊ"],
        "kw": ["brinquedo educativo", "roupa infantil", "acessórios bebê",
               "mordedor bebê", "montessori"],
        "kw_en": ["montessori toys", "baby accessories", "educational toys kids"],
        "match": ['bebe', 'infantil', 'crianca', 'montessori', 'educativ', 'brinquedo', 'maternidade', 'mordedor', 'fralda', 'menino', 'menina'],
    },
    {
        "id": "geek",
        "name": "Universo Geek",
        "emoji": "🦸",
        "hooks": ["MODO GEEK ON", "PRA QUEM É FÃ", "ACHADO NERD"],
        "kw": ["action figure", "funko", "caneca geek", "luminária geek", "camiseta anime"],
        "kw_en": ["anime figure", "gamer desk accessories", "geek lamp"],
        "match": ['anime', 'figure', 'figura', 'funko', 'geek', 'gamer', 'marvel', 'star wars', 'one piece', 'naruto', 'pokemon', 'dragon ball', 'colecion', 'nerd', 'pixel'],
    },
    {
        "id": "gadgets",
        "name": "Gadgets e Tecnologia",
        "emoji": "📱",
        "hooks": ["GADGET DO DIA", "TECNOLOGIA BARATINHA", "QUERO UM"],
        "kw": ["gadget", "mini projetor", "caixa de som bluetooth", "lâmpada inteligente",
               "power bank", "teclado mecânico"],
        "kw_en": ["mini projector", "bluetooth speaker", "smart bulb", "power bank"],
        "match": ['projetor', 'caixa de som', 'bluetooth', 'inteligente', 'smart', 'power bank', 'teclado', 'mouse', 'fone', 'led', 'gadget', 'usb', 'camera', 'drone', 'mini'],
    },
]
