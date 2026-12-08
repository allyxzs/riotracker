"""Persistência offline em SQLite e fotos privadas no diretório do usuário."""

import csv
import hashlib
import math
import os
import shutil
import sqlite3
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .data import ACTIONS, BEACHES, CATEGORIES


def app_dir():
    if sys.platform == "win32":
        root = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(root) / "RioTracker"
    root = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    return Path(root) / "riotracker"


def distance_km(a, b):
    r1, r2 = math.radians(a[0]), math.radians(b[0])
    dr = r2 - r1
    dl = math.radians(b[1] - a[1])
    h = math.sin(dr / 2) ** 2 + math.cos(r1) * math.cos(r2) * math.sin(dl / 2) ** 2
    return 6371.0 * 2 * math.asin(min(1, math.sqrt(h)))


def validate_photo(path):
    path = Path(path)
    if not path.is_file() or path.stat().st_size > 12 * 1024 * 1024 or not path.stat().st_size:
        raise ValueError("Escolha uma imagem de até 12 MB.")
    with path.open("rb") as handle:
        head = handle.read(16)
    if head.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if head.startswith(b"RIFF") and head[8:12] == b"WEBP":
        return ".webp"
    raise ValueError("A foto deve ser JPEG, PNG ou WebP válido.")


class Store:
    def __init__(self, root=None):
        self.root = Path(root) if root else app_dir()
        self.root.mkdir(parents=True, exist_ok=True)
        self.photos = self.root / "photos"
        self.photos.mkdir(exist_ok=True)
        self.connection = sqlite3.connect(self.root / "tracker.sqlite3")
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id TEXT PRIMARY KEY, created_at TEXT NOT NULL, beach TEXT NOT NULL,
                category TEXT NOT NULL, action TEXT NOT NULL, quantity INTEGER NOT NULL,
                latitude REAL NOT NULL, longitude REAL NOT NULL, notes TEXT NOT NULL,
                photo TEXT, photo_sha256 TEXT, points INTEGER NOT NULL
            )
        """)
        self.connection.commit()

    def add(self, beach, category, action, quantity, latitude, longitude, notes="", photo=None):
        if beach not in BEACHES or category not in CATEGORIES or action not in ACTIONS:
            raise ValueError("Praia, categoria ou ação inválida.")
        if isinstance(quantity, bool) or not isinstance(quantity, int) or not 1 <= quantity <= 1000:
            raise ValueError("Informe uma quantidade entre 1 e 1000.")
        if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in (latitude, longitude)):
            raise ValueError("Coordenadas inválidas.")
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            raise ValueError("Coordenadas fora do intervalo geográfico.")
        if distance_km((latitude, longitude), BEACHES[beach]) > 3:
            raise ValueError("O ponto está a mais de 3 km da praia escolhida.")
        notes = notes.strip()
        if len(notes) > 500:
            raise ValueError("A descrição deve ter até 500 caracteres.")
        digest = None
        ext = None
        if photo:
            ext = validate_photo(photo)
            digest = hashlib.sha256(Path(photo).read_bytes()).hexdigest()
            if self.connection.execute("SELECT 1 FROM reports WHERE photo_sha256 = ?", (digest,)).fetchone():
                raise ValueError("Esta foto já foi usada em outro registro.")
        record_id = uuid.uuid4().hex
        photo_name = record_id + ext if ext else None
        points = 10 if action == "Recolhimento declarado" else 2
        if photo:
            shutil.copyfile(photo, self.photos / photo_name)
        try:
            with self.connection:
                self.connection.execute(
                    "INSERT INTO reports VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (record_id, datetime.now(timezone.utc).isoformat(), beach, category,
                     action, quantity, latitude, longitude, notes, photo_name, digest, points),
                )
        except Exception:
            if photo_name:
                (self.photos / photo_name).unlink(missing_ok=True)
            raise
        return record_id

    def list(self, beach=None):
        if beach and beach != "Todas":
            return self.connection.execute(
                "SELECT * FROM reports WHERE beach = ? ORDER BY created_at DESC", (beach,)
            ).fetchall()
        return self.connection.execute("SELECT * FROM reports ORDER BY created_at DESC").fetchall()

    def summary(self):
        row = self.connection.execute(
            "SELECT COUNT(*) AS total, COALESCE(SUM(points), 0) AS points, "
            "COALESCE(SUM(CASE WHEN action = 'Recolhimento declarado' THEN 1 ELSE 0 END), 0) "
            "AS collected, COUNT(DISTINCT beach) AS beaches FROM reports"
        ).fetchone()
        categories = self.connection.execute(
            "SELECT category, COUNT(*) AS count FROM reports GROUP BY category ORDER BY count DESC"
        ).fetchall()
        return dict(row), [dict(r) for r in categories]

    def delete(self, record_id):
        row = self.connection.execute("SELECT photo FROM reports WHERE id = ?", (record_id,)).fetchone()
        if row is None:
            return False
        with self.connection:
            self.connection.execute("DELETE FROM reports WHERE id = ?", (record_id,))
        if row["photo"]:
            (self.photos / row["photo"]).unlink(missing_ok=True)
        return True

    def export_csv(self, destination):
        fields = ("id", "created_at", "beach", "category", "action", "quantity",
                  "latitude", "longitude", "notes", "photo", "points")
        with open(destination, "w", newline="", encoding="utf-8-sig") as stream:
            writer = csv.writer(stream)
            writer.writerow(fields)
            for row in self.list():
                writer.writerow([row[field] for field in fields])

    def close(self):
        self.connection.close()
