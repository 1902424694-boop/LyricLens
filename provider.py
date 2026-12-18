"""OpenAI-compatible requests. Keep the address, credentials and transport together."""

from __future__ import annotations

import asyncio
import ipaddress
import socket
from functools import partial

import httpx
from fastapi import HTTPException
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AsyncOpenAI,
    OpenAIError,
)

from prompts import SYSTEM_PROMPT


def _public_ip(address: str) -> bool:
    ip = ipaddress.ip_address(address)
    if isinstance(ip, ipaddress.IPv6Address):
        if ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        elif ip.is_site_local or ip.sixtofour or ip.teredo or ip in ipaddress.ip_network("64:ff9b::/96"):
            return False
    return ip.is_global and not (ip.is_multicast or ip.is_reserved or ip.is_loopback or ip.is_link_local)


async def _resolve_public_host(host: str, port: int) -> str:
    """Check every address and bind the request to one of the checked IPs."""
    try:
        records = await asyncio.wait_for(
            asyncio.get_running_loop().getaddrinfo(host, port, type=socket.SOCK_STREAM),
            timeout=5,
        )
    except (OSError, UnicodeError, TimeoutError):
        raise HTTPException(400, "无法解析自定义 API 地址，请检查域名。") from None
    addresses = [record[4][0] for record in records]
    if not addresses or not all(_public_ip(addr) for addr in addresses):
        raise HTTPException(400, "自定义地址仅允许公网 HTTPS 服务。本地模型请在服务器上配置。")
    return addresses[0]


async def _prepare_custom_request(request: httpx.Request, *, api_key: str) -> None:
    # Build headers from scratch. The SDK can inherit OPENAI_CUSTOM_HEADERS,
    # organization and project IDs from the server environment.
    request.headers = httpx.Headers(
        {
            "Host": request.url.netloc.decode("ascii"),
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Content-Length": str(len(request.content)),
            "Accept": "application/json",
            "Accept-Encoding": "identity",
        }
    )
    # Keep Host and the TLS certificate name while connecting directly to the
    # checked IP, avoiding a second DNS lookup.
    host = request.url.raw_host.decode("ascii")
    address = await _resolve_public_host(host, request.url.port or 443)
    request.extensions["sni_hostname"] = host
    request.url = request.url.copy_with(host=address)


def _check_base_url(base_url: str, *, custom: bool) -> None:
    try:
        url = httpx.URL(base_url)
        if (
            not url.host
            or url.scheme not in (("https",) if custom else ("https", "http"))
            or any(c in base_url for c in "@?#\\%")
            or any(c.isspace() or ord(c) < 32 for c in base_url)
            or (url.port is not None and not 1 <= url.port <= 65535)
        ):
            raise ValueError
    except (httpx.InvalidURL, ValueError, UnicodeError):
        if custom:
            raise HTTPException(
                400, "请输入有效的公网 HTTPS API 地址，不能包含凭证、查询参数或片段。"
            ) from None
        raise HTTPException(500, "服务器的默认 API 地址配置无效。") from None


def _unsupported_format(exc: APIStatusError) -> bool:
    """Retry only explicit rejections of the optional JSON mode."""
    if exc.status_code not in (400, 422):
        return False
    error = exc.body if isinstance(exc.body, dict) else {}
    message = str(error.get("message", exc.message)).lower()
    field = str(error.get("param", "")).lower()
    code = str(error.get("code", "")).lower()
    return ("response_format" in field or "response_format" in message) and (
        code in {"unsupported_parameter", "unsupported_value", "unknown_parameter"}
        or any(
            marker in message
            for marker in (
                "unsupported",
                "not supported",
                "does not support",
                "unknown parameter",
                "unrecognized",
                "not permitted",
                "not allowed",
                "不支持",
            )
        )
    )


def _status_error(status: int) -> HTTPException:
    if status in (401, 403):
        return HTTPException(status, "模型服务拒绝了凭证，请检查 API Key 和模型权限。")
    if status == 429:
        return HTTPException(429, "模型服务限流或额度不足，请检查额度并稍后再试。")
    if status in (408, 504):
        return HTTPException(504, "模型服务响应超时，请稍后再试。")
    if status in (400, 404, 422):
        return HTTPException(502, "模型服务拒绝了请求，请核对地址、模型名称和输入长度。")
    return HTTPException(502, "模型服务暂时不可用，请核对配置或稍后再试。")


async def request_analysis(*, api_key: str, base_url: str, model: str, user_prompt: str, custom: bool) -> str:
    _check_base_url(base_url, custom=custom)
    params = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.4,
    }
    try:
        async with (
            asyncio.timeout(100),
            httpx.AsyncClient(
                follow_redirects=False,
                trust_env=False,
                event_hooks={"request": [partial(_prepare_custom_request, api_key=api_key)]}
                if custom
                else {},
            ) as http_client,
        ):
            client = AsyncOpenAI(
                api_key=api_key,
                base_url=base_url,
                http_client=http_client,
                max_retries=0,
                timeout=httpx.Timeout(90, connect=10),
            )
            try:
                response = await client.chat.completions.create(
                    **params, response_format={"type": "json_object"}
                )
            except APIStatusError as exc:
                if not _unsupported_format(exc):
                    raise
                response = await client.chat.completions.create(**params)
        content = response.choices[0].message.content
        if not isinstance(content, str) or not content.strip():
            raise ValueError
        return content
    except APIStatusError as exc:
        raise _status_error(exc.status_code) from None
    except (APITimeoutError, TimeoutError):
        raise HTTPException(504, "模型服务响应超时，请稍后再试。") from None
    except APIConnectionError as exc:
        # The SDK wraps exceptions raised by HTTPX request hooks.
        if isinstance(exc.__cause__, HTTPException):
            raise exc.__cause__ from None
        raise HTTPException(502, "无法连接模型服务，请检查网络和 API 地址。") from None
    except (OpenAIError, httpx.HTTPError, AttributeError, LookupError, TypeError, ValueError, RecursionError):
        # Provider errors can contain headers, credentials, lyrics or entire responses.
        raise HTTPException(502, "模型服务返回了无法读取的响应。") from None
