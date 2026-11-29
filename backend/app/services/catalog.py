from __future__ import annotations

from datetime import date
from typing import Dict, List, TypedDict


class ProductSpec(TypedDict):
    key: str
    label: str
    category: str
    ownership: str
    required: bool
    competitors: List[str]


NCP_STOCK_ITEMS = [
    {"key": "cb_lite_ncp", "label": "CB LITE NCP"},
    {"key": "wurkz_ncp", "label": "WURKZ NCP"},
    {"key": "dazz_ncp", "label": "DAZZ NCP"},
    {"key": "exprez_can_ncp", "label": "EXPREZ Can NCP"},
    {"key": "ize_cola_500_ncp", "label": "IZE COLA 500ml NCP"},
]

CMFB_OWN_PRODUCTS: List[Dict[str, object]] = [
    {"cmfb": "CBC 4.4", "cat": "Beer Original", "comps": ["GB Original"]},
    {"cmfb": "CB Original", "cat": "Beer Original", "comps": ["GB Original"]},
    {"cmfb": "CB LITE", "cat": "Beer Lite", "comps": ["GB SNOW", "HANUMAN LITE", "Krud LITE", "Greet LITE"]},
    {"cmfb": "CB BLACK", "cat": "Beer Black", "comps": ["Hanuman Black"]},
    {"cmfb": "WURKZ", "cat": "Energy Drink", "comps": ["Boostrong", "Super Boostrong", "King Kong", "Krud ED", "AIRA"]},
    {"cmfb": "CAMBODIA ED", "cat": "Energy Drink", "comps": ["Boostrong", "Super Boostrong", "King Kong", "Krud ED", "AIRA"]},
    {"cmfb": "DAZZ", "cat": "Energy Drink", "comps": ["BACCHUSE", "Dragon"]},
    {"cmfb": "DAZZ Zero Sugar", "cat": "Sugar-Free", "comps": ["BACCHUSE Sugar Free"]},
    {"cmfb": "Wurkz Ice", "cat": "Menthol / Ice", "comps": ["Champion", "King Kong Ice", "Krud Ice"]},
    {"cmfb": "EXPREZ Melon", "cat": "Exprez / Can", "comps": ["Sting Can 330ml", "Idol Can 330ml"]},
    {"cmfb": "EXPREZ Can", "cat": "Exprez / Can", "comps": ["Sting Can 330ml", "Idol Can 330ml"]},
    {"cmfb": "IZE PET 300ml Flavour", "cat": "CSD PET 300ml", "comps": ["POP Z Flavour", "V Cola 350ml"]},
    {"cmfb": "IZE COLA PET 1.5L All SKUs", "cat": "CSD PET 1.5L", "comps": ["Coca 1.5L", "Big Cola 3L"]},
    {"cmfb": "IZE COLA 500ml", "cat": "IZE Cola 500ml", "comps": ["Coca 650ml"]},
    {"cmfb": "CAMBODIA COLA", "cat": "Cola Can", "comps": ["Coca Cola 330ml"]},
    {"cmfb": "CAMBODIA Sport 500ml", "cat": "Sport Drink", "comps": ["Pocari Sweat", "V-Active Sport"]},
    {"cmfb": "CAMBODIA WATER 500ml", "cat": "Water 500ml", "comps": ["Vital 500mL", "Provida 500mL", "Ganzberg 500ml", "Hitech 500mL"]},
    {"cmfb": "CAMBODIA WATER 1500ml", "cat": "Water 1500ml", "comps": ["Vital 1500mL", "Provida 1500mL", "Ganzberg 1500ml", "Hitech 1500mL"]},
]

DEFAULT_COMPARISON_OWN = ["WURKZ", "CB LITE", "CAMBODIA ED", "CAMBODIA WATER 500ml"]

