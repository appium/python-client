"""libcst transformer applying the v6 -> v7 rewrites. Ambiguous cases are reported, not guessed."""

from __future__ import annotations

from dataclasses import dataclass

import libcst as cst
import libcst.matchers as m
from libcst.helpers import get_full_name_for_node
from libcst.metadata import ParentNodeProvider, PositionProvider

from . import rules

MIN_POSITIONAL_ARGS_WITH_OPTIONS = 3  # Remote(command_executor, extensions, options)


@dataclass(frozen=True)
class Finding:
    line: int
    message: str


def _dotted(node: cst.CSTNode | None) -> str | None:
    return get_full_name_for_node(node) if node is not None else None


def _is_simple(node: cst.CSTNode) -> bool:
    """A name or an attribute chain of names: safe to evaluate twice and to wrap."""
    if isinstance(node, cst.Name):
        return True
    return isinstance(node, cst.Attribute) and _is_simple(node.value)


def _module_node(dotted: str) -> cst.Attribute | cst.Name:
    parts = dotted.split('.')
    node: cst.Attribute | cst.Name = cst.Name(parts[0])
    for part in parts[1:]:
        node = cst.Attribute(value=node, attr=cst.Name(part))
    return node


class Scan(cst.CSTVisitor):
    """First pass: which options class each variable holds and which imported names get renamed."""

    def __init__(self) -> None:
        self.option_aliases: dict[str, str] = {}  # local name -> options class name
        self.assigned: dict[str, set[str]] = {}
        self.renames: dict[str, str] = {}

    def visit_ImportFrom(self, node: cst.ImportFrom) -> None:
        module = _dotted(node.module) if not node.relative else None
        if module is None or isinstance(node.names, cst.ImportStar):
            return
        for alias in node.names:
            if not isinstance(alias.name, cst.Name):
                continue
            name = alias.name.value
            local = alias.asname.name.value if alias.asname and isinstance(alias.asname.name, cst.Name) else name
            if name in rules.OPTIONS:
                self.option_aliases[local] = name
            move = rules.NAME_MOVES.get((module, name))
            if move and move[1] and move[1] != name and local == name:
                self.renames[name] = move[1]

    def _record(self, target: str | None, value_class: str | None) -> None:
        if target and value_class:
            self.assigned.setdefault(target, set()).add(value_class)

    def visit_Assign(self, node: cst.Assign) -> None:
        value_class = self.options_class(node.value)
        for target in node.targets:
            self._record(_dotted(target.target), value_class)

    def visit_AnnAssign(self, node: cst.AnnAssign) -> None:
        self._record(_dotted(node.target), self._annotation_class(node.annotation))
        if node.value is not None:
            self._record(_dotted(node.target), self.options_class(node.value))

    def visit_Param(self, node: cst.Param) -> None:
        if node.annotation is not None:
            self._record(node.name.value, self._annotation_class(node.annotation))

    def _annotation_class(self, annotation: cst.Annotation) -> str | None:
        name = _dotted(annotation.annotation)
        return self.option_aliases.get(name.rsplit('.', 1)[-1]) if name else None

    def options_class(self, expr: cst.BaseExpression | None) -> str | None:
        """The options class an expression evaluates to, when it is evident."""
        if isinstance(expr, cst.Call):
            func = expr.func
            if isinstance(func, cst.Name):
                return self.option_aliases.get(func.value)
            if isinstance(func, cst.Attribute):
                return self.options_class(func.value) or self.option_aliases.get(func.attr.value)
        elif isinstance(expr, (cst.Name, cst.Attribute)):
            classes = self.assigned.get(_dotted(expr) or '')
            if classes and len(classes) == 1:
                return next(iter(classes))
        return None


