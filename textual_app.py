from __future__ import annotations

from typing import Any, Dict, List

from textual.app import App, ComposeResult
from textual.widgets import (
    Input,
    Button,
    Static,
    Header,
    Footer,
    Label,
    ListView,
    ListItem,
    DataTable,
)
from textual.containers import Vertical, Horizontal, VerticalScroll
from textual.screen import Screen, ModalScreen
from textual.reactive import reactive
from db import Database
from queries import Queries
from table_admin import TableAdmin
from updates import Updates


class RowFormModal(ModalScreen[Dict[str, Any] | None]):
    """Modal for inserting or editing rows."""

    def __init__(
        self,
        title: str,
        columns: List[Dict[str, Any]],
        initial: Dict[str, Any] | None = None,
        disabled: set[str] | None = None,
    ) -> None:
        super().__init__()
        self.modal_title = title
        self.columns = columns
        self.initial = initial or {}
        self._disabled_fields = disabled or set()

    def compose(self) -> ComposeResult:
        yield Vertical(
            Static(self.modal_title, id="modal-title"),
            *self._build_inputs(),
            Horizontal(
                Button("Submit", id="modal-submit", variant="primary"),
                Button("Cancel", id="modal-cancel"),
            ),
            id="modal-container",
        )

    def _build_inputs(self) -> List[Input]:
        widgets: List[Input] = []
        for column in self.columns:
            name = column["COLUMN_NAME"]
            placeholder = f"{name} ({column['DATA_TYPE']})"
            value = self.initial.get(name)
            input_widget = Input(
                value="" if value is None else str(value),
                placeholder=placeholder,
                id=f"field-{name}",
            )
            if name in self._disabled_fields:
                input_widget.disabled = True
            widgets.append(input_widget)
        return widgets

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "modal-submit":
            values: Dict[str, Any] = {}
            for column in self.columns:
                name = column["COLUMN_NAME"]
                widget = self.query_one(f"#field-{name}", Input)
                raw = widget.value
                values[name] = raw if raw != "" else None
            self.dismiss(values)
        else:
            self.dismiss(None)


