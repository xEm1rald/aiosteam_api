from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class Action(BaseModel):
    model_config = ConfigDict(extra='ignore')
    link: Optional[str] = None
    name: Optional[str] = None


class DescriptionLine(BaseModel):
    model_config = ConfigDict(extra='ignore')
    type: Optional[str] = None
    value: Optional[str] = None
    name: Optional[str] = None
    color: Optional[str] = None


class Tag(BaseModel):
    model_config = ConfigDict(extra='ignore')
    category: Optional[str] = None
    internal_name: Optional[str] = None
    localized_category_name: Optional[str] = None
    localized_tag_name: Optional[str] = None
    color: Optional[str] = None


class ItemDescription(BaseModel):
    model_config = ConfigDict(extra='ignore')

    appid: Optional[int] = None
    classid: Optional[str] = None
    instanceid: Optional[str] = None
    currency: Optional[int] = None
    background_color: Optional[str] = None
    icon_url: Optional[str] = None
    descriptions: Optional[List[DescriptionLine]] = None
    tradable: Optional[int] = None
    actions: Optional[List[Action]] = None
    name: Optional[str] = None
    name_color: Optional[str] = None
    type: Optional[str] = None
    market_name: Optional[str] = None
    market_hash_name: Optional[str] = None
    market_actions: Optional[List[Action]] = None
    commodity: Optional[int] = None
    market_tradable_restriction: Optional[int] = None
    market_marketable_restriction: Optional[int] = None
    marketable: Optional[int] = None
    tags: Optional[List[Tag]] = None
    sealed: Optional[int] = None
    market_bucket_group_name: Optional[str] = None
    market_bucket_group_id: Optional[str] = None
    sealed_type: Optional[int] = None
    market_buy_country_restriction: Optional[str] = None


class Asset(BaseModel):
    assetid: str
    item_description: ItemDescription
    amount: int