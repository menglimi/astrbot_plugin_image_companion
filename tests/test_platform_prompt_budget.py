from __future__ import annotations

import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "image_companion_budget_testpkg"
if PACKAGE not in sys.modules:
    package = types.ModuleType(PACKAGE)
    package.__path__ = [str(ROOT)]
    package.__package__ = PACKAGE
    sys.modules[PACKAGE] = package

from image_companion_budget_testpkg.photo_prompt_context import (  # noqa: E402
    PhotoPromptSection,
    platform_prompt_char_limit,
    resolve_photo_prompt_context,
)


class PlatformPromptBudgetTests(unittest.TestCase):
    def test_minimax_prompt_respects_platform_limit_and_keeps_fixed_prompt(self) -> None:
        self.assertEqual(platform_prompt_char_limit("minimax"), 1500)
        fixed_prompt = (
            "film grain, soft window light, muted teal and amber palette, "
            "35mm lens, candid framing, natural skin texture, editorial styling"
        )
        resolved = resolve_photo_prompt_context(
            wardrobe=None,
            sections=(
                PhotoPromptSection(
                    "user_request",
                    "user_request",
                    positive="穿着白色衬衫在窗边拍一张自然自拍",
                    negative="watermark, text",
                    protected=True,
                ),
                PhotoPromptSection(
                    "reference_wardrobe",
                    "wardrobe_decision",
                    positive="Reference and wardrobe ruling: " + "keep outfit details. " * 80,
                ),
                PhotoPromptSection(
                    "scene_context",
                    "scene_context",
                    positive="Scene facts: " + "rainy evening window light, quiet room. " * 60,
                ),
                PhotoPromptSection(
                    "composition",
                    "composition",
                    positive="Composition: single character, coherent outfit. " * 40,
                ),
                PhotoPromptSection(
                    "global_fixed_prompt",
                    "fixed_prompt",
                    positive=f"Additional fixed prompt: {fixed_prompt}",
                    protected=True,
                    sanitize_conflicts=True,
                ),
            ),
            prompt_format="natural_language",
            workflow_kind="selfie",
            platform="minimax",
        )
        self.assertLessEqual(len(resolved.final_prompt), 1500)
        self.assertIn("穿着白色衬衫在窗边拍一张自然自拍", resolved.final_prompt)
        self.assertIn(fixed_prompt, resolved.final_prompt)


if __name__ == "__main__":
    unittest.main()
