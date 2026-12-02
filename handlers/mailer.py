"""Отправка ссылки на Google Form через веб-приложение Google Apps Script."""

import asyncio
import json
import urllib.error
import urllib.request

from config import Settings


class MailNotConfigured(Exception):
    """Адрес скрипта или секрет не заданы."""


class MailDeliveryError(Exception):
    """Скрипт не принял запрос или не отправил письмо."""


class _KeepPostRedirect(urllib.request.HTTPRedirectHandler):
    """Apps Script отвечает 302. Само письмо уже отправлено, тело ответа — по Location."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _send_sync(settings: Settings, to_addr: str) -> None:
    if not settings.google_form_url:
        raise MailDeliveryError("GOOGLE_FORM_URL не задан")
    payload = json.dumps(
        {
            "token": settings.google_script_token,
            "email": to_addr,
            "formUrl": settings.google_form_url,
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        settings.google_script_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    opener = urllib.request.build_opener(_KeepPostRedirect)
    try:
        try:
            with opener.open(request, timeout=20) as response:
                raw = response.read()
        except urllib.error.HTTPError as exc:
            if exc.code not in (301, 302, 303, 307, 308):
                raise MailDeliveryError(f"HTTP {exc.code}") from exc
            location = exc.headers.get("Location")
            if not location:
                raise MailDeliveryError("скрипт не вернул ответ") from exc
            with urllib.request.urlopen(location, timeout=20) as response:
                raw = response.read()
    except urllib.error.URLError as exc:
        raise MailDeliveryError(str(exc.reason)) from exc

    try:
        result = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise MailDeliveryError("скрипт вернул не JSON") from exc
    if not result.get("ok"):
        raise MailDeliveryError(str(result.get("error") or "отказ скрипта"))


async def send_form_link(settings: Settings, to_addr: str) -> None:
    if not settings.script_ready():
        raise MailNotConfigured
    await asyncio.to_thread(_send_sync, settings, to_addr)
