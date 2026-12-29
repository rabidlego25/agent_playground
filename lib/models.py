"""One thin interface over every model this project can reach.

Experiment code never imports a vendor SDK. It asks for a model by name and gets back a
Completion with token counts and latency attached, so any arm of any experiment can be
run against any backend and the traces stay comparable.

Backends:
  ollama:<model>   local HTTP, free and unlimited -- where sweeps should run
  claude:<model>   the `claude` CLI in print mode; the Pro subscription is scriptable this
                   way, so cross-capability checks need no third-party API key
  groq:<model>, openrouter:<model>, openai-compat:<model>
                   any OpenAI-compatible /chat/completions endpoint (added 2026-11-29).
                   Keys from env: GROQ_API_KEY, OPENROUTER_API_KEY; openai-compat reads
                   OPENAI_COMPAT_URL and optional OPENAI_COMPAT_KEY (e.g. a local
                   llama.cpp `llama-server` or `mlx_lm.server`). Free tiers are rate-limited
                   per day, so these are for confirmation slices, like claude:.
"""

from __future__ import annotations

import json
import os
import subprocess
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
DEFAULT_TIMEOUT = 180


@dataclass
class Completion:
    text: str
    model: str
    tokens_in: int = 0
    tokens_out: int = 0
    latency_ms: float = 0.0
    raw: dict[str, Any] = field(default_factory=dict)
    error: str | None = None

    def __bool__(self) -> bool:
        return self.error is None


class ModelError(RuntimeError):
    pass


class Backend:
    name = "base"

    def complete(self, prompt: str, *, system: str | None = None,
                 temperature: float = 0.7, max_tokens: int = 1024,
                 seed: int | None = None) -> Completion:
        raise NotImplementedError

    def available(self) -> bool:
        raise NotImplementedError


# ollama 0.30.10's effective defaults, pinned 2026-12-04. 0.40.19 (installed 2026-11-30) dropped
# the 1.1 repeat penalty, which cost qwen2.5 -0.156 on multi_hop depth 4 at temperature 0.7;
# sending these restores it (+0.044 [-0.056, +0.144] vs stored, n=30) and keeps new runs
# comparable with every stored local baseline. top_k/top_p are the classic values and were sent
# in the validating run; whether 0.40.19 changed them as well is untested.
# See notes/2026-12-04-ollama-repeat-penalty.md. Recorded in every trace's env.
OLLAMA_DEFAULT_OPTIONS: dict[str, Any] = {
    "repeat_penalty": 1.1, "repeat_last_n": 64, "top_k": 40, "top_p": 0.9,
}


class Ollama(Backend):
    """Local models. Free and unbounded n, which is why arms should be piloted here."""

    name = "ollama"

    def __init__(self, model: str, url: str = OLLAMA_URL,
                 num_ctx: int | None = None, timeout: int = DEFAULT_TIMEOUT,
                 options: dict[str, Any] | None = None):
        self.model, self.url = model, url
        # Sampler options sent on every call, overridden by complete()'s own
        # temperature/num_predict/seed. None means OLLAMA_DEFAULT_OPTIONS; pass {} to get the
        # server's own defaults. An experiment that passes anything else records it in `config`.
        self.options = dict(OLLAMA_DEFAULT_OPTIONS if options is None else options)
        # `num_ctx` is None by default so nothing that ran before this parameter existed
        # changes behaviour. Left unset, ollama serves its own default -- 4096 on 0.30.10,
        # measured 2026-09-21, regardless of the model card: llama3.1 advertises 131072 and
        # is served at 1/32 of it. An experiment that varies context MUST set this, and
        # every trace that does records it in `config`.
        self.num_ctx = num_ctx
        # A 27k-token prefill takes ~171s on an M1 Pro, so the 180s module default is not a
        # ceiling a long-context sweep can live under.
        self.timeout = timeout

    def available(self, retries: int = 2) -> bool:
        # A freshly started `ollama serve` refuses connections for a second or two, so a
        # single probe reports False on a server that is merely still booting.
        for attempt in range(retries + 1):
            try:
                with urllib.request.urlopen(f"{self.url}/api/tags", timeout=10) as r:
                    tags = json.load(r).get("models", [])
                return any(m.get("name", "").startswith(self.model.split(":")[0]) for m in tags)
            except (urllib.error.URLError, OSError, ValueError):
                if attempt == retries:
                    return False
                time.sleep(1.5)
        return False

    def complete(self, prompt, *, system=None, temperature=0.7, max_tokens=1024,
                 seed=None) -> Completion:
        opts: dict[str, Any] = {**self.options, "temperature": temperature,
                                "num_predict": max_tokens}
        if self.num_ctx is not None:
            opts["num_ctx"] = self.num_ctx
        if seed is not None:
            opts["seed"] = seed          # ollama honours this, so arms can be made replayable
        # truncate=False: an over-long prompt is an HTTP 400, not a silent cut. Without it
        # ollama drops the front of the prompt -- to num_ctx-1 tokens on 0.30.10, to
        # ~num_ctx/2 on 0.40.19 (measured 2026-11-30: an 11,243-token graphwalks prompt
        # arrived as 8,191 and 4,098 tokens) -- and the answer is scored as if it saw it all.
        body = {"model": self.model, "prompt": prompt, "stream": False, "options": opts,
                "truncate": False}
        if system:
            body["system"] = system
        req = urllib.request.Request(
            f"{self.url}/api/generate",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
        )
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                d = json.load(r)
        except (urllib.error.URLError, OSError, ValueError) as e:
            return Completion("", self.model, latency_ms=(time.perf_counter() - t0) * 1000,
                              error=f"{type(e).__name__}: {e}")
        return Completion(
            text=d.get("response", ""),
            model=self.model,
            tokens_in=d.get("prompt_eval_count", 0),
            tokens_out=d.get("eval_count", 0),
            latency_ms=(time.perf_counter() - t0) * 1000,
            raw={k: v for k, v in d.items() if k != "response"},
        )


