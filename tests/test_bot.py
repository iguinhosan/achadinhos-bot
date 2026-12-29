import hashlib
import random
import unittest
from datetime import datetime

from bot import config, message, scoring
from bot.main import BRT, niches_for_round
from bot.models import Offer
from bot.providers import aliexpress, shopee


def offer(**kw):
    base = dict(platform="shopee", product_id="1", title="Fone Bluetooth TWS", price=49.9,
                original_price=99.9, commission_rate=0.1, sales=1000,
                image_url="https://img/x.jpg", link="https://s.shopee.com.br/abc")
    base.update(kw)
    return Offer(**base)


class MessageTests(unittest.TestCase):
    def test_brl(self):
        self.assertEqual(message.brl(1691), "1.691")
        self.assertEqual(message.brl(2812.5), "2.812,50")
        self.assertEqual(message.brl(49.999), "50")

    def test_format_like_group_pattern(self):
        niche = config.NICHES[0]
        text = message.build(offer(coupon="EUREKA10"), niche, random.Random(1))
        lines = text.split("\n")
        self.assertIn(lines[0], niche["hooks"])
        self.assertEqual(lines[2], f"{niche['emoji']} *Fone Bluetooth TWS*")
        self.assertIn("🔥 ~DE 99,90~ | POR *49,90*", text)
        self.assertIn("🎟️ CUPOM: *EUREKA10*", text)
        self.assertTrue(lines[-1].startswith("🔗 https://"))

    def test_no_discount_no_coupon(self):
        text = message.build(offer(original_price=None), config.NICHES[0])
        self.assertIn("🔥 POR *49,90*", text)
        self.assertNotIn("CUPOM", text)


class ScoringTests(unittest.TestCase):
    def test_commission_and_sales_both_matter(self):
        hot_low = offer(product_id="a", sales=50000, commission_rate=0.03)
        balanced = offer(product_id="b", sales=5000, commission_rate=0.12)
        self.assertEqual(scoring.best([hot_low, balanced], set()).product_id, "b")

    def test_skips_already_posted_and_low_commission(self):
        posted = offer(product_id="a", commission_rate=0.2)
        low = offer(product_id="b", commission_rate=0.01)
        ok = offer(product_id="c", commission_rate=0.05)
        self.assertEqual(scoring.best([posted, low, ok], {"shopee:a"}).product_id, "c")


class NicheMatchTests(unittest.TestCase):
    def test_off_niche_product_is_skipped(self):
        niche = next(n for n in config.NICHES if n["id"] == "infantil")
        brooch = offer(product_id="a", title="Broche de cristal para mulheres", sales=9000)
        toy = offer(product_id="b", title="Brinquedo Montessori de madeira para bebê", sales=100)
        self.assertEqual(scoring.best([brooch, toy], set(), niche).product_id, "b")

    def test_every_niche_has_match_words(self):
        for n in config.NICHES:
            self.assertTrue(n.get("match"), n["id"])


class RotationTests(unittest.TestCase):
    def day(self, d=16):
        out = {}
        for h in range(24):
            for m in (5, 35):
                out[f"{h:02d}:{m:02d}"] = [n["id"] for n in niches_for_round(datetime(2026, 12, d, h, m, tzinfo=BRT))]
        return out

    def plan_ids(self, d=16):
        return [i for k, l in self.day(d).items() if k[:2] + (":00" if k[3] == "0" else ":30") in config.ROUND_PLAN for i in l]

    def test_three_products_every_half_hour(self):
        for k, ids in self.day().items():
            if 8 <= int(k[:2]) <= 22:
                self.assertEqual(len(ids), 3, k)

    def test_casa_every_round_and_active_niches_only(self):
        ids = self.plan_ids()
        self.assertEqual(ids.count("casa"), 30)
        self.assertEqual(ids.count("beleza"), 15)
        self.assertEqual(set(ids), set(config.ACTIVE_NICHES))

    def test_inactive_niches_never_posted(self):
        for d in range(10, 20):
            self.assertFalse({"moda", "saude", "pet", "geek"} & set(self.plan_ids(d)))

    def test_off_hours_use_default(self):
        self.assertEqual(self.day()["03:05"], config.DEFAULT_ROUND)

    def test_blocked_words(self):
        from bot.main import is_blocked
        from types import SimpleNamespace as N
        self.assertTrue(is_blocked(N(title="Fantasia de Halloween rainha de copas")))
        self.assertTrue(is_blocked(N(title="Vestido longo floral")))
        self.assertFalse(is_blocked(N(title="Pote hermético de vidro")))


