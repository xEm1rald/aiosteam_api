import re
from typing import Optional, Any
from pydantic import BaseModel, ConfigDict, field_validator
from ..enums import CurrencyCode

class PriceInfo(BaseModel):
    model_config = ConfigDict(extra='ignore')

    success: Optional[bool] = None
    lowest_price: Optional[int] = None
    volume: Optional[int] = None
    median_price: Optional[int] = None
    currency: Optional[CurrencyCode] = None

    @field_validator('lowest_price', 'median_price', 'volume', mode='before')
    @classmethod
    def clean_currency_string(cls, v: Any) -> Optional[int]:
        if v is None:
            return None
        if isinstance(v, int):
            return v

        # Remove all non-numeric characters (removes $, €, pуб, commas, dots)
        # Example: "$1.50" -> "150"
        # Example: "1.234" (volume) -> "1234"
        cleaned = re.sub(r'[^\d]', '', str(v))

        if not cleaned:
            return None

        return int(cleaned)