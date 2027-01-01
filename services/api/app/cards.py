"""Saving a card for a pledge (FR-PAY-01) and removing it again. Nothing is charged here.

A pledge becomes active, and counts, only when Stripe tells this API that the card is saved:
by a signed webhook for a new card, or by a direct check for one the fan already has.
"""

import logging
import uuid
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Header, Request
from pydantic import BaseModel
from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.auth import CurrentUser, problem
from app.db import get_session
from app.models import PaymentMethod, Pledge, User
from app.payments import BadSignature, CardProvider, PaymentError, get_card_provider
from app.pledges import PledgeOut, card_is_needed, describe, lock_open_show

logger = logging.getLogger(__name__)
router = APIRouter(tags=["cards"])
DbSession = Annotated[Session, Depends(get_session)]

# Stripe resends a webhook for up to three days. After that it is not coming.
WEBHOOK_WAIT = timedelta(days=4)


def require_provider(
    provider: Annotated[CardProvider | None, Depends(get_card_provider)],
) -> CardProvider:
    if provider is None:
        raise problem(503, "payments_off")
    return provider


Provider = Annotated[CardProvider, Depends(require_provider)]


class CardSetupOut(BaseModel):
    # Lets the fan's browser finish this one card form. Never log it.
    client_secret: str


class CardChoice(BaseModel):
    card: uuid.UUID


def lock_waiting_pledge(
    db: Session, pledge_id: uuid.UUID, user_id: uuid.UUID, now: datetime
) -> Pledge:
    """The fan's own pledge, if a card can still be saved for it.

    Show times are always locked before pledges, so two requests can't block each other.
    """
    mine = select(Pledge).where(Pledge.id == pledge_id, Pledge.user_id == user_id)
    found = db.scalar(mine)
    if found is None:
        raise problem(404, "not_found")
    is_open = lock_open_show(db, found.show_time_id, now) is not None
    pledge = db.scalar(mine.with_for_update().execution_options(populate_existing=True))
    if pledge is None:
        raise problem(404, "not_found")
    if pledge.status == "active":
        raise problem(409, "card_saved")
    if not is_open or pledge.status != "pending_card" or pledge.card_due_at <= now:
        raise problem(409, "pledge_closed")
    return pledge


def get_customer(db: Session, user_id: uuid.UUID, provider: CardProvider) -> str:
    """One Stripe customer for each fan. The lock stops two being made at once."""
    user = db.get_one(User, user_id, with_for_update=True, populate_existing=True)
    if user.stripe_customer_id is None:
        user.stripe_customer_id = provider.create_customer(user_id)
    customer_id = user.stripe_customer_id
    db.commit()
    return customer_id


@router.post("/pledges/{pledge_id}/card-setup")
def start_card_setup(
    pledge_id: uuid.UUID, user: CurrentUser, db: DbSession, provider: Provider
) -> CardSetupOut:
    """Called when the fan submits the card form. Trying again continues the same setup."""
    user_id = user.id
    lock_waiting_pledge(db, pledge_id, user_id, datetime.now(UTC))
    try:
        customer_id = get_customer(db, user_id, provider)
        pledge = lock_waiting_pledge(db, pledge_id, user_id, datetime.now(UTC))
        old_id = pledge.stripe_setup_intent_id
        setup = provider.get_setup(old_id) if old_id else None
        if setup and setup.is_finished:
            # The card is saved, and the webhook is on its way.
            raise problem(409, "card_saving")
        if setup is None or setup.status == "canceled":
            setup = provider.create_setup(customer_id, pledge_id, old_id)
            pledge.stripe_setup_intent_id = setup.id
    except PaymentError:
        raise problem(502, "failed") from None
    db.commit()
    return CardSetupOut(client_secret=setup.client_secret)


@router.post("/pledges/{pledge_id}/card")
def use_saved_card(
    pledge_id: uuid.UUID, body: CardChoice, user: CurrentUser, db: DbSession, provider: Provider
) -> PledgeOut:
    """Uses a card the fan saved for another live pledge, once Stripe confirms it is theirs."""
    now = datetime.now(UTC)
    pledge = lock_waiting_pledge(db, pledge_id, user.id, now)
    # The lock stops the card being removed at the same moment.
    card = db.scalar(
        select(PaymentMethod)
        .where(PaymentMethod.id == body.card, PaymentMethod.user_id == user.id, card_is_needed())
        .with_for_update()
    )
    if card is None:
        raise problem(409, "card_not_available")
    try:
        found = provider.get_card(card.stripe_payment_method_id)
    except PaymentError:
        raise problem(502, "failed") from None
    if not user.stripe_customer_id or found.customer_id != user.stripe_customer_id:
        logger.error("A saved card is not attached to its fan's Stripe customer")
        raise problem(409, "card_not_available")
    pledge.status, pledge.payment_method_id = "active", card.id
    db.commit()
    return describe(db, pledge, now)


