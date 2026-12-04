# -*- coding: utf-8 -*-
"""Блок-схема процесса управления изменениями (PNG для документа 4)."""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "flow_change.png")


def box(ax, x, y, w, h, text, fc="#EEF3FA", ec="#2F5597", fs=10, bold=False, rounded=0.8):
    p = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                       boxstyle=f"round,pad=0.25,rounding_size={rounded}",
                       linewidth=1.3, edgecolor=ec, facecolor=fc)
    ax.add_patch(p)
    ax.text(x, y, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color="#1a1a1a", zorder=5)


def diamond(ax, x, y, w, h, text, fs=10):
    pts = [(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)]
    p = Polygon(pts, closed=True, linewidth=1.3, edgecolor="#BF9000",
                facecolor="#FFF2CC", zorder=4)
    ax.add_patch(p)
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=5)


def arrow(ax, p1, p2, style="-|>", color="#333333"):
    a = FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=14,
                        linewidth=1.2, color=color, shrinkA=0, shrinkB=0, zorder=3)
    ax.add_patch(a)


def build():
    fig, ax = plt.subplots(figsize=(8.6, 11.8))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    box(ax, 50, 94, 56, 7.6, "Запрос на изменение (CR)\nот инициатора", fc="#DEEAF6", bold=True)
    box(ax, 50, 83, 56, 7.6, "Регистрация в реестре изменений\nID, дата, статус, инициатор")
    box(ax, 50, 72, 56, 7.6, "Предварительная оценка влияния\nImpact Analysis: требования, сроки, бюджет")
    box(ax, 50, 61, 56, 7.6, "Рассмотрение на CCB\n(еженедельное заседание)")

    diamond(ax, 50, 48.5, 30, 12, "Решение CCB")

    box(ax, 13, 33, 24, 10.5, "Отложить:\nвернуть в реестр\nсо статусом «отложено»",
        fc="#F2F2F2", ec="#7F7F7F", fs=8.5)
    box(ax, 87, 33, 24, 10.5, "Отклонить:\nуведомить инициатора,\nархивировать CR",
        fc="#FBE4E4", ec="#C00000", fs=8.5)
    box(ax, 50, 30, 30, 8.4, "Обновить требования, ТЗ,\nматрицу и план проекта",
        fc="#DEEAF6", fs=9.5)

    box(ax, 50, 19.5, 44, 7.2, "Уведомить стейкхолдеров", fs=10)
    box(ax, 50, 8.5, 52, 7.2, "Зафиксировать новую базовую линию\n(baseline)",
        fc="#E2EFDA", ec="#548235", bold=True)

    arrow(ax, (50, 90.2), (50, 86.8))
    arrow(ax, (50, 79.2), (50, 75.8))
    arrow(ax, (50, 68.2), (50, 64.8))
    arrow(ax, (50, 57.2), (50, 54.5))

    arrow(ax, (35, 48.5), (13, 38.3))
    arrow(ax, (65, 48.5), (87, 38.3))
    arrow(ax, (50, 42.5), (50, 34.2))

    ax.text(52.6, 38.9, "утвердить", fontsize=8.5, style="italic", color="#555555",
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0))

    arrow(ax, (50, 25.8), (50, 23.1))
    arrow(ax, (50, 15.9), (50, 12.1))

    plt.tight_layout(pad=0.5)
    fig.savefig(OUT, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return OUT


if __name__ == "__main__":
    print(build())
