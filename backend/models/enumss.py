from enum import Enum

class CurrencyEnum(str, Enum):
    dollar = "dollar"
    euro   = "euro"
    yen    = "yen"
    pound  = "pound"
