"""Tests for the chart picker heuristics."""

from backend.agent.chart_picker import pick_chart


class TestChartPicker:

    def test_single_stat(self):
        """One row, one numeric column -> stat card."""
        chart = pick_chart(
            ["total_revenue"],
            [{"total_revenue": 1234567.89}],
        )
        assert chart.chart_type == "stat"
        assert chart.y_column == "total_revenue"

    def test_categorical_plus_numeric_is_bar(self):
        """Category + number -> bar chart."""
        rows = [
            {"region": "North America", "revenue": 500000},
            {"region": "Europe", "revenue": 300000},
            {"region": "Asia Pacific", "revenue": 200000},
        ]
        chart = pick_chart(["region", "revenue"], rows)
        assert chart.chart_type == "bar"
        assert chart.x_column == "region"
        assert chart.y_column == "revenue"

    def test_date_plus_numeric_is_line(self):
        """Date + number -> line chart."""
        rows = [
            {"order_date": "2024-01", "total": 100},
            {"order_date": "2024-02", "total": 150},
        ]
        chart = pick_chart(["order_date", "total"], rows)
        assert chart.chart_type == "line"
        assert chart.x_column == "order_date"

    def test_categorical_plus_two_numeric_is_grouped_bar(self):
        """Category + 2 numbers -> grouped bar."""
        rows = [
            {"tier": "free", "orders": 100, "revenue": 5000},
            {"tier": "pro", "orders": 200, "revenue": 15000},
        ]
        chart = pick_chart(["tier", "orders", "revenue"], rows)
        assert chart.chart_type == "grouped_bar"

    def test_two_numeric_is_scatter(self):
        """Two numeric columns -> scatter plot."""
        rows = [
            {"cost_price": 10, "retail_price": 25},
            {"cost_price": 20, "retail_price": 45},
        ]
        chart = pick_chart(["cost_price", "retail_price"], rows)
        assert chart.chart_type == "scatter"

    def test_empty_rows_is_table(self):
        """No data -> table fallback."""
        chart = pick_chart([], [])
        assert chart.chart_type == "table"

    def test_many_text_columns_is_table(self):
        """All text -> table."""
        rows = [
            {"name": "Alice", "email": "a@b.com", "region": "NA"},
        ]
        chart = pick_chart(["name", "email", "region"], rows)
        assert chart.chart_type == "table"