class V7Transformer(cst.CSTTransformer):
    METADATA_DEPENDENCIES = (ParentNodeProvider, PositionProvider)

    def __init__(self, scan: Scan, driver: str | None = None) -> None:
        super().__init__()
        self.scan = scan
        self.driver = driver
        self.findings: list[Finding] = []
        self._new_imports: dict[str, list[str]] = {}

    # -- helpers -----------------------------------------------------------------

    def _report(self, node: cst.CSTNode, message: str) -> None:
        try:
            line = self.get_metadata(PositionProvider, node).start.line
        except KeyError:
            line = 0
        self.findings.append(Finding(line, message))

    def _need(self, module: str, name: str) -> None:
        names = self._new_imports.setdefault(module, [])
        if name not in names:
            names.append(name)

    # -- imports -----------------------------------------------------------------

    def leave_SimpleStatementLine(
        self, original_node: cst.SimpleStatementLine, updated_node: cst.SimpleStatementLine
    ) -> cst.BaseStatement | cst.FlattenSentinel[cst.BaseStatement]:
        if len(updated_node.body) != 1 or not isinstance(updated_node.body[0], cst.ImportFrom):
            return updated_node
        node = updated_node.body[0]
        if node.relative or isinstance(node.names, cst.ImportStar):
            return updated_node
        module = _dotted(node.module)
        if not module:
            return updated_node
        groups = self._rewrite_import(original_node, node, module)
        if groups is None:
            return updated_node
        statements: list[cst.BaseStatement] = []
        for index, (new_module, aliases) in enumerate(groups):
            names = [a.with_changes(comma=cst.MaybeSentinel.DEFAULT) for a in aliases]
            line = updated_node.with_changes(body=[node.with_changes(module=_module_node(new_module), names=names)])
            statements.append(line if not index else line.with_changes(leading_lines=[]))
        return statements[0] if len(statements) == 1 else cst.FlattenSentinel(statements)

    def _rewrite_import(
        self, original: cst.SimpleStatementLine, node: cst.ImportFrom, module: str
    ) -> list[tuple[str, list[cst.ImportAlias]]] | None:
        """New (module, names) groups for the import, or None to keep it as it is."""
        assert not isinstance(node.names, cst.ImportStar)
        if module in rules.MODULE_MOVES:
            return [(rules.MODULE_MOVES[module], list(node.names))]
        if module in rules.SHARED_MODULES:
            candidates = rules.SHARED_MODULES[module]
            if self.driver in candidates:
                return [(candidates[self.driver], list(node.names))]
            self._report(
                original,
                f"'{module}' moved into every driver that serves it ({', '.join(sorted(candidates))}); "
                'rerun with --driver <name> or import it from the driver module yourself',
            )
            return None
        groups: dict[str, list[cst.ImportAlias]] = {}
        kept: list[cst.ImportAlias] = []
        for alias in node.names:
            name = alias.name.value if isinstance(alias.name, cst.Name) else ''
            if name in rules.REMOVED_NAMES:
                self._report(original, f"'{name}': {rules.REMOVED_NAMES[name]}")
            move = rules.NAME_MOVES.get((module, name))
            if move is None:
                kept.append(alias)
                continue
            new_module, new_name = move
            groups.setdefault(new_module, []).append(alias.with_changes(name=cst.Name(new_name)) if new_name else alias)
        if not groups:
            self._report_deep_import(original, module)
            return None
        result = list(groups.items())
        if kept:
            result.insert(0, (module, kept))
        return result

    def _report_deep_import(self, original: cst.CSTNode, module: str) -> None:
        gone = (
            module.startswith('appium.options.common.') and module.rsplit('.', 1)[1] not in rules.OPTIONS_COMMON_KEPT
        ) or module.startswith(rules.DEEP_IMPORT_PREFIXES)
        if gone:
            self._report(
                original,
                f"'{module}' no longer exists: every driver has its own option mixins under "
                'appium.drivers.<name>.options (pick the driver of your session)',
            )

    # -- usages ------------------------------------------------------------------

    def leave_Name(self, original_node: cst.Name, updated_node: cst.Name) -> cst.Name:
        new = self.scan.renames.get(original_node.value)
        if new is None:
            return updated_node
        parent = self.get_metadata(ParentNodeProvider, original_node, None)
        if isinstance(parent, cst.Attribute) and parent.attr is original_node:
            return updated_node
        if isinstance(parent, (cst.ImportAlias, cst.ImportFrom)):
            return updated_node
        if isinstance(parent, cst.Arg) and parent.keyword is original_node:
            return updated_node
        return updated_node.with_changes(value=new)

    def leave_Attribute(self, original_node: cst.Attribute, updated_node: cst.Attribute) -> cst.BaseExpression:
        attr = updated_node.attr.value
        base = _dotted(updated_node.value)
        if base == 'AppiumBy':
            if attr == 'CUSTOM':
                return cst.Call(
                    func=cst.Attribute(value=cst.Name('AppiumBy'), attr=cst.Name('of')),
                    args=[cst.Arg(cst.SimpleString("'-custom'"))],
                )
            target = rules.LOCATORS.get(attr)
            if target:
                module, cls = target
                if self.driver == 'mac2' and attr in rules.MAC2_LOCATORS:
                    module, cls = 'appium.drivers.mac2', 'Mac2By'
                self._need(module, cls)
                return updated_node.with_changes(value=cst.Name(cls))
        if base == 'ExecuteDriverMixin' and attr == 'Result':  # ExecuteDriver.Result, renamed by leave_Name
            self._need('appium.plugins.execute_driver', 'ExecuteDriverResult')
            return cst.Name('ExecuteDriverResult')
        if attr in rules.REMOVED_ATTRIBUTES:
            self._report(original_node, f"'.{attr}': {rules.REMOVED_ATTRIBUTES[attr]}")
        return updated_node

    def leave_Call(self, original_node: cst.Call, updated_node: cst.Call) -> cst.BaseExpression:
        func = updated_node.func
        if _dotted(func) in {'Remote', 'webdriver.Remote', 'appium.webdriver.Remote'}:
            return self._rewrite_remote(original_node, updated_node)
        if isinstance(func, cst.Attribute) and func.attr.value in rules.PLUGIN_METHODS:
            module, cls = rules.PLUGIN_METHODS[func.attr.value]
            if _is_simple(func.value):
                self._need(module, cls)
                wrapped = cst.Call(func=cst.Name(cls), args=[cst.Arg(func.value)])
                return updated_node.with_changes(func=func.with_changes(value=wrapped))
            self._report(original_node, f"'.{func.attr.value}()' moved to a plugin: wrap the driver in {cls}")
        return updated_node

    def _rewrite_remote(self, original: cst.Call, updated: cst.Call) -> cst.BaseExpression:
        options = next((a.value for a in original.args if a.keyword and a.keyword.value == 'options'), None)
        if options is None and len(original.args) >= MIN_POSITIONAL_ARGS_WITH_OPTIONS and not original.args[2].keyword:
            options = original.args[2].value
        options_class = self.scan.options_class(options)
        if options_class is None:
            self._report(
                original,
                'webdriver.Remote no longer has the device commands: use the driver class of your session '
                '(the options type is not evident here)',
            )
            return updated
        module, driver_class = rules.OPTIONS[options_class]
        self._need(module, driver_class)
        return updated.with_changes(func=cst.Name(driver_class))

    # -- module ------------------------------------------------------------------

    def leave_Module(self, original_node: cst.Module, updated_node: cst.Module) -> cst.Module:
        statements = []
        for module, names in self._new_imports.items():
            missing = sorted(n for n in names if not _is_imported(updated_node, module, n))
            if missing:
                statements.append(cst.parse_statement(f'from {module} import {", ".join(missing)}\n'))
        if not statements:
            return updated_node
        body = list(updated_node.body)
        index = 0
        for position, statement in enumerate(body):
            if m.matches(statement, m.SimpleStatementLine(body=[m.ImportFrom() | m.Import()])):
                index = position + 1
            elif position == 0 and m.matches(
                statement, m.SimpleStatementLine(body=[m.Expr(value=m.SimpleString() | m.ConcatenatedString())])
            ):
                index = 1
        body[index:index] = statements
        return updated_node.with_changes(body=body)


def _is_imported(module_node: cst.Module, module: str, name: str) -> bool:
    for statement in module_node.body:
        if not isinstance(statement, cst.SimpleStatementLine):
            continue
        for item in statement.body:
            if not isinstance(item, cst.ImportFrom) or isinstance(item.names, cst.ImportStar):
                continue
            if _dotted(item.module) == module and any(
                isinstance(a.name, cst.Name) and a.name.value == name for a in item.names
            ):
                return True
    return False
