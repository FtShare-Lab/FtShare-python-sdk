"""ftshare-doc topic API mixins used by ``FtshareClient``."""

from .stock import StockApiMixin
from .hk import HkApiMixin
from .us import UsApiMixin
from .usdark import UsdarkApiMixin
from .index import IndexApiMixin
from .etf import EtfApiMixin
from .lof import LofApiMixin
from .fund import FundApiMixin
from .futures import FuturesApiMixin
from .options import OptionsApiMixin
from .bond import BondApiMixin
from .economic import EconomicApiMixin
from .llm_corpus import LlmCorpusApiMixin
from .spot import SpotApiMixin
from .forex import ForexApiMixin

__all__ = [
    'StockApiMixin',
    'HkApiMixin',
    'UsApiMixin',
    'UsdarkApiMixin',
    'IndexApiMixin',
    'EtfApiMixin',
    'LofApiMixin',
    'FundApiMixin',
    'FuturesApiMixin',
    'OptionsApiMixin',
    'BondApiMixin',
    'EconomicApiMixin',
    'LlmCorpusApiMixin',
    'SpotApiMixin',
    'ForexApiMixin',
]
