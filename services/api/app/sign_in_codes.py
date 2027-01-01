"""One-time codes, wrong tries, locks and send limits. All in Redis, where they expire."""

import hashlib
import hmac
import ipaddress
import secrets
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from redis import Redis

from app.config import Settings, get_settings
from app.contacts import Contact

CODE_SECONDS = 10 * 60
MAX_WRONG_TRIES = 5
LOCK_SECONDS = 15 * 60
SEND_WINDOW_SECONDS = 60 * 60
MAX_SENDS_PER_CONTACT = 3
# Higher, because a home, campus or mobile network can share one address.
MAX_SENDS_PER_IP = 20


class CodeProblem(Exception):
    """Why a code was not sent or accepted. `code` is part of the API."""

    code: str


class WrongCode(CodeProblem):
    code = "wrong_code"

    def __init__(self, tries_left: int) -> None:
        self.tries_left = tries_left


class ExpiredCode(CodeProblem):
    code = "expired_code"


class WaitProblem(CodeProblem):
    def __init__(self, retry_after: int) -> None:
        self.retry_after = max(1, retry_after)


class Locked(WaitProblem):
    code = "locked"


class TooManyCodes(WaitProblem):
    code = "too_many_codes"


class SignInCodes:
    def __init__(self, redis: Redis, secret: str, prefix: str = "sign-in") -> None:
        self.redis = redis
        self.secret = secret.encode()
        self.prefix = prefix

    def _hash(self, *parts: str) -> str:
        """Keyed, because 6 digits and phone numbers are quick to guess from a plain hash."""
        return hmac.new(self.secret, "\0".join(parts).encode(), hashlib.sha256).hexdigest()

    def key(self, name: str, value: str) -> str:
        return f"{self.prefix}:{name}:{self._hash(name, value)}"

    def _check_lock(self, contact: Contact) -> None:
        seconds = self.redis.ttl(self.key("lock", contact.value))
        if seconds > 0:
            raise Locked(seconds)

    def _count_send(self, key: str, limit: int) -> None:
        with self.redis.pipeline() as pipe:
            pipe.incr(key).expire(key, SEND_WINDOW_SECONDS, nx=True).ttl(key)
            count, _, seconds = pipe.execute()
        if count > limit:
            raise TooManyCodes(seconds)

    def create(self, contact: Contact, ip: str) -> str:
        """Counts one send and returns a new code, which replaces any earlier one."""
        self._check_lock(contact)
        self._count_send(self.key("sent-ip", network(ip)), MAX_SENDS_PER_IP)
        self._count_send(self.key("sent", contact.value), MAX_SENDS_PER_CONTACT)
        code = f"{secrets.randbelow(10**6):06d}"
        code_hash = self._hash("code", contact.value, code)
        self.redis.set(self.key("code", contact.value), code_hash, ex=CODE_SECONDS)
        return code

    def undo(self, contact: Contact) -> None:
        """The code never arrived, so it doesn't use up one of the fan's three."""
        self.redis.delete(self.key("code", contact.value))
        self.redis.decr(self.key("sent", contact.value))

    def check(self, contact: Contact, code: str) -> None:
        """Returns if the code is right. Each code works once."""
        self._check_lock(contact)
        code_key = self.key("code", contact.value)
        tries_key = self.key("tries", contact.value)
        stored = self.redis.get(code_key)
        if stored is None:
            raise ExpiredCode

        # Counted before comparing, so guesses sent at the same moment can't pass the limit.
        with self.redis.pipeline() as pipe:
            pipe.incr(tries_key).expire(tries_key, LOCK_SECONDS)
            tries, _ = pipe.execute()
        if tries > MAX_WRONG_TRIES:
            raise Locked(LOCK_SECONDS)

        if hmac.compare_digest(stored, self._hash("code", contact.value, code).encode()):
            # Only one request can delete it, so only one can sign in with it.
            if not self.redis.delete(code_key):
                raise ExpiredCode
            self.redis.delete(tries_key)
            return

        if tries == MAX_WRONG_TRIES:
            self.redis.set(self.key("lock", contact.value), 1, ex=LOCK_SECONDS)
            self.redis.delete(code_key)
            raise Locked(LOCK_SECONDS)
        raise WrongCode(MAX_WRONG_TRIES - tries)


def network(ip: str) -> str:
    """One IPv6 customer has a whole /64 of addresses, so they count as one."""
    try:
        address = ipaddress.ip_address(ip)
    except ValueError:
        return ip
    if address.version == 6:
        return str(ipaddress.ip_network((address, 64), strict=False))
    return str(address)


def get_sign_in_codes(
    settings: Annotated[Settings, Depends(get_settings)],
) -> Iterator[SignInCodes]:
    client = Redis.from_url(
        settings.redis_url.get_secret_value(), socket_connect_timeout=3, socket_timeout=3
    )
    try:
        yield SignInCodes(client, settings.auth_secret.get_secret_value())
    finally:
        client.close()
