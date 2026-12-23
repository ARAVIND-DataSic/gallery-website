from datetime import datetime

from pydantic import BaseModel, Field


class CartItemRequest(BaseModel):
    artwork_id: str = Field(min_length=1, alias="artworkId")
    quantity: int = Field(default=1, ge=1)

    model_config = {"populate_by_name": True}


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1)


class CartItemResponse(BaseModel):
    artworkId: str
    title: str
    quantity: int
    priceCents: int
    lineTotalCents: int
    stock: int


class CartResponse(BaseModel):
    items: list[CartItemResponse]
    subtotalCents: int


class QuoteItemRequest(BaseModel):
    artworkId: str = Field(min_length=1)
    quantity: int = Field(ge=1)


class QuoteRequest(BaseModel):
    items: list[QuoteItemRequest] = Field(min_length=1)


class QuoteItemResponse(BaseModel):
    artworkId: str
    title: str
    quantity: int
    unitPriceCents: int
    lineTotalCents: int


class QuoteResponse(BaseModel):
    quoteId: str
    currency: str
    items: list[QuoteItemResponse]
    subtotalCents: int
    shippingCents: int
    taxCents: int
    totalCents: int
    expiresAt: datetime


class OrderCreateRequest(BaseModel):
    quoteId: str = Field(min_length=1)


class OrderItemResponse(BaseModel):
    artworkId: str
    title: str
    quantity: int
    unitPriceCents: int
    lineTotalCents: int


class OrderResponse(BaseModel):
    id: str
    status: str
    currency: str
    subtotalCents: int
    shippingCents: int
    taxCents: int
    totalCents: int
    items: list[OrderItemResponse]
    createdAt: datetime


class PaymentInitiateRequest(BaseModel):
    orderId: str


class PaymentResponse(BaseModel):
    id: str
    orderId: str
    provider: str
    providerReference: str | None
    amountCents: int
    currency: str
    status: str


class WebhookRequest(BaseModel):
    eventId: str
    orderId: str
    status: str