class ProviderTests(unittest.TestCase):
    def test_shopee_signature(self):
        h = shopee.auth_header("123", "sec", '{"q":1}', 1700000000)
        sig = hashlib.sha256(b'1231700000000{"q":1}sec').hexdigest()
        self.assertEqual(h, f"SHA256 Credential=123, Timestamp=1700000000, Signature={sig}")

    def test_shopee_parse(self):
        o = shopee.parse_node({"itemId": 9, "productName": "X", "priceMin": "50.00",
                               "priceDiscountRate": 50, "commissionRate": "0.08", "sales": 321,
                               "imageUrl": "i", "offerLink": "l"})
        self.assertEqual((o.price, o.original_price, o.commission_rate, o.sales), (50.0, 100.0, 0.08, 321))

    def test_aliexpress_sign(self):
        s = aliexpress.sign("S", {"b": "2", "a": "1"})
        self.assertEqual(s, hashlib.md5(b"Sa1b2S").hexdigest().upper())

    def test_aliexpress_parse(self):
        o = aliexpress.parse_product({"product_id": 7, "product_title": "Y", "target_sale_price": "30.5",
                                      "target_original_price": "61.0", "commission_rate": "7.0%",
                                      "lastest_volume": 99, "product_main_image_url": "i",
                                      "promotion_link": "l"})
        self.assertEqual((o.price, o.original_price, o.commission_rate, o.sales), (30.5, 61.0, 0.07, 99))

    def test_aliexpress_zero_hot_commission_falls_back_to_regular(self):
        o = aliexpress.parse_product({"product_id": 1, "target_sale_price": "10",
                                      "hot_product_commission_rate": "0.0%", "commission_rate": "7.0%"})
        self.assertEqual(o.commission_rate, 0.07)




class AliExpressFallbackTest(unittest.TestCase):
    def test_falls_back_to_standard_query_without_advanced_permission(self):
        import os
        from unittest import mock
        calls = []

        def fake_request(url, data=None, headers=None, method=None):
            m = "hot" if "hotproduct" in data else "std"
            calls.append(m)
            if m == "hot":
                return {"error_response": {"code": "InsufficientPermission", "msg": "no"}}
            return {"aliexpress_affiliate_product_query_response": {"resp_result": {
                "resp_code": 200, "result": {"products": {"product": [
                    {"product_id": 1, "product_title": "T", "target_sale_price": "10",
                     "commission_rate": "8%", "lastest_volume": 5,
                     "product_main_image_url": "i", "promotion_link": "l"}]}}}}}

        env = {"ALIEXPRESS_APP_KEY": "k", "ALIEXPRESS_SECRET": "s", "ALIEXPRESS_TRACKING_ID": "t"}
        with mock.patch.dict(os.environ, env), mock.patch.object(aliexpress, "request_json", fake_request):
            aliexpress._hot_allowed = True
            first = aliexpress.search("x")
            second = aliexpress.search("y")
        self.assertEqual(calls, ["hot", "std", "std"])
        self.assertEqual(first[0].commission_rate, 0.08)
        self.assertEqual(len(second), 1)


