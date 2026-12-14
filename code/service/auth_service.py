"""用户与权限模块（组件图 SVC_Auth）：注册与登录（REQ-020）。"""

import base64
import binascii
import hashlib
import hmac
import secrets

from dao import user_dao
from model.user import User

PBKDF2_ITERATIONS = 100_000
SALT_BYTES = 12


def _b64(data: bytes) -> str:
    """URL-safe Base64，去掉尾部填充。"""
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _hash_password(password: str) -> str:
    """密码哈希：PBKDF2-HMAC-SHA256 + 随机盐，存储格式 salt$hash。"""
    salt = secrets.token_bytes(SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return f"{_b64(salt)}${_b64(digest)}"


def _verify_password(password: str, stored: str) -> bool:
    """校验密码；兼容旧版无盐 SHA-256 哈希。"""
    if "$" in stored:
        salt_text, digest_text = stored.split("$", 1)
        try:
            salt = base64.urlsafe_b64decode(
                salt_text + "=" * (-len(salt_text) % 4)
            )
        except (binascii.Error, ValueError, TypeError):
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
        )
        return hmac.compare_digest(_b64(digest), digest_text)
    legacy = hashlib.sha256(password.encode("utf-8")).hexdigest()
    return hmac.compare_digest(stored, legacy)


def register(username: str, password: str) -> User:
    """注册新用户：用户名不重复、用户名与密码非空。"""
    username = username.strip()
    if not username:
        raise ValueError("用户名不能为空")
    if not password:
        raise ValueError("密码不能为空")
    if user_dao.get_by_username(username) is not None:
        raise ValueError("用户名已存在")
    user_id = user_dao.add(username, _hash_password(password))
    return user_dao.get_by_id(user_id)


def login(username: str, password: str) -> User:
    """登录：用户名与密码匹配则返回用户，否则拒绝。"""
    user = user_dao.get_by_username(username.strip())
    if user is None or not _verify_password(password, user.password):
        raise ValueError("用户名或密码错误")
    return user
