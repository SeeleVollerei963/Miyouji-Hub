"""游戏模块注册表：主程序只做网络/托盘，游戏逻辑按模块挂载。"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GameModule:
    game: str
    name: str
    title: str
    accent: str
    ready: bool = True


MODULES: dict[str, GameModule] = {}


def register(module: GameModule) -> GameModule:
    MODULES[module.game] = module
    return module


def get(game: str) -> GameModule | None:
    return MODULES.get(game)


def all_modules() -> list[GameModule]:
    return list(MODULES.values())


# 注册内置模块（导入即注册）
from app.modules import genshin  # noqa: E402,F401
