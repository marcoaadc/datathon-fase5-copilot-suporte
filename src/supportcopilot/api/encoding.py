"""Tolerancia a corpos JSON que nao chegam em UTF-8.

O JSON deve ser UTF-8, mas clientes de linha de comando no Windows (``curl`` no cmd, no PowerShell
ou no Git Bash) enviam o texto digitado na pagina de codigo do terminal. Para um servico de suporte
em portugues isso significa que "Como faço a restauração?" chega com bytes invalidos e a requisicao
morre com um 400 generico antes de qualquer validacao.

Este middleware le o corpo (limitado pelo tamanho maximo da API) e, se ele nao for UTF-8 valido,
o reinterpreta como Windows-1252 e segue adiante em UTF-8. A resposta sai com o cabecalho
``X-Body-Transcoded`` para o cliente saber que isso aconteceu. Um corpo que tambem nao e
Windows-1252 valido segue intacto e e recusado adiante com um erro que explica o problema.
"""

from __future__ import annotations

import json
from typing import Any

FALLBACK_ENCODING = "cp1252"
TRANSCODED_HEADER = "X-Body-Transcoded"
STATE_KEY = "body_transcoded"


class BodyEncodingMiddleware:
    """Middleware ASGI puro: precisa substituir o corpo antes de o FastAPI interpreta-lo."""

    def __init__(self, app: Any, max_bytes: int, methods: frozenset[str]) -> None:
        self.app = app
        self.max_bytes = max_bytes
        self.methods = methods

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope["type"] != "http" or scope["method"] not in self.methods:
            await self.app(scope, receive, send)
            return
        length = dict(scope["headers"]).get(b"content-length", b"")
        if not length.isdigit() or int(length) > self.max_bytes:
            # Sem tamanho declarado ou acima do limite: a verificacao da API recusa sem ler o corpo.
            await self.app(scope, receive, send)
            return

        body = b""
        more = True
        while more:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            body += message.get("body", b"")
            more = message.get("more_body", False)
            if len(body) > self.max_bytes:  # Content-Length mentiu
                await self._too_large(send)
                return

        try:
            body.decode("utf-8")
        except UnicodeDecodeError:
            try:
                body = body.decode(FALLBACK_ENCODING).encode("utf-8")
            except UnicodeDecodeError:
                pass  # nem UTF-8 nem Windows-1252: a API responde 400 explicando
            else:
                scope.setdefault("state", {})[STATE_KEY] = True
                scope["headers"] = [
                    (name, str(len(body)).encode() if name == b"content-length" else value)
                    for name, value in scope["headers"]
                ]

        delivered = False

        async def replay() -> dict[str, Any]:
            nonlocal delivered
            if not delivered:
                delivered = True
                return {"type": "http.request", "body": body, "more_body": False}
            return await receive()

        await self.app(scope, replay, send)

    async def _too_large(self, send: Any) -> None:
        payload = json.dumps(
            {
                "error": {
                    "code": "payload_too_large",
                    "message": f"O corpo da requisicao excede {self.max_bytes} bytes.",
                    "details": [],
                },
                "request_id": "-",
            }
        ).encode()
        headers = [(b"content-type", b"application/json"), (b"content-length", str(len(payload)).encode())]
        await send({"type": "http.response.start", "status": 413, "headers": headers})
        await send({"type": "http.response.body", "body": payload})
