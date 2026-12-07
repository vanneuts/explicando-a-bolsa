"""Cliente da API de áudio do DarkPlanner (https://app.darkplanner.com.br/api/v1/audio).

A chave vem da variável de ambiente DARKPLANNER_API_KEY (formato dpk_...).
Limites: 10 gerações/min; consultas (/status) no máximo 1/s.
"""
from __future__ import annotations

import os
import re
import time
from dataclasses import dataclass
from pathlib import Path

import requests

BASE = "https://app.darkplanner.com.br/api/v1/audio"

# Vozes com indicação de pt-BR no nome (o campo `language` da API vem vazio).
PTBR_HINT = re.compile(r"portugu|brasil|brazil|\bbr\b|pt-br", re.I)


class DarkPlannerError(RuntimeError):
    pass


@dataclass
class AudioResult:
    job_id: str
    audio: Path
    srt: Path | None
    srt_palavra: Path | None
    srt_tempo: Path | None


class DarkPlanner:
    def __init__(self, api_key: str | None = None, session: requests.Session | None = None):
        self.key = api_key or os.environ.get("DARKPLANNER_API_KEY", "")
        if not self.key:
            raise DarkPlannerError("Defina DARKPLANNER_API_KEY (chave dpk_...)")
        self.http = session or requests.Session()
        self.http.headers["X-API-Key"] = self.key

    def _req(self, method: str, path: str, **kw):
        for tentativa in range(5):
            r = self.http.request(method, f"{BASE}{path}", timeout=60, **kw)
            if r.status_code == 429:
                time.sleep(float(r.headers.get("Retry-After", 2)) + 0.5)
                continue
            if r.status_code >= 400:
                raise DarkPlannerError(f"{method} {path} -> {r.status_code}: {r.text[:300]}")
            return r
        raise DarkPlannerError(f"{method} {path}: rate limit persistente")

    def usage(self) -> dict:
        return self._req("GET", "/usage").json()

    def voices(self) -> list[dict]:
        return self._req("GET", "/voices").json()["voices"]

    def voices_ptbr(self) -> list[dict]:
        return [v for v in self.voices() if PTBR_HINT.search(v["name"])]

    def generate(self, text: str, voice_id: str, title: str | None = None, speed: float = 1.0,
                 **opts) -> str:
        body = {"text": text, "voice_id": voice_id, "speed": speed, **opts}
        if title:
            body["title"] = title
        d = self._req("POST", "/generate", json=body).json()
        if not d.get("success"):
            raise DarkPlannerError(f"generate falhou: {d}")
        return d["job_id"]

    def wait(self, job_id: str, timeout: int = 900, poll: float = 3.0) -> None:
        t0 = time.time()
        while time.time() - t0 < timeout:
            st = self._req("GET", f"/status/{job_id}").json()
            s = st.get("status")
            if s == "completed":
                return
            if s in ("failed", "blocked"):
                raise DarkPlannerError(f"job {job_id} {s}: {st.get('error_message')}")
            time.sleep(max(poll, 1.0))
        raise DarkPlannerError(f"job {job_id} excedeu {timeout}s")

    def download(self, job_id: str, dest: Path) -> AudioResult:
        dest.mkdir(parents=True, exist_ok=True)
        d = self._req("GET", f"/download/{job_id}").json()
        files = {}
        for key, name in [("audio_url", "audio.mp3"), ("srt_url", "legenda.srt"),
                          ("srt_palavra_url", "srtsyncpalavra.srt"),
                          ("srt_tempo_url", "srtsynctempo.srt")]:
            url = d.get(key)
            if not url:
                continue
            r = requests.get(url, timeout=120)
            r.raise_for_status()
            (dest / name).write_bytes(r.content)
            files[key] = dest / name
        if "audio_url" not in files:
            raise DarkPlannerError(f"download sem audio_url: {d}")
        return AudioResult(job_id, files["audio_url"], files.get("srt_url"),
                           files.get("srt_palavra_url"), files.get("srt_tempo_url"))

    def narrate(self, text: str, voice_id: str, dest: Path, **opts) -> AudioResult:
        job = self.generate(text, voice_id, **opts)
        self.wait(job)
        return self.download(job, dest)
