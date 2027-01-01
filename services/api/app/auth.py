"""Sign in with a one-time code (FR-AUTH-01), sessions and sign-out."""

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.code_delivery import DeliveryError, Senders, get_senders
from app.config import Settings, get_settings
from app.contacts import Contact, ContactKind, parse_contact
from app.db import get_session
from app.models import SignInSession, User
from app.sign_in_codes import (
    CodeProblem,
    SignInCodes,
    WaitProblem,
    WrongCode,
    get_sign_in_codes,
)

router = APIRouter(tags=["sign in"])
SESSION_LENGTH = timedelta(days=30)

DbSession = Annotated[Session, Depends(get_session)]
AppSettings = Annotated[Settings, Depends(get_settings)]
Codes = Annotated[SignInCodes, Depends(get_sign_in_codes)]
AvailableSenders = Annotated[Senders, Depends(get_senders)]
Bearer = Annotated[
    HTTPAuthorizationCredentials | None,
    Depends(HTTPBearer(auto_error=False, scheme_name="Session")),
]


class SignInOptions(BaseModel):
    # What fans can sign in with. The first is the one to ask for.
    contact_kinds: list[ContactKind]


class CodeRequest(BaseModel):
    contact: str = Field(max_length=254)


class CodeSent(BaseModel):
    kind: ContactKind


class CodeCheck(BaseModel):
    contact: str = Field(max_length=254)
    code: str = Field(max_length=20)


class NewSession(BaseModel):
    token: str
    expires_at: datetime


class Me(BaseModel):
    name: str | None
    # Enough for a fan to recognise their own number.
    phone_last3: str | None
    email: str | None
    phone_verified: bool


def problem(status: int, code: str, **details: int) -> HTTPException:
    return HTTPException(status, {"code": code, **details})


def as_http(error: CodeProblem) -> HTTPException:
    if isinstance(error, WaitProblem):
        return problem(429, error.code, retry_after=error.retry_after)
    if isinstance(error, WrongCode):
        return problem(400, error.code, tries_left=error.tries_left)
    return problem(400, error.code)


def hash_token(token: str) -> str:
    # A plain hash is enough here: the token is 256 random bits, so it can't be guessed.
    return hashlib.sha256(token.encode()).hexdigest()


def get_client_ip(
    request: Request,
    settings: AppSettings,
    x_client_ip: Annotated[str | None, Header()] = None,
    x_web_key: Annotated[str | None, Header()] = None,
) -> str:
    """The visitor's address. The web app passes it on, and proves itself with a key."""
    key = settings.web_api_key
    if (
        key
        and x_client_ip
        and secrets.compare_digest((x_web_key or "").encode(), key.get_secret_value().encode())
    ):
        return x_client_ip
    return request.client.host if request.client else "unknown"


def read_contact(text: str, senders: Senders, settings: Settings) -> Contact:
    contact = parse_contact(text, allow_test_numbers=settings.code_delivery == "console")
    if contact is None or contact.kind not in senders:
        raise problem(422, "invalid_contact")
    return contact


def check_code(codes: SignInCodes, contact: Contact, code: str) -> None:
    try:
        codes.check(contact, "".join(code.split()))
    except CodeProblem as error:
        raise as_http(error) from None


def get_current_user(db: DbSession, bearer: Bearer) -> User:
    user = bearer and db.scalar(
        select(User)
        .join(SignInSession, SignInSession.user_id == User.id)
        .where(
            SignInSession.token_hash == hash_token(bearer.credentials),
            SignInSession.expires_at > datetime.now(UTC),
        )
    )
    if not user:
        raise problem(401, "signed_out")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


@router.get("/auth/options")
def sign_in_options(senders: AvailableSenders) -> SignInOptions:
    return SignInOptions(contact_kinds=list(senders))


@router.post("/auth/codes", status_code=202)
def send_code(
    body: CodeRequest,
    codes: Codes,
    senders: AvailableSenders,
    settings: AppSettings,
    ip: Annotated[str, Depends(get_client_ip)],
) -> CodeSent:
    """The reply is the same whether or not the contact has an account."""
    contact = read_contact(body.contact, senders, settings)
    try:
        code = codes.create(contact, ip)
    except CodeProblem as error:
        raise as_http(error) from None
    try:
        senders[contact.kind].send(contact, code)
    except DeliveryError:
        codes.undo(contact)
        raise problem(502, "not_sent") from None
    return CodeSent(kind=contact.kind)


@router.post("/auth/sessions", status_code=201)
def sign_in(
    body: CodeCheck,
    db: DbSession,
    codes: Codes,
    senders: AvailableSenders,
    settings: AppSettings,
    bearer: Bearer,
) -> NewSession:
    """Creates the account on first sign-in. Every sign-in gets a new token."""
    contact = read_contact(body.contact, senders, settings)
    check_code(codes, contact, body.code)

    now = datetime.now(UTC)
    column, verified = (
        ("phone_e164", "phone_verified_at")
        if contact.kind == "phone"
        else ("email", "email_verified_at")
    )
    # One statement, so two sign-ins at once can't make two accounts (BRU-01).
    user_id = db.scalar(
        insert(User)
        .values({column: contact.value, verified: now})
        .on_conflict_do_update(index_elements=[column], set_={verified: now, "updated_at": now})
        .returning(User.id)
    )
    db.execute(
        delete(SignInSession).where(
            SignInSession.user_id == user_id, SignInSession.expires_at <= now
        )
    )
    if bearer:
        # This device's old session is replaced, not left behind.
        end_session(db, bearer.credentials)
    token = secrets.token_urlsafe(32)
    session = SignInSession(
        user_id=user_id, token_hash=hash_token(token), expires_at=now + SESSION_LENGTH
    )
    db.add(session)
    db.commit()
    return NewSession(token=token, expires_at=now + SESSION_LENGTH)


def end_session(db: Session, token: str) -> None:
    db.execute(delete(SignInSession).where(SignInSession.token_hash == hash_token(token)))


@router.delete("/auth/sessions/current", status_code=204)
def sign_out(db: DbSession, bearer: Bearer) -> None:
    """Also succeeds if the session has already ended."""
    if bearer:
        end_session(db, bearer.credentials)
        db.commit()


@router.get("/me")
def get_me(user: CurrentUser) -> Me:
    return Me(
        name=user.name,
        phone_last3=user.phone_e164[-3:] if user.phone_e164 else None,
        email=user.email,
        phone_verified=user.phone_verified_at is not None,
    )


@router.post("/me/phone")
def add_phone(
    body: CodeCheck,
    user: CurrentUser,
    db: DbSession,
    codes: Codes,
    senders: AvailableSenders,
    settings: AppSettings,
) -> Me:
    """Lets a fan who joined by email become a verified fan."""
    contact = read_contact(body.contact, senders, settings)
    if contact.kind != "phone":
        raise problem(422, "invalid_contact")
    if user.phone_verified_at:
        raise problem(409, "already_has_phone")
    check_code(codes, contact, body.code)
    user.phone_e164, user.phone_verified_at = contact.value, datetime.now(UTC)
    try:
        db.commit()
    except IntegrityError:
        # Safe to say: the fan has just proved the number is theirs.
        db.rollback()
        raise problem(409, "phone_has_account") from None
    return get_me(user)