LEFT_TABLE_LAYOUT: List[tuple[str, List[tuple[str, str]]]] = [
    ("I · BEER ORIGINAL", [("CBC 4.4", "Own"), ("CB Original", "Own"), ("GB Original", "Competitor")]),
    ("II · BEER LITE", [("CB LITE", "Own"), ("GB SNOW", "Competitor"), ("HANUMAN LITE", "Competitor"), ("Krud LITE", "Competitor"), ("Greet LITE", "Competitor")]),
    ("III · BEER BLACK", [("CB BLACK", "Own"), ("Hanuman Black", "Competitor")]),
    ("IV · ENERGY DRINK", [("WURKZ", "Own"), ("CAMBODIA ED", "Own"), ("Boostrong", "Competitor"), ("Super Boostrong", "Competitor"), ("King Kong", "Competitor"), ("Krud ED", "Competitor"), ("AIRA", "Competitor"), ("DAZZ", "Own"), ("BACCHUSE", "Competitor"), ("Dragon", "Competitor")]),
    ("V · SUGAR-FREE ENERGY", [("DAZZ Zero Sugar", "Own"), ("BACCHUSE Sugar Free", "Competitor")]),
    ("VI · MENTHOL / ICE", [("Wurkz Ice", "Own"), ("Champion", "Competitor"), ("King Kong Ice", "Competitor"), ("Krud Ice", "Competitor")]),
    ("VII · EXPREZ / CAN DRINKS", [("EXPREZ Melon", "Own"), ("EXPREZ Can", "Own"), ("Sting Can 330ml", "Competitor"), ("Idol Can 330ml", "Competitor")]),
]

RIGHT_TABLE_LAYOUT: List[tuple[str, List[tuple[str, str]]]] = [
    ("VIII · CSD PET — 300ml", [("IZE PET 300ml Flavour", "Own"), ("POP Z Flavour", "Competitor"), ("V Cola 350ml", "Competitor")]),
    ("IX · CSD PET — 1.5L", [("IZE COLA PET 1.5L All SKUs", "Own"), ("Coca 1.5L", "Competitor"), ("Big Cola 3L", "Competitor")]),
    ("X · IZE COLA PET — 500ml", [("IZE COLA 500ml", "Own"), ("Coca 650ml", "Competitor")]),
    ("XI · Cambodia COLA CAN", [("CAMBODIA COLA", "Own"), ("Coca Cola 330ml", "Competitor")]),
    ("XII · SPORT DRINK", [("CAMBODIA Sport 500ml", "Own"), ("Pocari Sweat", "Competitor"), ("V-Active Sport", "Competitor")]),
    ("XIII · WATER 500ml", [("CAMBODIA WATER 500ml", "Own"), ("Vital 500mL", "Competitor"), ("Provida 500mL", "Competitor"), ("Ganzberg 500ml", "Competitor"), ("Hitech 500mL", "Competitor")]),
    ("XIV · WATER 1500ml", [("CAMBODIA WATER 1500ml", "Own"), ("Vital 1500mL", "Competitor"), ("Provida 1500mL", "Competitor"), ("Ganzberg 1500ml", "Competitor"), ("Hitech 1500mL", "Competitor")]),
    ("XV · NCP — OUTLET STOCK", [("CB LITE NCP", "Own"), ("WURKZ NCP", "Own"), ("DAZZ NCP", "Own"), ("EXPREZ Can NCP", "Own"), ("IZE COLA 500ml NCP", "Own")]),
]

DONT_RULES = [
    "1. មិនត្រូវលក់ផលិតផលហួសកាលបរិច្ឆេទ (Expired / Near-Expiry)",
    "2. មិនត្រូវទុកឲ្យម៉ូយដាច់ស្តុកផលិតផលសំខាន់ៗ (OOS)",
    "3. មិនត្រូវលក់បង្ខូចតម្លៃទីផ្សារ ឬលក់ខុសតំបន់",
    "4. មិនត្រូវបញ្ចូលរបាយការណ៍មិនពិត ឬមិនចុះជួបម៉ូយផ្ទាល់",
]

NO_COMPROMISE_RULES = [
    "1. Mass Products មិនត្រូវឲ្យខ្វះស្តុកក្នុងផ្ទះម៉ូយ (CBL/Wurkz/Exprez/Dazz/Water/Sport PET 500ml/Ize PET 500ml)",
    "2. ផលិតផលហួសដឺឡេ",
    "3. ការបញ្ចូលរបាយការណ៍លក់មិនត្រឹមត្រូវ",
    "4. របាយការណ៍លក់ជូនអតិថិជនមិនពិត (ទាំងចំនួនលក់ និងតម្លៃ)។",
]


def resolve_weekly_dont_block(iso_date: str) -> Dict[str, object]:
    """Weekly alternation anchored at 2026-11-28 = Don't, 2026-12-05 = No Compromise."""
    try:
        y, m, d = [int(x) for x in str(iso_date)[:10].split("-")]
        rep_d = date(y, m, d)
    except Exception:
        rep_d = date(2026, 11, 28)
    base_d = date(2026, 11, 28)
    week_idx = (rep_d - base_d).days // 7
    is_dont = (week_idx % 2) == 0
    return {
        "dontTitle": "Don't" if is_dont else "No Compromise",
        "dontRules": DONT_RULES if is_dont else NO_COMPROMISE_RULES,
    }