async def read_body(request: Request) -> bytes:
    # The signature covers the exact bytes, so this must not be parsed first.
    return await request.body()


@router.post("/webhooks/payments", status_code=204)
def payment_webhook(
    body: Annotated[bytes, Depends(read_body)],
    db: DbSession,
    provider: Provider,
    stripe_signature: Annotated[str | None, Header()] = None,
) -> None:
    """Events from Stripe. They can arrive twice, late or out of order."""
    try:
        event = provider.read_event(body, stripe_signature)
        if event["type"] == "setup_intent.succeeded":
            save_card(
                db,
                provider,
                event["data"]["object"],
                datetime.fromtimestamp(event["created"], UTC),
            )
    except BadSignature:
        raise problem(400, "bad_signature") from None
    except PaymentError:
        # Any error makes Stripe send the event again later.
        raise problem(503, "failed") from None


def save_card(db: Session, provider: CardProvider, setup: dict, saved_at: datetime) -> None:
    """Counts the pledge, or removes the card if it was saved too late."""
    this_setup = select(Pledge).where(Pledge.stripe_setup_intent_id == setup["id"])
    found = db.scalar(this_setup)
    if found is None:
        # Already handled, or made by something else that shares the Stripe account.
        return
    is_open = lock_open_show(db, found.show_time_id, saved_at) is not None
    pledge = db.scalar(this_setup.with_for_update().execution_options(populate_existing=True))
    if pledge is None:
        return
    user = db.get_one(User, pledge.user_id)
    card = provider.get_card(setup["payment_method"])
    in_time = pledge.status == "pending_card" and saved_at <= pledge.card_due_at
    if is_open and in_time and card.customer_id and card.customer_id == user.stripe_customer_id:
        row = PaymentMethod(
            user_id=user.id,
            stripe_payment_method_id=card.id,
            brand=card.brand,
            last4=card.last4,
        )
        db.add(row)
        db.flush()
        pledge.status, pledge.payment_method_id = "active", row.id
    else:
        provider.remove_card(card.id)
        if pledge.status == "pending_card":
            pledge.status = "expired"
    pledge.stripe_setup_intent_id = None
    db.commit()


def remove_unused_cards(db: Session, provider: CardProvider) -> int:
    """Removes every card that no live pledge needs, for example after a missed target.

    Returns how many were removed. One that fails is tried again on the next run.
    """
    removed = 0
    unused = select(PaymentMethod.id).where(~card_is_needed())
    for card_id in db.scalars(unused).all():
        # Checked again under a lock: the fan may have just used it for another pledge.
        card = db.scalar(
            select(PaymentMethod)
            .where(PaymentMethod.id == card_id)
            .with_for_update(skip_locked=True)
            .execution_options(populate_existing=True)
        )
        if card and not db.scalar(select(card_is_needed()).where(PaymentMethod.id == card_id)):
            try:
                provider.remove_card(card.stripe_payment_method_id)
            except PaymentError:
                logger.warning("A saved card could not be removed yet")
            else:
                db.delete(card)
                removed += 1
        db.commit()
    return removed


def close_unfinished_setups(db: Session, provider: CardProvider) -> int:
    """Cancels card forms left open by pledges that expired, were cancelled or got a card."""
    now = datetime.now(UTC)
    left_open = and_(
        Pledge.stripe_setup_intent_id.is_not(None),
        or_(Pledge.status != "pending_card", Pledge.card_due_at <= now),
    )
    closed = 0
    for pledge_id in db.scalars(select(Pledge.id).where(left_open)).all():
        pledge = db.scalar(
            select(Pledge)
            .where(Pledge.id == pledge_id, left_open)
            .with_for_update(skip_locked=True)
            .execution_options(populate_existing=True)
        )
        if pledge:
            try:
                setup = provider.get_setup(pledge.stripe_setup_intent_id)
                # A card saved in time still counts, so give its webhook time to arrive.
                may_count = (
                    setup.is_finished
                    and pledge.status == "pending_card"
                    and pledge.card_due_at > now - WEBHOOK_WAIT
                )
                if not may_count:
                    if setup.is_finished and setup.card_id:
                        provider.remove_card(setup.card_id)
                    elif setup.status != "canceled":
                        provider.cancel_setup(setup.id)
                    pledge.stripe_setup_intent_id = None
                    closed += 1
            except PaymentError:
                logger.warning("An unfinished card form could not be closed yet")
        db.commit()
    return closed
