import json
import pathlib
import tempfile
import textwrap
import unittest

from ftklib.code_tokens import CodeTokens
from ftklib.ftk_error import FtkError
from ftklib.git import Git
from ftklib.host_project import HostProject


class UsageTokensTest(unittest.TestCase):
    def test_code_tokens(self) -> None:
        php = textwrap.dedent(
            """\
            final class PostsTable extends BaseTable implements HasTable, HasForms
            {
                use InteractsWithTable;
                use HasActions, \\Filament\\Concerns\\HasFilters;

                protected static ?string $model = Post::class;

                public static function configure(Table $table): Table
                {
                    return $table->deferLoading()->paginated([10, 25]);
                }
            }
            """
        )
        tokens = CodeTokens.scan(php)
        for token in [
            "->deferLoading()",
            "->paginated([10, 25])",
            "function configure()",
            "static $model",
            "use InteractsWithTable; (trait)",
            "use HasActions; (trait)",
            "use Filament\\Concerns\\HasFilters; (trait)",
            "extends BaseTable",
            "implements HasTable",
            "implements HasForms",
        ]:
            self.assertIn(token, tokens)

    def test_closure_use_is_not_a_trait(self) -> None:
        php = "        $f = function ()\n            use ($x) {\n            };\n"
        self.assertFalse(any("(trait)" in token for token in CodeTokens.scan(php)))

    def test_lists_spanning_lines(self) -> None:
        php = (
            "final class A extends B implements\n    HasTable,\n    HasForms\n{\n"
            "    use C,\n        D;\n}\n"
        )
        tokens = CodeTokens.scan(php)
        for token in [
            "implements HasTable",
            "implements HasForms",
            "use C; (trait)",
            "use D; (trait)",
        ]:
            self.assertIn(token, tokens)

    def test_app_namespace_comes_from_composer_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            (root / "composer.json").write_text(
                json.dumps({"autoload": {"psr-4": {"Acme\\": "app/"}}})
            )
            self.assertEqual(HostProject(root, Git()).app_namespace(), "Acme\\")
            (root / "composer.json").write_text(
                json.dumps({"autoload": {"psr-4": {"Lib\\": "src/"}}})
            )
            self.assertIsNone(HostProject(root, Git()).app_namespace())

    def test_app_namespace_refuses_a_malformed_autoload(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            (root / "composer.json").write_text(json.dumps({"autoload": ["app/"]}))
            with self.assertRaisesRegex(FtkError, "autoload is not a JSON object"):
                HostProject(root, Git()).app_namespace()