class ClaudeCLI(Backend):
    """Claude through `claude -p`. Subscription-metered, so use it for confirmation
    slices after a local sweep has already located the effect -- not for the sweep."""

    name = "claude"

    def __init__(self, model: str = "sonnet"):
        self.model = model

    def available(self) -> bool:
        try:
            return subprocess.run(["claude", "--version"], capture_output=True,
                                  timeout=15).returncode == 0
        except (OSError, subprocess.SubprocessError):
            return False

    def complete(self, prompt, *, system=None, temperature=0.7, max_tokens=1024,
                 seed=None) -> Completion:
        cmd = ["claude", "-p", "--model", self.model, "--output-format", "json"]
        if system:
            cmd += ["--append-system-prompt", system]
        t0 = time.perf_counter()
        try:
            r = subprocess.run(cmd, input=prompt, capture_output=True, text=True,
                               timeout=DEFAULT_TIMEOUT)
        except (OSError, subprocess.SubprocessError) as e:
            return Completion("", self.model, latency_ms=(time.perf_counter() - t0) * 1000,
                              error=f"{type(e).__name__}: {e}")
        lat = (time.perf_counter() - t0) * 1000
        if r.returncode != 0:
            return Completion("", self.model, latency_ms=lat, error=r.stderr.strip()[:500])
        try:
            d = json.loads(r.stdout)
        except ValueError:
            return Completion(r.stdout.strip(), self.model, latency_ms=lat)
        usage = d.get("usage", {}) or {}
        return Completion(
            text=d.get("result", ""),
            model=d.get("modelUsage") and next(iter(d["modelUsage"]), self.model) or self.model,
            tokens_in=usage.get("input_tokens", 0),
            tokens_out=usage.get("output_tokens", 0),
            latency_ms=lat,
            raw={k: v for k, v in d.items() if k != "result"},
        )


class OpenAICompat(Backend):
    """Any OpenAI-compatible chat endpoint, over urllib so no vendor SDK enters the repo.

    Seeds are passed through but most hosted providers do not guarantee determinism, so a
    trace from here is replayable from its stored text, not re-runnable bit-for-bit."""

    name = "openai-compat"
    ENDPOINTS = {
        "groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY"),
        "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY"),
    }

    def __init__(self, model: str, provider: str = "openai-compat",
                 timeout: int = DEFAULT_TIMEOUT):
        self.model, self.provider, self.timeout = model, provider, timeout
        if provider in self.ENDPOINTS:
            self.url, keyvar = self.ENDPOINTS[provider]
            self.key = os.environ.get(keyvar)
        else:
            self.url = os.environ.get("OPENAI_COMPAT_URL", "http://127.0.0.1:8080/v1")
            self.key = os.environ.get("OPENAI_COMPAT_KEY")
        self.url = self.url.rstrip("/")

    def _headers(self) -> dict[str, str]:
        h = {"Content-Type": "application/json"}
        if self.key:
            h["Authorization"] = f"Bearer {self.key}"
        return h

    def available(self) -> bool:
        if self.provider in self.ENDPOINTS and not self.key:
            return False
        try:
            req = urllib.request.Request(f"{self.url}/models", headers=self._headers())
            with urllib.request.urlopen(req, timeout=15) as r:
                ids = [m.get("id", "") for m in json.load(r).get("data", [])]
            return not ids or self.model in ids
        except (urllib.error.URLError, OSError, ValueError):
            return False

    def complete(self, prompt, *, system=None, temperature=0.7, max_tokens=1024,
                 seed=None) -> Completion:
        msgs = ([{"role": "system", "content": system}] if system else []) + \
               [{"role": "user", "content": prompt}]
        body: dict[str, Any] = {"model": self.model, "messages": msgs,
                                "temperature": temperature, "max_tokens": max_tokens}
        if seed is not None:
            body["seed"] = seed
        req = urllib.request.Request(f"{self.url}/chat/completions",
                                     data=json.dumps(body).encode(), headers=self._headers())
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                d = json.load(r)
        except urllib.error.HTTPError as e:
            detail = e.read()[:300].decode(errors="replace")
            return Completion("", self.model, latency_ms=(time.perf_counter() - t0) * 1000,
                              error=f"HTTP {e.code}: {detail}")
        except (urllib.error.URLError, OSError, ValueError) as e:
            return Completion("", self.model, latency_ms=(time.perf_counter() - t0) * 1000,
                              error=f"{type(e).__name__}: {e}")
        usage = d.get("usage", {}) or {}
        choice = (d.get("choices") or [{}])[0]
        return Completion(
            text=(choice.get("message") or {}).get("content") or "",
            model=d.get("model", self.model),
            tokens_in=usage.get("prompt_tokens", 0),
            tokens_out=usage.get("completion_tokens", 0),
            latency_ms=(time.perf_counter() - t0) * 1000,
            raw={k: v for k, v in d.items() if k != "choices"} | {
                "finish_reason": choice.get("finish_reason")},
        )


def get(spec: str) -> Backend:
    """`get("ollama:qwen2.5")` / `get("claude:haiku")`. A bare name is assumed local."""
    backend, _, model = spec.partition(":")
    if not model:
        return Ollama(backend)
    if backend == "ollama":
        return Ollama(model)
    if backend == "claude":
        return ClaudeCLI(model)
    if backend in OpenAICompat.ENDPOINTS or backend == "openai-compat":
        return OpenAICompat(model, provider=backend)
    raise ModelError(f"unknown backend {backend!r} in {spec!r}")
