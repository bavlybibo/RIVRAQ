"""Repeatable sRGB contrast audit for explicit RIVRAQ UI color pairs through v0.24.

This checks opaque design tokens only. Gradients/transparency, type sizing,
third-party map tiles and actual browser rendering need separate UI review.
WCAG 2.2: 4.5:1 ordinary text; 3:1 large text and UI indicators.
"""

from __future__ import annotations


PAIRS: tuple[tuple[str, str, str, float], ...] = (
    ("Primary evidence text", "#f5f2ee", "#121d30", 4.5),
    ("Secondary body text", "#c8d0df", "#17243a", 4.5),
    ("Quiet metadata", "#9caac4", "#121d30", 4.5),
    ("Primary action label", "#181831", "#baaaf4", 4.5),
    ("Scientific caveat", "#f3d4a3", "#59412a", 4.5),
    ("Catalog helper text", "#c2c3dd", "#34345a", 4.5),
    ("Catalog description", "#bfc9db", "#131d31", 4.5),
    ("Form placeholder", "#858fac", "#101b2e", 4.5),
    ("Focus indicator", "#efdcad", "#121d30", 3.0),
    ("Scientific ledger labels v0.8", "#c8b9ed", "#202e46", 4.5),
    ("Scientific ledger supporting text v0.8", "#c3cadd", "#202e46", 4.5),
    ("Semantic fingerprint labels v0.8", "#bac8d9", "#1b2842", 4.5),
    ("Expanded disclosure headings v0.8", "#f5eefc", "#1d2941", 4.5),
    ("Hero body over dark baseline v0.8", "#d8dded", "#0b152a", 4.5),
    ("Product history introductory text v0.9", "#d0d9e7", "#1c2c46", 4.5),
    ("Product history source evidence v0.9", "#c7c5e6", "#101c30", 4.5),
    ("Product history metrics v0.9", "#f5e7c9", "#2f3653", 4.5),
    ("Product history inspected source field v0.9", "#c8f1e1", "#1c3047", 4.5),
    ("Product history download action v0.9", "#17283a", "#d2e6dc", 4.5),
    ("Product history custom event input v0.9", "#fffaf5", "#0e1b30", 4.5),
    ("Product history keyboard focus v0.9", "#f0d8b0", "#18263d", 3.0),
    ("Passport claim primary titles v0.10", "#f8f1f4", "#15243b", 4.5),
    ("Passport intro reading text v0.10", "#d2deea", "#282740", 4.5),
    ("Passport supported state v0.10", "#bfeee0", "#1e2a43", 4.5),
    ("Passport withheld state v0.10", "#f5d6b7", "#554139", 4.5),
    ("Passport primary download action v0.10", "#17233c", "#e0d2f2", 4.5),
    ("Passport scope and description v0.10", "#c5d9df", "#1d2942", 4.5),
    ("Passport readable claim explanation v0.10", "#d4deec", "#1d2944", 4.5),
    ("Passport keyboard focus v0.10", "#f4d9b0", "#15243b", 3.0),
    ("Passport JSON export label v0.10", "#f1e8fa", "#303a58", 4.5),
    ("Passport original pointer metadata v0.10", "#b5e5db", "#1d2944", 4.5),
    ("Human answer headline v0.11", "#fff8f3", "#162c43", 4.5),
    ("Human answer explanation v0.11", "#d8e6f0", "#1a2842", 4.5),
    ("Human answer label v0.11", "#e5d9ff", "#162c43", 4.5),
    ("Human metric caption v0.11", "#c9c6e9", "#101f34", 4.5),
    ("Human source status v0.11", "#c5f4df", "#162c43", 4.5),
    ("Human primary CTA label v0.11", "#17283d", "#c5f1df", 4.5),
    ("Human focus ring v0.11", "#f6d9ac", "#132238", 3.0),
    ("Human explainer caption v0.11", "#cad6e6", "#0d1b32", 4.5),
    ("Arabic language switch v0.11", "#f6f0ff", "#293756", 4.5),
    ("Route breadcrumb v0.12", "#b5c5dd", "#101d34", 4.5),
    ("Route explanation v0.12", "#c0d0e3", "#101d34", 4.5),
    ("Current-page desktop link v0.12", "#ffffff", "#31415d", 4.5),
    ("Data audit label v0.12", "#c0cfe4", "#0e2039", 4.5),
    ("Scientific geometry warning v0.12", "#f3cfa9", "#202c46", 4.5),
    ("Validation status headline v0.23", "#f9f4ff", "#1b2b47", 4.5),
    ("Validation status helper v0.23", "#cbd9e9", "#1b2b47", 4.5),
    ("Validation card label v0.23", "#d7e6ee", "#162c42", 4.5),
    ("Validation card caveat v0.23", "#c8d6e5", "#162c42", 4.5),
    ("Validation missing-source metric v0.23", "#ffdaa2", "#26313e", 4.5),
    ("Validation methodology source link v0.23", "#c8e9ff", "#1b2b47", 4.5),
    ("Reviewer workbook reading text v0.24", "#d1deea", "#142338", 4.5),
    ("Reviewer workbook table column labels v0.24", "#c5e7df", "#263950", 4.5),
    ("Reviewer workbook table data v0.24", "#e2e8f3", "#142338", 4.5),
    ("Reviewer workbook source warning v0.24", "#f2dfcd", "#302b2d", 4.5),
    ("Reviewer workbook metadata v0.24", "#c7d7eb", "#1a2d42", 4.5),
)


def relative_luminance(color: str) -> float:
    if len(color) != 7 or not color.startswith("#"):
        raise ValueError("Expected an opaque six-digit sRGB hex color")
    try:
        components = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    except ValueError as exc:
        raise ValueError("Not a valid sRGB hex color") from exc
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
              for value in components]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(left: str, right: str) -> float:
    first, second = sorted((relative_luminance(left), relative_luminance(right)), reverse=True)
    return (first + 0.05) / (second + 0.05)


def audit_pairs() -> list[dict[str, float | str | bool]]:
    return [{"name": name, "foreground": foreground, "background": background,
             "ratio": round(contrast_ratio(foreground, background), 2),
             "required": requirement,
             "pass": contrast_ratio(foreground, background) >= requirement}
            for name, foreground, background, requirement in PAIRS]


if __name__ == "__main__":
    for item in audit_pairs():
        print(f'{"PASS" if item["pass"] else "FAIL"} · {item["name"]}: '
              f'{item["ratio"]}:1 (minimum {item["required"]}:1)')
