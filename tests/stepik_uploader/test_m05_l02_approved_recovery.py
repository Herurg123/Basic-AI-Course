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
        self.assertIn("переходите к шагу 3, а затем к самостоятельному созданию в шаге 4", probe)
        self.assertIn("подходит ли созданная картинка для первой публикации", generation)
        self.assertIn("Сохраните подходящую картинку на своём устройстве", generation)
        self.assertIn("Оставьте собственный запрос в чате", generation)
        self.assertIn("это была тренировка", generation)

    def test_source_and_help_boundary(self) -> None:
        choice, help_step, edit = self.text[5:8]
        self.assertIn("Запишите одно конкретное изменение", choice)
        self.assertIn("Прежде чем просить помощи, запишите", help_step)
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
        self.assertIn("не отвечайте на вопросы о результате, которого пока нет", check)
        self.assertIn("в целом заметно лучше подходит", check)
        self.assertIn("Пропустите шаги 10–11", source)
        self.assertIn("новая задача не решит проблему с редактированием", source)
        self.assertIn("Точно подбирать соотношение сторон не нужно", source)
        self.assertIn("Не открывайте шаг 11, пока не сохраните", source)
        self.assertNotIn("маленький квадратный значок", source)
        self.assertIn("маленький квадратный значок", retry)
        self.assertIn("широкую картинку из шага 10", retry)
        self.assertIn("третью задачу выполнять не нужно", retry)
        self.assertIn("сохраните исходную картинку и запись", retry)
        self.assertIn("Ничего дополнительно отправлять в ИИ или писать в Stepik не нужно", reflection)
        self.assertIn("К прежним ответам в шагах 5 и 9 не возвращайтесь", reflection)

    def test_recovery_includes_own_requirements_not_only_own_words(self) -> None:
        generation, source = self.text[3], self.text[9]
        self.assertIn("Просто пересказать чужой запрос своими словами недостаточно", generation)
        skip = source.split("Новая попытка нужна, если:", 1)[0]
        reasons = source.split("Новая попытка нужна, если:", 1)[1]
        self.assertIn("сами выбрали дополнительные требования, составили запрос", skip)
        self.assertIn("вам подсказали, какие дополнительные требования выбрать", reasons)
        self.assertIn("выполнить первую задачу самостоятельно, не опираясь на подсказку", reasons)

    def test_service_failure_branches_and_b7_independence(self) -> None:
        help_step, source = self.text[6], self.text[9]
        self.assertIn("Сервис умеет делать выбранное изменение", help_step)
        self.assertIn("Сейчас ни один доступный сервис не позволяет бесплатно изменять картинки", help_step)
        self.assertIn("но именно выбранное вами изменение выполнить нельзя", help_step)
        self.assertIn("не просто разовый сбой", source)
        self.assertIn("Если картинки можно создавать и сохранять, но нельзя редактировать", source)
        self.assertIn("вы можете самостоятельно создать новую картинку сейчас, если первую задачу уже не получается выполнить без чужой подсказки или влияния новой цели", source)
        self.assertIn("Сохраните её, а к редактированию вернитесь позже", source)
        self.assertIn("продолжите с шага 11, когда оно снова станет доступно", source)

    def test_record_destination_before_questions_and_new_choices(self) -> None:
        check, retry = self.text[8], self.text[10]
        self.assertLess(check.index("Если ответ уже отправлен"), check.index("что в первой картинке мешало"))
        self.assertIn("Если решите сделать ещё одно изменение, сами выберите его и запишите до помощи", check)
        self.assertIn("Каждое новое изменение выбирайте сами и записывайте до обращения за помощью", retry)

    def test_safety_and_real_edit_after_action(self) -> None:
        generation_check, check, retry, reflection = self.text[4], self.text[8], self.text[10], self.text[11]
        for stage in (generation_check, check, reflection):
            self.assertIn("не проверили его безопасность до", stage)
        self.assertIn("Если сервис создал похожую картинку с нуля вместо редактирования вашей", retry)
        self.assertIn("Если вторая картинка создана с нуля", reflection)
        self.assertIn("Если файл не отправляли, такая проверка не нужна", reflection)

    def test_previous_practice_is_real_link_not_promised_solution(self) -> None:
        for i in (5, 10):
            self.assertIn("https://stepik.org/lesson/2591724/step/3", self.text[i])
            self.assertNotIn("разобранному примеру прошлого урока", self.text[i])

    def test_followup_edit_uses_selected_version(self) -> None:
        help_step, edit, check, retry = self.text[6], self.text[7], self.text[8], self.text[10]
        self.assertIn("какую сохранённую версию хотите менять", help_step)
        self.assertIn("выберите ту сохранённую версию этой же картинки, которую указали в заметке", edit)
        self.assertIn("используйте запись о новом изменении", edit)
        self.assertIn("Укажите в заметке, какую сохранённую версию будете менять", check)
        self.assertIn("При дальнейшей доработке выберите сохранённую версию этой же картинки", retry)

    def test_safety_before_comparison_or_new_action(self) -> None:
        check, reflection = self.text[8], self.text[11]
        self.assertLess(check.index("остановите небезопасную работу"), check.index("Если ещё не отправляли ответ"))
        self.assertLess(check.index("остановите небезопасную работу"), check.index("Можно доработать ту же картинку"))
        self.assertLess(reflection.index("остановите небезопасную работу"), reflection.index("Что получилось при создании картинки"))
        self.assertIn("Успешная самостоятельная работа, которую вы выполнили отдельно и безопасно, от этого не отменяется", reflection)

    def test_evaluated_version_not_only_changes_that_improve(self) -> None:
        check, source, retry, reflection = self.text[8:12]
        for stage in (check, source, retry, reflection):
            self.assertRegex(stage, r"все (?:существенные|важные) изменения")
            self.assertRegex(stage, r"в (?:(?:той|оцениваемой|этой) )?версии")
        self.assertIn("хотя бы одно важное изменение в оцениваемой версии выбрали за вас, а другой успешно и самостоятельно изменённой версии у вас нет", source)
        self.assertIn("если вы сохранили и сравнили исходную и самостоятельно изменённую версии", source)
        self.assertNotIn("все изменения, от которых зависит улучшение", source)
        self.assertNotIn("изменение, от которого зависит успех", reflection)

    def test_exhausted_creation_exit_and_early_reveal(self) -> None:
        source, retry, reflection = self.text[9:12]
        self.assertIn("переходите к шагу 12, не открывая шаг 11", source)
        self.assertLess(source.index("переходите к шагу 12, не открывая шаг 11"), source.index("Если вы справляетесь самостоятельно"))
        self.assertIn("переходите к шагу 12: это была тренировка", retry)
        self.assertIn("эта новая попытка не подтверждает самостоятельное создание и редактирование", retry)
        self.assertIn("новая цель не повлияла на эту работу", reflection)
        self.assertIn("новая попытка не показывает, что вы смогли создать картинку самостоятельно", reflection)
        self.assertIn("Если при первой попытке вы уже сделали это сами, её результат остаётся в силе", reflection)
        self.assertNotIn("значок", reflection)
        self.assertIn("Не нужно открывать новое назначение только ради этой записи", reflection)

    def test_safety_branch_does_not_capture_normal_route(self) -> None:
        check, source = self.text[8], self.text[9]
        start = check.index("Если при редактировании нарушили правила безопасности:")
        ordinary = check.index("Если правила безопасности соблюдены, возвращаться к шагу 8 только ради этой проверки не нужно")
        branch = check[start:ordinary]
        self.assertIn("Если такой работы нет, вернитесь к шагу 8", branch)
        self.assertIn("для оценки выберите именно эту пару", branch)
        self.assertLess(ordinary, check.index("Сначала выберите, какие две картинки будете сравнивать"))
        self.assertNotIn("Иначе продолжайте работу в шаге 8", check)
        self.assertIn("при выполнении той работы, которую оцениваете, вы соблюдали правила безопасной передачи файлов", source)

    def test_choose_pair_before_comparison_and_answer(self) -> None:
        check, reflection = self.text[8], self.text[11]
        for stage, compare, record in (
            (check, "Откройте выбранные две версии", "Если ещё не отправляли ответ"),
            (reflection, "Если выбранные две версии сохранены", "Коротко запишите:"),
        ):
            choice = ("сохранили её вместе с исходной и сравнили их, возьмите эту пару" if stage == check else "сохранили её вместе с исходной картинкой и сравнили их, выберите эту пару")
            self.assertLess(stage.index(choice), stage.index(compare))
            self.assertLess(stage.index(compare), stage.index(record))
            self.assertIn("самостоятельное редактирование пока не подтверждено", stage)

    def test_unsafe_failure_precedes_retry(self) -> None:
        for i, retry in (
            (3, "Если нет, доработайте свой запрос"),
            (7, "при разовом сбое попробуйте ещё раз"),
            (9, "Если нет, доработайте свой запрос"),
            (10, "при разовом сбое попробуйте снова"),
        ):
            self.assertLess(self.text[i].index("остановите небезопасную работу"), self.text[i].index(retry))
        self.assertLess(self.text[4].index("Остановите небезопасную работу"), self.text[4].index("Если подходящей сохранённой картинки пока нет"))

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
        self.assertIn("Существенное условие — это обстоятельство, от которого зависит, какой результат вам подойдёт.", full)
        self.assertIn("Я не знаю, какую информацию мне нужно сообщить тебе для этой задачи.", full)


if __name__ == "__main__":
    unittest.main()
