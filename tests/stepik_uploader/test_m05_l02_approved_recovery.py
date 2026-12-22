from __future__ import annotations

import unittest
from pathlib import Path

from scripts.stepik_uploader.general_content import EXPECTED_FREE_ANSWER_SOURCE, compile_lesson_source


ROOT = Path(__file__).resolve().parents[2]


class M05L02ApprovedRecoveryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.steps = compile_lesson_source(
            ROOT,
            free_answer_source=EXPECTED_FREE_ANSWER_SOURCE,
            lesson_id="M05-L02",
        )
        self.assertEqual(len(self.steps), 12)
        self.text = [step.markdown for step in self.steps]

    def test_partial_probe_and_real_generation(self) -> None:
        probe, generation = self.text[1], self.text[3]
        self.assertIn("Знакомые действия можно пропустить", probe)
        self.assertIn("редактирование пока недоступно", probe)
        self.assertIn("переходите к самостоятельному созданию в шаге 4", probe)
        self.assertIn("подходит ли созданная картинка для первой публикации", generation)
        self.assertIn("Сохраните собственный запрос и подходящую картинку", generation)
        self.assertIn("эта работа остаётся тренировкой", generation)

    def test_source_and_help_boundary(self) -> None:
        choice, help_step, edit = self.text[5:8]
        self.assertIn("Запишите одно конкретное изменение", choice)
        self.assertIn("К этому шагу вы уже должны записать", help_step)
        self.assertIn("только после того, как сами решили и записали", help_step)
        self.assertIn("картинку из шага 4", edit)
        self.assertIn("а не картинку из технической пробы", edit)
        self.assertLess(
            edit.index("сначала убедитесь, что файл безопасно передавать"),
            edit.index("Измените именно эту картинку"),
        )
        self.assertIn("Не создавайте похожую с нуля", edit)
        self.assertIn("Сохраните обе версии отдельно, не заменяя первую", edit)

    def test_negative_result_and_separate_recovery(self) -> None:
        check, source, retry, reflection = self.text[8:12]
        self.assertIn("осталась такой же или стала хуже", check)
        self.assertIn("не заполняйте пункты о несуществующем результате", check)
        self.assertIn("в целом заметно лучше подходит", check)
        self.assertIn("Пропустите шаги 10–11", source)
        self.assertIn("новая задача не поможет", source)
        self.assertIn("Точно подбирать соотношение сторон не нужно", source)
        self.assertIn("Не открывайте шаг 11, пока не сохраните", source)
        self.assertNotIn("маленький квадратный значок", source)
        self.assertIn("маленький квадратный значок", retry)
        self.assertIn("широкую картинку из шага 10", retry)
        self.assertIn("третьего обязательного задания", retry)
        self.assertIn("сохраните исходную картинку и запись", retry)
        self.assertIn("Ничего дополнительно отправлять в ИИ или писать в Stepik не нужно", reflection)
        self.assertIn("К прежним ответам в шагах 5 и 9 не возвращайтесь", reflection)

    def test_optional_form_has_no_preset_success(self) -> None:
        form = (ROOT / "05_assets/M05/M05-L02/M05-L02-A02.md").read_text(encoding="utf-8")
        self.assertIn("по желанию и только после действий", form)
        self.assertIn("Созданная версия сохранена: да / нет", form)
        self.assertIn("Изменённая версия сохранена: да / нет", form)
        self.assertIn("новой передачи файла не было", form)
        self.assertNotIn("[сохранена у меня]", form)

    def test_m02_l02_approved_language(self) -> None:
        steps = compile_lesson_source(
            ROOT,
            free_answer_source=EXPECTED_FREE_ANSWER_SOURCE,
            lesson_id="M02-L02",
        )
        full = "\n".join(step.markdown for step in steps)
        self.assertIn("Существенное условие связано с задачей: от него может зависеть, какой результат вам подойдёт.", full)
        self.assertIn("Я не знаю, какую информацию мне нужно сообщить тебе для этой задачи.", full)


if __name__ == "__main__":
    unittest.main()
