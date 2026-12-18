# Robô de ofertas · Achadinhos Eureka

A cada 30 minutos, das 8h às 22h30 (horário de Brasília), o robô posta 3 produtos:

1. Escolhe 5 nichos em rodízio (os 9 nichos são cobertos todo dia).
2. Busca produtos na **Shopee** e no **AliExpress** pelas APIs oficiais de afiliado.
3. Dá uma nota a cada produto: **vendas (quão quente está) × comissão**, com bônus para desconto alto.
4. Posta o melhor de cada nicho no grupo do WhatsApp, com foto e legenda no padrão:

```
TÁ NA MODA

👗 *Legging Fitness Cintura Alta*

🔥 ~DE 89,90~ | POR *49,90*

🔗 https://s.shopee.com.br/xxxx
```

Roda no GitHub Actions (nuvem, grátis), não depende de nenhum computador ligado.
Produtos já postados não se repetem por 7 dias (`state/posted.json`).

## Configuração (uma vez só)

Todas as chaves vão em **Settings > Secrets and variables > Actions > New repository secret**.
Nunca coloque chaves no código nem mande no chat.

### 1. Shopee
1. Entre em [affiliate.shopee.com.br](https://affiliate.shopee.com.br) > **Open API** e solicite acesso.
2. Copie o **App ID** e o **Secret**.
3. Crie os secrets `SHOPEE_APP_ID` e `SHOPEE_SECRET`.

### 2. AliExpress
1. Entre em [portals.aliexpress.com](https://portals.aliexpress.com) > **Ferramentas > API** e crie um app (tipo afiliado).
2. Copie o **App Key**, o **App Secret** e o seu **Tracking ID** (em Ferramentas > Tracking ID).
3. Crie os secrets `ALIEXPRESS_APP_KEY`, `ALIEXPRESS_SECRET` e `ALIEXPRESS_TRACKING_ID`.

### 3. WhatsApp (Z-API)
1. Crie uma conta em [z-api.io](https://www.z-api.io), crie uma instância e conecte o WhatsApp da Ana lendo o QR Code.
2. Copie o **ID da instância**, o **Token** da instância e o **Client-Token** (em Segurança da conta).
3. Crie os secrets `ZAPI_INSTANCE_ID`, `ZAPI_TOKEN` e `ZAPI_CLIENT_TOKEN`.
4. Descubra o id do grupo: **Actions > Ofertas Achadinhos > Run workflow** marcando
   "Só listar os grupos". O log mostra cada grupo e seu id (formato `120363...-group`).
   Crie o secret `WHATSAPP_GROUP_ID`.

## Testar
- **Actions > Ofertas Achadinhos > Run workflow** com "Só testar" marcado: mostra no log as
  mensagens que seriam enviadas, sem enviar nada.
- Sem os secrets da Z-API, o robô sempre roda em modo de teste.

## Ajustes
Tudo fica em [`bot/config.py`](bot/config.py): nichos de cada rodada de 30 min (`ROUND_PLAN`), intervalo entre mensagens,
comissão mínima, faixa de preço, nichos, palavras-chave e frases de gancho.

## Cuidados com o número
A Z-API não é a API oficial do WhatsApp, então existe risco de bloqueio do número.
Para reduzir o risco: o robô manda poucas mensagens, espera de 1,5 a 3 minutos entre elas e só posta no grupo.

## Próximas fases
- Amazon (Creators API), Mercado Livre e Magalu (sem API pública de link de afiliado).
- Cupons automáticos.

## Garimpo (Shopee, Mercado Livre e Magalu pela planilha)

Mercado Livre e Magalu não têm API de link de afiliado, e a Open API da Shopee ainda não foi liberada.
Por isso existe o **garimpo**: no Claude, com o Chrome aberto e logado nos portais de afiliado,
diga **"iniciar garimpo"**. O Claude abre os portais, escolhe os produtos mais vendidos e com mais
comissão por nicho, gera os links de afiliado e grava tudo na planilha
[Achadinhos Eureka - Garimpo](https://docs.google.com/spreadsheets/d/1Kg1KJOMPdWLhqSEe909D67GruE_7zH0WT9hyxKAptqY/edit).

O robô lê essa planilha em toda rodada (variável `GARIMPO_SHEET_ID` no workflow) e disputa os
produtos dela junto com os da AliExpress. Produto já postado não volta por 7 dias.
A planilha precisa continuar como "qualquer pessoa com o link pode ver".
Você também pode colar linhas na mão, seguindo as colunas:
`data, plataforma, nicho, titulo, preco_de, preco_por, comissao, vendas, foto, link, cupom`
(nicho = moda, beleza, saude, casa, tech_auto, pet, infantil, geek ou gadgets).

## WhatsApp pela uazapi (WhatsApp da Ana)

Se a Ana já está conectada na uazapi, não precisa da Z-API. Crie estes secrets no repositório
(Settings → Secrets and variables → Actions):

- `UAZAPI_URL`: endereço do servidor da instância (ex.: `https://suaempresa.uazapi.com`)
- `UAZAPI_TOKEN`: token da instância da Ana

Depois rode o workflow com "Só listar os grupos", copie o id do grupo (termina em `@g.us`)
e salve no secret `WHATSAPP_GROUP_ID`.
