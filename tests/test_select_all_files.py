import unittest

from operator_app import OperatorConsoleApp


class FakeTree:
    def __init__(self, item_ids):
        self.item_ids = list(item_ids)
        self.selected = set()

    def get_children(self):
        return tuple(self.item_ids)

    def selection(self):
        return tuple(item_id for item_id in self.item_ids if item_id in self.selected)

    def selection_set(self, *item_ids):
        self.selected.update(item_ids)

    def selection_remove(self, *item_ids):
        self.selected.difference_update(item_ids)


class FakeButton:
    def __init__(self):
        self.options = {}

    def configure(self, **kwargs):
        self.options.update(kwargs)


class FakeLogger:
    def __init__(self):
        self.events = []

    def add(self, action, identifier, result):
        self.events.append((action, identifier, result))


class SelectAllFilesTests(unittest.TestCase):
    def make_app(self, item_ids):
        app = OperatorConsoleApp.__new__(OperatorConsoleApp)
        app.tree = FakeTree(item_ids)
        app.select_all_button = FakeButton()
        app.logger = FakeLogger()
        app._save_log_silently = lambda: None
        return app

    def test_select_all_selects_every_visible_file_and_logs(self):
        app = self.make_app(["F01", "F02", "F03", "F04"])

        OperatorConsoleApp.toggle_select_all_files(app)

        self.assertEqual(set(app.tree.selection()), {"F01", "F02", "F03", "F04"})
        self.assertEqual(app.select_all_button.options["text"], "Tout désélectionner")
        self.assertEqual(app.logger.events[-1][0], "FILE_SELECTION_CHANGED")
        self.assertIn("SELECT_ALL SELECTED=4 TOTAL=4", app.logger.events[-1][2])

    def test_clicking_again_deselects_everything(self):
        app = self.make_app(["F01", "F02"])
        app.tree.selection_set("F01", "F02")

        OperatorConsoleApp.toggle_select_all_files(app)

        self.assertEqual(app.tree.selection(), ())
        self.assertEqual(app.select_all_button.options["text"], "Tout sélectionner")
        self.assertIn("DESELECT_ALL SELECTED=0 TOTAL=2", app.logger.events[-1][2])

    def test_partial_selection_then_button_selects_remaining_files(self):
        app = self.make_app(["F01", "F02", "F03"])
        app.tree.selection_set("F02")

        OperatorConsoleApp.toggle_select_all_files(app)

        self.assertEqual(set(app.tree.selection()), {"F01", "F02", "F03"})
        self.assertEqual(app.select_all_button.options["text"], "Tout désélectionner")

    def test_button_disables_when_there_are_no_files(self):
        app = self.make_app([])

        OperatorConsoleApp._update_select_all_button_label(app)

        self.assertEqual(app.select_all_button.options["state"], "disabled")
        self.assertEqual(app.select_all_button.options["text"], "Tout sélectionner")

    def test_partial_selection_keeps_select_all_label(self):
        app = self.make_app(["F01", "F02", "F03"])
        app.tree.selection_set("F01")

        OperatorConsoleApp._update_select_all_button_label(app)

        self.assertEqual(app.select_all_button.options["text"], "Tout sélectionner")


if __name__ == "__main__":
    unittest.main()