class PlanilhaTests(unittest.TestCase):
    CSV = (
        "data,plataforma,nicho,titulo,preco_de,preco_por,comissao,vendas,foto,link,cupom\n"
        '13/12/2026,shopee,casa,Porta Frios Duplo,"17,89","17,53",13,10mil+ vendas/mês,https://img/x,https://s.shopee.com.br/abc,\n'
        '13/12/2026,mercadolivre,casa,Caixa Térmica 18L,150,"56,90",16%,+1000 vendidos,https://img/y,https://meli.la/2t5Tpjz,FRETE10\n'
        "13/12/2026,magalu,pet,Sem link,10,9,10,5,https://img/z,,\n"
    )

    def test_parse_csv(self):
        from bot.providers import planilha
        offers = planilha.parse_csv(self.CSV)
        self.assertEqual(len(offers), 2)  # linha sem link é ignorada
        a, b = offers
        self.assertEqual((a.price, a.original_price, a.commission_rate, a.sales), (17.53, 17.89, 0.13, 10000))
        self.assertEqual((b.price, b.original_price, b.sales, b.coupon), (56.9, 150.0, 1000, "FRETE10"))
        self.assertEqual(b.platform, "mercadolivre")

    def test_parse_helpers(self):
        from bot.providers import planilha
        self.assertEqual(planilha.parse_money("R$ 1.769"), 1769.0)
        self.assertEqual(planilha.parse_money("1.234,56"), 1234.56)
        self.assertEqual(planilha.parse_sales("2,5mil"), 2500)
        self.assertEqual(planilha.parse_sales("+100mil vendidos"), 100000)

    def test_garimpo_skips_word_filter(self):
        from bot.providers import planilha
        o = planilha.parse_csv(self.CSV)[1]  # "Caixa Térmica" não tem palavra do nicho casa? passa mesmo assim
        niche = {"match": ["palavra-que-nao-existe"]}
        self.assertIsNone(scoring.best([o], set(), niche))
        self.assertIs(scoring.best([o], set(), niche, skip_match={o.key}), o)


class SenderTests(unittest.TestCase):
    def test_uazapi_send_and_list(self):
        import os
        from unittest import mock
        from bot import sender
        env = {"UAZAPI_URL": "https://x.uazapi.com/", "UAZAPI_TOKEN": "t", "WHATSAPP_GROUP_ID": "120363-group"}
        calls = []

        def fake(url, data=None, headers=None, method=None):
            calls.append((url, data, headers, method))
            return {"groups": [{"JID": "120363@g.us", "Name": "Achadinhos Eureka"}]}

        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(sender, "request_json", fake):
            self.assertTrue(sender.is_configured())
            sender.send_image("https://img", "oi")
            groups = sender.list_groups()
        url, body, headers, method = calls[0]
        self.assertEqual(url, "https://x.uazapi.com/send/media")
        self.assertEqual(body, {"number": "120363@g.us", "type": "image", "file": "https://img", "text": "oi"})
        self.assertEqual(headers["token"], "t")
        self.assertEqual(groups, [{"phone": "120363@g.us", "name": "Achadinhos Eureka"}])


if __name__ == "__main__":
    unittest.main()


def test_planilha_cabecalho_com_porcentagem():
    from bot.providers.planilha import parse_row
    o = parse_row({"plataforma": "shopee", "titulo": "X", "preco_por": "10,00",
                   "Comissão%": "13", "vendas": "1mil+", "link": "https://s.shopee.com.br/a"})
    assert abs(o.commission_rate - 0.13) < 1e-9


class LoopTests(unittest.TestCase):
    def test_due_slot(self):
        from bot.loop import due_slot
        t = lambda h, m: datetime(2026, 12, 18, h, m, tzinfo=BRT)
        self.assertEqual(due_slot(t(10, 2), ""), "2026-12-18 10:00")
        self.assertIsNone(due_slot(t(10, 2), "2026-12-18 10:00"))  # já postou
        self.assertIsNone(due_slot(t(10, 27), ""))  # atrasado demais: espera a próxima
        self.assertEqual(due_slot(t(10, 31), "2026-12-18 10:00"), "2026-12-18 10:30")
        self.assertIsNone(due_slot(t(3, 0), ""))  # madrugada

    def test_in_hours(self):
        from bot.loop import in_hours
        t = lambda h, m: datetime(2026, 12, 18, h, m, tzinfo=BRT)
        self.assertFalse(in_hours(t(3, 0)))
        self.assertFalse(in_hours(t(7, 59)))
        self.assertTrue(in_hours(t(8, 0)))
        self.assertTrue(in_hours(t(22, 50)))
        self.assertFalse(in_hours(t(23, 10)))

    def test_aliexpress_search_off(self):
        # Igor (16/12): nada de busca automática no AliExpress, só planilha.
        from bot import config
        self.assertFalse(config.USE_ALIEXPRESS_SEARCH)
