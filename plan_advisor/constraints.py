"""Hard limits stated in a question: provider, price, own device, hotspot, region and student plans.

Embedding similarity cannot compare numbers: for "under $60" it also returns a $62 plan. So the limits that can be
read from the question are checked on the plan table first, and similarity only ranks the plans that pass.
"""
import re
from dataclasses import dataclass

from .plans import REGIONS, as_bool

PROVIDERS = {"bell": "Bell", "virgin": "Virgin Plus", "lucky": "Lucky"}
AMOUNT = r"\$?\s*(\d+(?:\.\d+)?)"
MAX_PRICE = re.compile(rf"\b(under|below|less than|cheaper than|up to|at most|max(?:imum)?(?: of)?|within)\s*{AMOUNT}"
                       r"(?!\d|\.\d|\s*(?:gb|mb))", re.IGNORECASE)
INCLUSIVE = ("up to", "at most", "max", "within")


@dataclass(frozen=True)
class Constraints:
    providers: tuple[str, ...] = ()
    max_price: float | None = None
    price_inclusive: bool = False
    byod: bool | None = None
    hotspot: bool | None = None
    region: str | None = None
    student: bool = False

    def allows(self, plan: dict) -> bool:
        price = float(plan["Price"])
        if self.providers and plan["Provider"] not in self.providers:
            return False
        if self.max_price is not None and not (price < self.max_price or self.price_inclusive and
                                               price == self.max_price):
            return False
        if self.byod is not None and as_bool(plan["BYOD"]) != self.byod:
            return False
        if self.hotspot is not None and as_bool(plan["Hotspot"]) != self.hotspot:
            return False
        # a plan whose notes name no region is sold everywhere
        regions = [region for region in REGIONS if region in plan["Notes"]]
        if self.region and regions and self.region not in regions:
            return False
        return not self.student or "Student" in plan["Notes"]


def parse_constraints(question: str) -> Constraints:
    text = question.lower()
    words = set(re.findall(r"[a-z]+", text))
    price = MAX_PRICE.search(text)
    own_device = bool(words & {"byod", "byop"}) or "bring your own" in text or "own phone" in text
    financed = bool(words & {"financing", "financed", "smartpay"})
    no_hotspot = re.search(r"\b(no|without)( a)? hotspot", text)
    return Constraints(
        providers=tuple(name for key, name in PROVIDERS.items() if key in words),
        max_price=float(price.group(2)) if price else None,
        price_inclusive=bool(price) and price.group(1).startswith(INCLUSIVE),
        byod=None if own_device == financed else own_device,      # both or neither mentioned: no limit
        hotspot=(not no_hotspot) if words & {"hotspot", "tethering"} else None,
        region=next((region for region in REGIONS if region.lower() in words), None),
        student=bool(words & {"student", "students"}),
    )