class ConfirmModal(ModalScreen[bool]):
    """Simple confirmation dialog."""

    def __init__(self, message: str) -> None:
        super().__init__()
        self.message = message

    def compose(self) -> ComposeResult:
        yield Vertical(
            Static(self.message, id="modal-message"),
            Horizontal(
                Button("Confirm", id="confirm-yes", variant="error"),
                Button("Cancel", id="confirm-no"),
            ),
            id="modal-container",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        self.dismiss(event.button.id == "confirm-yes")


class ConnectScreen(Screen):
    BINDINGS = [
        ("q", "app.quit", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Vertical(
            Static("Mini World — Connect", id="title"),
            Input(placeholder="Host", id="host", value="localhost"),
            Input(placeholder="Database", id="dbname", value="Phase_4"),
            Input(placeholder="Username", id="user"),
            Input(placeholder="Password", id="pwd", password=True),
            Button("Connect", id="connect", variant="primary"),
            Static("Not connected", id="status"),
            id="connect-form",
        )
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "connect":
            host = self.query_one("#host", Input).value.strip()
            dbname = self.query_one("#dbname", Input).value.strip()
            user = self.query_one("#user", Input).value.strip()
            pwd = self.query_one("#pwd", Input).value.strip()
            status = self.query_one("#status", Static)
            if not user or not host or not dbname:
                status.update("Please fill host, database, and username")
                return
            app = self.app  # type: ignore
            app.connect_to_db(host, dbname, user, pwd)
            if app.connected:
                status.update("Connected")
                app.push_screen(RoleScreen())
            else:
                status.update("Failed to connect")


class RoleScreen(Screen):
    BINDINGS = [
        ("q", "app.quit", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Vertical(
            Static("Select Role", id="role-title"),
            ListView(
                ListItem(Label("Developer"), id="role-dev"),
                ListItem(Label("King"), id="role-king"),
                ListItem(Label("Troop"), id="role-troop"),
                ListItem(Label("Alchemist"), id="role-alchemist"),
                id="role-list"
            ),
            id="role-select"
        )
        yield Footer()

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        role_id = event.item.id
        app = self.app  # type: ignore
        app.show_role_login(role_id)


class RoleLoginScreen(Screen):
    BINDINGS = [
        ("q", "app.quit", "Quit"),
        ("b", "back", "Back"),
    ]

    def __init__(self, role: str):
        super().__init__()
        self.role = role

    def compose(self) -> ComposeResult:
        label = {
            "role-king": "Enter King ID",
            "role-troop": "Enter Troop ID",
            "role-alchemist": "Enter Vendor ID",
        }[self.role]
        yield Header(show_clock=True)
        yield Vertical(
            Static(f"{label}", id="login-title"),
            Input(placeholder=label, id="login-input"),
            Button("Continue", id="login-continue", variant="primary"),
            Static("Awaiting credentials", id="login-status"),
            id="login-form"
        )
        yield Footer()

    def action_back(self) -> None:
        app = self.app  # type: ignore
        app.pop_screen()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id != "login-continue":
            return
        status = self.query_one('#login-status', Static)
        value = self.query_one('#login-input', Input).value.strip()
        if not value:
            status.update("Value required")
            return
        app = self.app  # type: ignore
        try:
            context = app.validate_role_login(self.role, value)
            if context:
                status.update("Validated")
                app.push_screen(MainScreen(self.role, context))
            else:
                status.update("Invalid identifier")
        except Exception as e:
            status.update(f"Error: {e}")


class MainScreen(Screen):
    BINDINGS = [
        ("q", "app.quit", "Quit"),
        ("b", "back", "Back"),
        ("r", "refresh", "Refresh"),
    ]
    DEV_PARAM_SLOTS = 4

    DEV_SELECT_ACTIONS = [
        ("best", "Best Alchemist", 0),
        ("catastrophic", "Catastrophic Attempts", 1),
        ("troop-kings", "Troop Kings", 2),
        ("transactions", "Transactions Date", 3),
        ("revenue", "Revenue Range", 4),
        ("codes", "Codes per Troop", 5),
        ("fuzzy", "Fuzzy Feature", 6),
        ("multi", "Txn Multi Search", 7),
        ("shortage", "Shortage Alert", 8),
        ("high-risk", "High-Risk Buyers", 9),
        ("dominance", "Dominance Report", 10),
    ]

    DEV_UPDATE_ACTIONS = [
        ("insert-recipe", "Insert Recipe", 11),
        ("quarantine", "Quarantine Alchemist", 12),
        ("delete-code", "Delete Corrupted Code", 13),
    ]

    DEV_SELECT_INDEX = {f"sel-{slug}": idx for slug, _, idx in DEV_SELECT_ACTIONS}
    DEV_UPDATE_INDEX = {f"upd-{slug}": idx for slug, _, idx in DEV_UPDATE_ACTIONS}
    DEV_ACTION_FORMS = {
        "sel-best": {
            "hint": "Enter part of the shop location to match (SQL LIKE).",
            "params": [
                {"key": "location", "label": "Location fragment", "placeholder": "e.g. North"},
            ],
        },
        "sel-catastrophic": {
            "hint": "Lists catastrophic brewing attempts. No parameters needed.",
            "params": [],
        },
        "sel-troop-kings": {
            "hint": "Displays each troop alongside its King ID.",
            "params": [],
        },
        "sel-transactions": {
            "hint": "Provide a calendar date to see all transactions that day.",
            "params": [
                {"key": "date", "label": "Date (YYYY-MM-DD)", "placeholder": "2025-10-31"},
            ],
        },
        "sel-revenue": {
            "hint": "Start/end dates define the range used to total revenue per alchemist.",
            "params": [
                {"key": "start_date", "label": "Start date (YYYY-MM-DD)", "placeholder": "2025-01-01"},
                {"key": "end_date", "label": "End date (YYYY-MM-DD)", "placeholder": "2025-01-31"},
            ],
        },
        "sel-codes": {
            "hint": "Counts corrupted code sales grouped by troop. No inputs required.",
            "params": [],
        },
        "sel-fuzzy": {
            "hint": "Search corrupted code features using LIKE + SOUNDEX fallback.",
            "params": [
                {"key": "feature", "label": "Feature keyword", "placeholder": "e.g. stealth"},
            ],
        },
        "sel-multi": {
            "hint": "Filter market transactions by item type, troop, and optional date range.",
            "params": [
                {"key": "item_type", "label": "Item type (ingredient/code)", "default": "ingredient"},
                {"key": "troop_id", "label": "Troop ID", "optional": True, "placeholder": "leave blank for any"},
                {"key": "start_date", "label": "Start date (YYYY-MM-DD)", "optional": True},
                {"key": "end_date", "label": "End date (YYYY-MM-DD)", "optional": True},
            ],
        },
        "sel-shortage": {
            "hint": "Raise an alert for ingredients whose total stock falls below the threshold.",
            "params": [
                {"key": "threshold", "label": "Quantity threshold", "default": "5"},
            ],
        },
        "sel-high-risk": {
            "hint": "List troops whose risk score meets or exceeds the threshold.",
            "params": [
                {"key": "risk_threshold", "label": "Risk threshold", "default": "5"},
            ],
        },
        "sel-dominance": {
            "hint": "Provide the Vendor ID to see their ingredient/code sales share.",
            "params": [
                {"key": "vendor_id", "label": "Vendor ID", "placeholder": "e.g. 1001"},
            ],
        },
        "upd-insert-recipe": {
            "hint": "Add a recipe by supplying its ID, potion name, and comma-separated ingredients.",
            "params": [
                {"key": "recipe_id", "label": "Recipe ID", "placeholder": "e.g. 450"},
                {"key": "potion_name", "label": "Potion name", "placeholder": "e.g. Ember Draught"},
                {"key": "ingredients", "label": "Ingredients (comma-separated)", "placeholder": "Ash Root, Frost Petal, ..."},
            ],
        },
        "upd-quarantine": {
            "hint": "Provide the vendor and reputation threshold that triggers quarantine.",
            "params": [
                {"key": "vendor_id", "label": "Vendor ID", "placeholder": "e.g. 1007"},
                {"key": "reputation_threshold", "label": "Reputation threshold", "default": "50", "optional": True},
            ],
        },
        "upd-delete-code": {
            "hint": "Archive and delete the corrupted code identified by Item ID.",
            "params": [
                {"key": "item_id", "label": "Code Item ID", "placeholder": "e.g. 77"},
            ],
        },
    }
    DEFAULT_PARAM_LABELS = ("Parameter 1", "Parameter 2", "Parameter 3")
    ROLE_PARAM_LABELS = {
        "role-king": {
            "act-0": ("", "", ""),
            "act-1": ("", "", ""),
            "act-2": ("Risk threshold", "", ""),
        },
        "role-troop": {
            "act-0": ("Search keyword", "", ""),
            "act-1": ("Start date (YYYY-MM-DD)", "Troop ID (optional)", "End date (YYYY-MM-DD, optional)"),
            "act-2": ("Quantity threshold", "", ""),
        },
        "role-alchemist": {
            "act-0": ("Start date (YYYY-MM-DD)", "End date (YYYY-MM-DD)", ""),
            "act-1": ("Vendor ID", "", ""),
            "act-2": ("Quantity threshold", "", ""),
        },
    }

    def __init__(self, role: str, context: dict | None = None):
        super().__init__()
        self.role = role
        self.role_context = context or {}
        self._current_action: str | None = None
        self._data_mode = "query"
        self._table_name: str | None = None
        self._table_search: str = ""
        self._table_meta: List[Dict[str, Any]] = []
        self._row_map: Dict[Any, Dict[str, Any]] = {}
        self._selected_row_key: Any | None = None
        self._pending_form_mode: str | None = None
        self._pending_delete_pk: Dict[str, Any] | None = None
        self._pending_edit_pk: Dict[str, Any] | None = None
        self._dev_section = "nav-tables"
        self._dev_param_slot_keys: List[str | None] = [None] * self.DEV_PARAM_SLOTS

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        if self.role == "role-dev":
            yield self._compose_dev_layout()
        else:
            yield self._compose_standard_layout()
        yield Footer()

    def _compose_dev_layout(self) -> Horizontal:
        nav_panel = Vertical(
            Static("Developer Sections", id="dev-nav-title"),
            ListView(
                ListItem(Label("Show Tables"), id="nav-tables"),
                ListItem(Label("Select Queries"), id="nav-select"),
                ListItem(Label("Data Changes"), id="nav-update"),
                id="dev-nav",
            ),
            id="dev-nav-panel",
        )

        table_panel = Vertical(
            Static("Tables", id="table-panel-title"),
            ListView(id="table-list"),
            Static("Info: Select a table to begin", id="table-status"),
            id="table-panel",
        )

        select_panel = Vertical(
            Static("Select Queries", id="select-panel-title"),
            Static("Pick a query and supply parameters below.", id="select-panel-help"),
            ListView(*self._developer_select_items(), id="select-menu"),
            id="select-panel",
        )

        update_panel = Vertical(
            Static("Data Changes", id="update-panel-title"),
            Static("Choose an operation that modifies data.", id="update-panel-help"),
            ListView(*self._developer_update_items(), id="update-menu"),
            id="update-panel",
        )

        action_panel = self._compose_dev_action_panel()

        context_column = Vertical(
            table_panel,
            select_panel,
            update_panel,
            action_panel,
            id="dev-context",
        )

        data_section = Vertical(
            Static("Data Explorer", id="content-title"),
            VerticalScroll(DataTable(id="results"), id="results-container"),
            Horizontal(
                Button("Insert Row", id="table-insert"),
                Button("Edit Row", id="table-edit"),
                Button("Delete Row", id="table-delete"),
                Button("Reload Data", id="table-reload"),
                id="table-controls",
            ),
            Static("Info: No table loaded", id="data-status"),
            id="data-section",
        )

        right_column = Vertical(
            data_section,
            id="content",
        )

        return Horizontal(
            nav_panel,
            context_column,
            right_column,
            id="main",
        )

    def _compose_standard_layout(self) -> Horizontal:
        return Horizontal(
            Vertical(
                Static(self._menu_title(), id="menu-title"),
                ListView(*self._menu_items(), id="menu-list"),
                id="sidebar",
            ),
            VerticalScroll(
                Static("Output", id="content-title"),
                DataTable(id="results"),
                Vertical(
                    self._make_param_field("Parameter 1", "param1", "param-label-1"),
                    self._make_param_field("Parameter 2", "param2", "param-label-2"),
                    self._make_param_field("Parameter 3", "param3", "param-label-3"),
                    Static("Params: Refer to role instructions.", id="param-hints"),
                    Button("Run", id="run", variant="primary"),
                    Static("Ready", id="status"),
                    id="action-form",
                ),
                id="content",
            ),
            id="main",
        )

    def _make_param_field(self, label: str, input_id: str, label_id: str) -> Vertical:
        return Vertical(
            Static(label, classes="param-label", id=label_id),
            Input(id=input_id),
            classes="param-field",
        )

    def _compose_dev_action_panel(self) -> Vertical:
        return Vertical(
            Static("Action Parameters", id="param-title"),
            Vertical(
                Static(
                    "Select a query or data change to view parameter inputs.",
                    classes="param-placeholder",
                    id="dev-param-placeholder",
                ),
                *[self._make_dev_param_slot(idx + 1) for idx in range(self.DEV_PARAM_SLOTS)],
                id="dev-param-fields",
            ),
            Static("Params: Select an action to see details.", id="param-hints"),
            Button("Run", id="run", variant="primary"),
            Static("Info: Ready", id="status"),
            id="action-form",
        )

    def _make_dev_param_slot(self, slot: int) -> Vertical:
        return Vertical(
            Static("", classes="param-label", id=f"dev-param-label-{slot}"),
            Input(id=f"dev-param-input-{slot}", classes="dev-param-input"),
            classes="param-field dev-param-field",
            id=f"dev-param-slot-{slot}",
        )

    def show_dev_params(self) -> None:
        if self.role != "role-dev":
            return
        for slot in range(1, self.DEV_PARAM_SLOTS + 1):
            field = self.query_one(f"#dev-param-slot-{slot}", Vertical)
            field.display = True
            field.styles.display = "block"

    def hide_dev_params(self) -> None:
        if self.role != "role-dev":
            return
        for slot in range(1, self.DEV_PARAM_SLOTS + 1):
            field = self.query_one(f"#dev-param-slot-{slot}", Vertical)
            field.display = False
            field.styles.display = "none"

    def _render_dev_param_fields(self, action_id: str | None) -> None:
        if self.role != "role-dev":
            return
        placeholder = self.query_one("#dev-param-placeholder", Static)
        config = self.DEV_ACTION_FORMS.get(action_id or "")
        params = config.get("params", []) if config else []
        self._dev_param_slot_keys = [None] * self.DEV_PARAM_SLOTS
        if not params:
            message = (
                "No parameters required for this action."
                if action_id and config
                else "Select a query or data change to view parameter inputs."
            )
            placeholder.update(message)
            for slot in range(1, self.DEV_PARAM_SLOTS + 1):
                self._configure_dev_param_slot(slot, None)
            return

        placeholder.update("")
        for slot in range(1, self.DEV_PARAM_SLOTS + 1):
            param_cfg = params[slot - 1] if slot - 1 < len(params) else None
            self._configure_dev_param_slot(slot, param_cfg)

    def _configure_dev_param_slot(self, slot: int, config: Dict[str, Any] | None) -> None:
        field = self.query_one(f"#dev-param-slot-{slot}", Vertical)
        label = self.query_one(f"#dev-param-label-{slot}", Static)
        input_widget = self.query_one(f"#dev-param-input-{slot}", Input)
        index = slot - 1
        if not config:
            label.update("")
            input_widget.value = ""
            input_widget.placeholder = ""
            if 0 <= index < len(self._dev_param_slot_keys):
                self._dev_param_slot_keys[index] = None
            return

        text = config["label"]
        if config.get("optional"):
            text = f"{text} (optional)"
        label.update(text)
        input_widget.placeholder = config.get("placeholder", "")
        input_widget.value = config.get("default", "")
        if 0 <= index < len(self._dev_param_slot_keys):
            self._dev_param_slot_keys[index] = config.get("key")

    def _collect_dev_params(self, action_id: str | None) -> Dict[str, str]:
        if self.role != "role-dev" or not action_id:
            return {}
        values: Dict[str, str] = {}
        for idx, key in enumerate(self._dev_param_slot_keys):
            if not key:
                continue
            try:
                widget = self.query_one(f"#dev-param-input-{idx + 1}", Input)
                values[key] = widget.value.strip()
            except Exception:
                values[key] = ""
        return values

    def _require_dev_param(self, params: Dict[str, str], key: str, label: str) -> str:
        value = params.get(key, "").strip()
        if not value:
            raise ValueError(f"{label} is required.")
        return value

    def on_mount(self) -> None:
        table = self.query_one("#results", DataTable)
        table.zebra_stripes = True
        table.cursor_type = "row"
        self._update_param_labels(None)
        if self.role == "role-dev":
            self._show_dev_section(self._dev_section)
            nav = self.query_one("#dev-nav", ListView)
            if nav and nav.index is None:
                nav.index = 0
            self._load_table_list()

    def _menu_title(self) -> str:
        if self.role == "role-dev":
            return "Developer Menu"
        if self.role == "role-king":
            kid = self.role_context.get("king_id", "?")
            return f"King View (ID {kid})"
        if self.role == "role-troop":
            tid = self.role_context.get("troop_id", "?")
            return f"Troop View (ID {tid})"
        vid = self.role_context.get("vendor_id", "?")
        return f"Alchemist View (ID {vid})"

    def _developer_select_items(self):
        return [ListItem(Label(label), id=f"sel-{slug}") for slug, label, _ in self.DEV_SELECT_ACTIONS]

    def _developer_update_items(self):
        return [ListItem(Label(label), id=f"upd-{slug}") for slug, label, _ in self.DEV_UPDATE_ACTIONS]

    def _menu_items(self):
        if self.role == "role-king":
            labels = ["Catastrophic Attempts", "Valid Recipes", "High-Risk Buyers"]
        elif self.role == "role-troop":
            labels = ["Fuzzy Feature", "Txn Multi Search", "Shortage Alert"]
        else:
            labels = ["Revenue Range", "Dominance Report", "Shortage Alert"]
        return [ListItem(Label(label), id=f"act-{idx}") for idx, label in enumerate(labels)]

    def action_back(self):
        app = self.app  # type: ignore
        app.pop_screen()

    def action_refresh(self):
        if self.role == "role-dev" and self._table_name:
            self._load_table_data(self._table_name, self._table_search or None)
        self.query_one("#status", Static).update("Refreshed")

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        if event.list_view.id == "dev-nav":
            self._show_dev_section(event.item.id)
            return
        if event.list_view.id == "table-list":
            table_name = event.item.id.replace("tbl-", "", 1)
            self._handle_table_selection(table_name)
            return
        if event.list_view.id in {"select-menu", "update-menu", "menu-list"}:
            self.query_one("#status", Static).update(f"Selected: {event.item.id}")
            self._current_action = event.item.id
            if event.list_view.id != "menu-list":
                self._update_param_hint(self._current_action)
                if self.role == "role-dev":
                    self.show_dev_params()
            elif self.role == "role-dev":
                self.hide_dev_params()
            self._update_param_labels(self._current_action)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "run":
            self._run_action()
            return
        if self.role != "role-dev":
            return
        actions = {
            "table-reload": lambda: self._load_table_data(self._table_name, self._table_search or None),
            "table-insert": lambda: self._open_row_modal("insert"),
            "table-edit": lambda: self._open_row_modal("edit"),
            "table-delete": self._confirm_delete,
        }
        handler = actions.get(event.button.id)
        if handler:
            if event.button.id.startswith("table-") and self._dev_section != "nav-tables":
                self._update_table_status("Switch to 'Show Tables' to use table controls.")
                return
            handler()

    def _run_action(self) -> None:
        status = self.query_one("#status", Static)
        table = self.query_one("#results", DataTable)
        table.clear(columns=True)
        app = self.app  # type: ignore
        db_conn = getattr(app._db, "conn", None) if getattr(app, "_db", None) else None
        if not db_conn:
            status.update("Not connected")
            return
        action = self._current_action
        if not action:
            status.update("Select an action first.")
            return
        if self.role == "role-dev":
            params = self._collect_dev_params(action)
        else:
            params = {
                "p1": self.query_one("#param1", Input).value.strip(),
                "p2": self.query_one("#param2", Input).value.strip(),
                "p3": self.query_one("#param3", Input).value.strip(),
            }
        try:
            rows = self._execute_action(db_conn, action, params)
            self._data_mode = "query"
            self._table_meta = []
            self._table_name = None
            self._row_map.clear()
            if rows:
                columns = list(rows[0].keys())
                table.add_columns(*columns)
                for row in rows:
                    values = [self._stringify(row.get(col)) for col in columns]
                    key = table.add_row(*values)
                    self._row_map[key] = row
            status.update(f"Completed ({len(rows)} rows)")
        except Exception as exc:
            status.update(f"Error: {exc}")

    def _execute_action(self, db, action_id, params):
        if self.role == "role-dev":
            if action_id.startswith("sel-"):
                idx = self.DEV_SELECT_INDEX.get(action_id)
            elif action_id.startswith("upd-"):
                idx = self.DEV_UPDATE_INDEX.get(action_id)
            else:
                idx = None
            if idx is None:
                return []
            if idx == 0:
                loc = self._require_dev_param(params, "location", "Location fragment")
                return Queries.best_alchemist_by_location(db, loc)
            if idx == 1:
                return Queries.catastrophic_brewing_attempts(db)
            if idx == 2:
                return Queries.list_troop_kings(db)
            if idx == 3:
                date_str = self._require_dev_param(params, "date", "Date")
                return Queries.transactions_on_date(db, date_str)
            if idx == 4:
                start_raw = self._require_dev_param(params, "start_date", "Start date")
                end_raw = self._require_dev_param(params, "end_date", "End date")
                start = start_raw + ' 00:00:00'
                end = end_raw + ' 23:59:59'
                return Queries.total_revenue_per_alchemist(db, start, end)
            if idx == 5:
                return Queries.corrupted_code_count_per_troop(db)
            if idx == 6:
                feature = self._require_dev_param(params, "feature", "Feature keyword")
                return Queries.fuzzy_feature_search(db, feature)
            if idx == 7:
                item_type = (params.get("item_type") or "ingredient").lower()
                troop_raw = params.get("troop_id")
                troop_id = int(troop_raw) if troop_raw else None
                start_dt = params.get("start_date")
                end_dt = params.get("end_date")
                start_dt = start_dt + ' 00:00:00' if start_dt else None
                end_dt = end_dt + ' 23:59:59' if end_dt else None
                return Queries.transaction_multi_search(db, item_type, troop_id, start_dt, end_dt)
            if idx == 8:
                threshold = int(params.get("threshold") or '5')
                return Queries.ingredient_shortage_alert(db, threshold)
            if idx == 9:
                risk_thr = int(params.get("risk_threshold") or '5')
                return Queries.high_risk_buyer_profile(db, risk_thr)
            if idx == 10:
                vendor = int(self._require_dev_param(params, "vendor_id", "Vendor ID"))
                return Queries.alchemist_market_dominance_report(db, vendor)
            if idx == 11:
                rid = int(self._require_dev_param(params, "recipe_id", "Recipe ID"))
                potion = self._require_dev_param(params, "potion_name", "Potion name")
                ing_source = self._require_dev_param(params, "ingredients", "Ingredients")
                ing_list = [x.strip() for x in ing_source.split(',') if x.strip()]
                return [Updates.insert_recipe(db, rid, potion, ing_list)]
            if idx == 12:
                vid = int(self._require_dev_param(params, "vendor_id", "Vendor ID"))
                rep_thr = int(params.get("reputation_threshold") or '50')
                return [Updates.quarantine_alchemist(db, vid, rep_thr)]
            if idx == 13:
                item_id = int(self._require_dev_param(params, "item_id", "Item ID"))
                return [Updates.delete_corrupted_code(db, item_id)]
        if self.role == "role-king":
            idx = int(action_id.split('-')[1])
            king_id = self.role_context.get('king_id')
            p1 = params.get("p1", "")
            if idx == 0:
                return Queries.catastrophic_brewing_attempts(db, king_id)
            if idx == 1:
                return Queries.list_valid_recipes(db)
            if idx == 2:
                rthr = int(p1 or '5')
                return Queries.high_risk_buyer_profile(db, rthr, king_id)
        if self.role == "role-troop":
            idx = int(action_id.split('-')[1])
            troop_ctx = self.role_context.get('troop_id')
            p1 = params.get("p1", "")
            p2 = params.get("p2", "")
            p3 = params.get("p3", "")
            if idx == 0:
                return Queries.fuzzy_feature_search(db, p1)
            if idx == 1:
                troop_id = int(p2) if p2 else troop_ctx
                start_dt = p1 + ' 00:00:00' if p1 else None
                end_dt = p3 + ' 23:59:59' if p3 else None
                return Queries.transaction_multi_search(db, 'ingredient', troop_id, start_dt, end_dt)
            if idx == 2:
                threshold = int(p1 or '5')
                return Queries.ingredient_shortage_alert(db, threshold)
        if self.role == "role-alchemist":
            idx = int(action_id.split('-')[1])
            vendor_ctx = self.role_context.get('vendor_id')
            p1 = params.get("p1", "")
            p2 = params.get("p2", "")
            p3 = params.get("p3", "")
            if idx == 0:
                start = p1 + ' 00:00:00'
                end = p2 + ' 23:59:59'
                rows = Queries.total_revenue_per_alchemist(db, start, end)
                if vendor_ctx is not None:
                    rows = [r for r in rows if r.get('Vendor_ID') == vendor_ctx]
                return rows
            if idx == 1:
                vendor = int(p1) if p1 else vendor_ctx or 1
                return Queries.alchemist_market_dominance_report(db, vendor)
            if idx == 2:
                threshold = int(p1 or '5')
                return Queries.ingredient_shortage_alert(db, threshold)
        return []

    def _load_table_list(self) -> None:
        if self.role != "role-dev":
            return
        list_view = self.query_one("#table-list", ListView)
        list_view.clear()
        try:
            db = self._require_db()
            tables = TableAdmin.list_tables(db)
            for name in tables:
                list_view.append(ListItem(Label(name), id=f"tbl-{name}"))
            if tables:
                self._update_table_status(f"{len(tables)} tables available — click to view")
            else:
                self._update_table_status("No tables found. Check your schema or permissions, then refresh.")
        except Exception as exc:
            self._update_table_status(f"Error: {exc}")

    def _handle_table_selection(self, table_name: str) -> None:
        if self.role != "role-dev":
            return
        self._table_search = ""
        self._load_table_data(table_name)

    def _load_table_data(self, table_name: str | None, search: str | None = None) -> None:
        if self.role != "role-dev":
            return
        if not table_name:
            self._update_table_status("Select a table to continue")
            return
        try:
            db = self._require_db()
            metadata = TableAdmin.describe_table(db, table_name)
            rows = TableAdmin.fetch_table_data(db, table_name, search)
            columns = [col["COLUMN_NAME"] for col in metadata]
            self._table_meta = metadata
            self._table_name = table_name
            self._table_search = search or ""
            self._render_rows(columns, rows)
            self._update_table_status(f"{table_name} loaded")
            self._update_data_status(f"{len(rows)} row(s)")
        except Exception as exc:
            self._update_table_status(f"Error: {exc}")

    def _render_rows(self, columns: List[str], rows: List[Dict[str, Any]]) -> None:
        table = self.query_one("#results", DataTable)
        table.clear(columns=True)
        self._row_map.clear()
        if not columns:
            return
        table.add_columns(*columns)
        for row in rows:
            values = [self._stringify(row.get(col)) for col in columns]
            key = table.add_row(*values)
            self._row_map[key] = row

    def _open_row_modal(self, mode: str) -> None:
        if not self._table_meta:
            self._update_data_status("Load a table first")
            return
        if mode == "edit":
            row = self._get_selected_row()
            if not row:
                self._update_data_status("Select a row to edit")
                return
            pk_values = self._pk_values_from_row(row)
            if not pk_values:
                self._update_data_status("Table needs a primary key")
                self._pending_edit_pk = None
                return
            self._pending_edit_pk = pk_values
            modal = RowFormModal("Edit Row", self._table_meta, initial=row, disabled=set(self._pk_columns()))
        else:
            self._pending_edit_pk = None
            modal = RowFormModal("Insert Row", self._table_meta)
        self._pending_form_mode = mode
        self.app.push_screen(modal, self._handle_row_modal_result)  # type: ignore

    def _confirm_delete(self) -> None:
        if not self._table_meta:
            self._update_data_status("Load a table first")
            return
        row = self._get_selected_row()
        if not row:
            self._update_data_status("Select a row to delete")
            return
        pk_values = self._pk_values_from_row(row)
        if not pk_values:
            self._update_data_status("Table needs a primary key")
            return
        self._pending_delete_pk = pk_values
        self.app.push_screen(ConfirmModal("Delete selected row?"), self._handle_confirm_result)  # type: ignore

    def _handle_row_modal_result(self, result: Dict[str, Any] | None) -> None:
        if result is None:
            self._pending_form_mode = None
            self._pending_edit_pk = None
            return
        if self._pending_form_mode == "insert":
            self._perform_insert(result)
        elif self._pending_form_mode == "edit":
            self._perform_update(result)
        self._pending_form_mode = None
        self._pending_edit_pk = None

    def _handle_confirm_result(self, confirmed: bool | None) -> None:
        if confirmed and self._pending_delete_pk:
            self._perform_delete(self._pending_delete_pk)
        self._pending_delete_pk = None

    def _perform_insert(self, values: Dict[str, Any]) -> None:
        if not self._table_name:
            self._update_data_status("No table selected")
            return
        cleaned = {col: val for col, val in values.items() if val not in (None, "")}
        try:
            db = self._require_db()
            TableAdmin.insert_row(db, self._table_name, cleaned)
            self._update_data_status("Row inserted")
            self._load_table_data(self._table_name, self._table_search or None)
        except Exception as exc:
            self._update_data_status(f"Insert failed: {exc}")

    def _perform_update(self, values: Dict[str, Any]) -> None:
        if not self._table_name:
            self._update_data_status("No table selected")
            return
        pk_values = self._pending_edit_pk or {
            pk: values.get(pk) for pk in self._pk_columns() if values.get(pk) not in (None, "")
        }
        if len(pk_values) != len(self._pk_columns()):
            self._update_data_status("Primary key values required")
            return
        update_values = {col: val for col, val in values.items() if col not in pk_values and val not in (None, "")}
        if not update_values:
            self._update_data_status("Nothing to update")
            return
        try:
            db = self._require_db()
            TableAdmin.update_row(db, self._table_name, pk_values, update_values)
            self._update_data_status("Row updated")
            self._load_table_data(self._table_name, self._table_search or None)
        except Exception as exc:
            self._update_data_status(f"Update failed: {exc}")

    def _perform_delete(self, pk_values: Dict[str, Any]) -> None:
        if not self._table_name:
            self._update_data_status("No table selected")
            return
        try:
            db = self._require_db()
            TableAdmin.delete_row(db, self._table_name, pk_values)
            self._update_data_status("Row deleted")
            self._load_table_data(self._table_name, self._table_search or None)
        except Exception as exc:
            self._update_data_status(f"Delete failed: {exc}")

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        self._selected_row_key = event.row_key

    def on_data_table_row_highlighted(self, event: DataTable.RowHighlighted) -> None:
        self._selected_row_key = event.row_key

    def _get_selected_row(self) -> Dict[str, Any] | None:
        if self._selected_row_key is None:
            return None
        return self._row_map.get(self._selected_row_key)

    def _pk_columns(self) -> List[str]:
        return [col["COLUMN_NAME"] for col in self._table_meta if col.get("COLUMN_KEY") == "PRI"]

    def _pk_values_from_row(self, row: Dict[str, Any]) -> Dict[str, Any]:
        return {pk: row.get(pk) for pk in self._pk_columns() if row.get(pk) is not None}

    def _require_db(self) -> Database:
        app = self.app  # type: ignore
        if not getattr(app, "_db", None):
            raise RuntimeError("Database not connected")
        return app._db

    def _stringify(self, value: Any) -> str:
        if value is None:
            return "NULL"
        return str(value)

    def _update_table_status(self, message: str) -> None:
        if self.role != "role-dev":
            return
        self.query_one("#table-status", Static).update(f"Info: {message}")

    def _update_data_status(self, message: str) -> None:
        if self.role != "role-dev":
            return
        self.query_one("#data-status", Static).update(f"Info: {message}")

    def _show_dev_section(self, nav_id: str) -> None:
        if self.role != "role-dev":
            return
        self._dev_section = nav_id
        sections = {
            "nav-tables": "#table-panel",
            "nav-select": "#select-panel",
            "nav-update": "#update-panel",
        }
        for key, selector in sections.items():
            widget = self.query_one(selector, Vertical)
            widget.display = key == nav_id

        action_form = self.query_one("#action-form", Vertical)
        table_controls = self.query_one("#table-controls", Horizontal)
        if nav_id == "nav-tables":
            action_form.display = False
            table_controls.display = True
            self._update_status_for_section("Select a table to view/edit data.")
            self._update_param_hint(None)
            self._update_param_labels(None)
            self.hide_dev_params()
        elif nav_id == "nav-select":
            action_form.display = True
            table_controls.display = False
            self._update_status_for_section("Choose a query and supply parameters, then press Run.")
            target = self._current_action if (self._current_action or "").startswith("sel-") else None
            self._update_param_hint(target)
            self._update_param_labels(target)
            if not target:
                self.hide_dev_params()
        else:  # nav-update
            action_form.display = True
            table_controls.display = False
            self._update_status_for_section("Select a data change action, provide inputs, then press Run.")
            target = self._current_action if (self._current_action or "").startswith("upd-") else None
            self._update_param_hint(target)
            self._update_param_labels(target)
            if not target:
                self.hide_dev_params()

        self._clear_results()

    def _update_status_for_section(self, message: str) -> None:
        self.query_one("#status", Static).update(f"Info: {message}")
        self._update_data_status("Awaiting action")

    def _clear_results(self) -> None:
        table = self.query_one("#results", DataTable)
        table.clear(columns=True)
        self._row_map.clear()

    def _update_param_hint(self, action_id: str | None) -> None:
        try:
            hint_widget = self.query_one("#param-hints", Static)
        except Exception:
            return
        if self.role != "role-dev":
            return
        config = self.DEV_ACTION_FORMS.get(action_id) if action_id else None
        if config:
            hint_widget.update(f"Params: {config.get('hint', 'Provide inputs as prompted.')}")
        else:
            hint_widget.update("Params: Select an action to see details.")

    def _update_param_labels(self, action_id: str | None) -> None:
        try:
            if self.role == "role-dev":
                target = action_id if action_id in self.DEV_ACTION_FORMS else None
                self._render_dev_param_fields(target)
                return
            labels = self._resolve_param_labels(action_id)
            for idx in range(1, 4):
                label_widget = self.query_one(f"#param-label-{idx}", Static)
                input_widget = self.query_one(f"#param{idx}", Input)
                text = labels[idx - 1] if idx - 1 < len(labels) else ""
                if text:
                    label_widget.update(text)
                    label_widget.display = True
                    input_widget.display = True
                else:
                    label_widget.update("")
                    label_widget.display = False
                    input_widget.display = False
                    if input_widget.value:
                        input_widget.value = ""
        except Exception:
            return

    def _resolve_param_labels(self, action_id: str | None):
        if not action_id:
            return self.DEFAULT_PARAM_LABELS
        if self.role == "role-dev":
            return self.DEFAULT_PARAM_LABELS
        role_map = self.ROLE_PARAM_LABELS.get(self.role, {})
        return role_map.get(action_id, self.DEFAULT_PARAM_LABELS)


class MiniWorldTextual(App):
    CSS = """
    Screen { background: $surface; }
    #title { content-align: center middle; padding: 1 0; text-style: bold; }
    #connect-form { align: center middle; width: 60; height: auto; padding: 1; }
    Input { border: round $secondary; margin: 1 0; }
    Button { margin-top: 1; }
    #status { padding: 1 0; color: $text; }

    #main { height: 1fr; padding-right: 1; }
    #sidebar, #table-panel { width: 32; padding: 1; border: round $secondary; background: $boost; }
    #dev-nav-panel { width: 26; padding: 1; border: round $secondary; background: $boost; margin-right: 1; }
    #dev-context { width: 38; padding: 1; border: round $secondary; background: $boost; }
    #table-panel, #select-panel, #update-panel { height: 1fr; }
    #select-panel-title, #update-panel-title, #table-panel-title { padding: 0 1; text-style: bold; }
    #menu-title { padding: 0 1; text-style: bold; }
    #menu-list, #table-list, #select-menu, #update-menu { height: 1fr; border: round $secondary; }
    #content { padding: 1; border: round $secondary; height: 1fr; background: $boost; }
    #action-form { width: 34; min-width: 30; padding: 1; border: round $secondary; margin-bottom: 1; background: $panel; }
    .param-field { margin-bottom: 1; width: 100%; height: auto; }
    .param-label { text-style: bold; padding: 0 1; }
    .param-field Input { width: 100%; }
    .dev-param-field { padding: 0 1; display: none; }
    .dev-param-input { width: 100%; border: round $primary; background: $surface-darken-1; height: 3; }
    .dev-param-input:focus { border: heavy $accent; }
    #dev-param-fields { padding-bottom: 1; margin-bottom: 1; }
    .param-placeholder { padding: 0 1; color: $text-muted; }
    #content-title { padding: 0 1; text-style: bold; }
    #data-section { height: 1fr; padding-bottom: 1; }
    #results-container { height: 1fr; border: round $secondary; margin: 1 0; background: $surface-darken-1; }
    #table-controls { padding-bottom: 1; }
    #status, #table-status, #data-status {
        padding: 0 1;
        border: round $secondary;
        background: $surface-darken-1;
        min-height: 3;
        align: left middle;
    }
    #modal-container { padding: 1; border: round $primary; background: $surface; width: 60; }
    #modal-title { text-style: bold; margin-bottom: 1; }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
    ]

    connected: reactive[bool] = reactive(False)

    def __init__(self) -> None:
        super().__init__()
        self._db: Database | None = None

    def on_mount(self) -> None:
        self.push_screen(ConnectScreen())

    def connect_to_db(self, host: str, dbname: str, user: str, pwd: str) -> None:
        try:
            db = Database(user, pwd, host, dbname)
            db.connect()
            self._db = db
            self.connected = True
        except Exception:
            self.connected = False

    def show_role_login(self, role_id: str) -> None:
        if role_id == 'role-dev':
            self.push_screen(MainScreen(role_id))
        else:
            self.push_screen(RoleLoginScreen(role_id))

    def validate_role_login(self, role: str, identifier: str) -> dict | None:
        if not self._db:
            raise RuntimeError("Database not connected")
        try:
            ident_int = int(identifier)
        except ValueError:
            raise ValueError("Identifier must be numeric")
        with self._db.cursor() as cur:
            if role == 'role-king':
                cur.execute("SELECT 1 FROM Troop WHERE King_ID=%s LIMIT 1", (ident_int,))
                if cur.fetchone():
                    return {'king_id': ident_int}
            if role == 'role-troop':
                cur.execute("SELECT 1 FROM Troop WHERE Troop_ID=%s", (ident_int,))
                if cur.fetchone():
                    return {'troop_id': ident_int}
            if role == 'role-alchemist':
                cur.execute("SELECT 1 FROM Alchemist WHERE Vendor_ID=%s", (ident_int,))
                if cur.fetchone():
                    return {'vendor_id': ident_int}
        return None

    def on_shutdown(self) -> None:
        if self._db:
            try:
                self._db.close()
            except Exception:
                pass


if __name__ == "__main__":
    MiniWorldTextual().run()
