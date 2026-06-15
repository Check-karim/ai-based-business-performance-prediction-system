import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler


class BusinessPerformancePredictor:
    """AI-driven predictor for business revenue and performance scores."""

    def __init__(self):
        self.revenue_model = GradientBoostingRegressor(
            n_estimators=100, max_depth=4, random_state=42
        )
        self.profit_model = GradientBoostingRegressor(
            n_estimators=100, max_depth=4, random_state=42
        )
        self.scaler = StandardScaler()
        self._trained = False

    def _features(self, revenue, expenses, employees, marketing_spend, customer_count):
        profit = revenue - expenses
        profit_margin = profit / revenue if revenue > 0 else 0
        revenue_per_employee = revenue / employees if employees > 0 else 0
        marketing_roi = revenue / marketing_spend if marketing_spend > 0 else 0
        return np.array(
            [
                [
                    revenue,
                    expenses,
                    employees,
                    marketing_spend,
                    customer_count,
                    profit,
                    profit_margin,
                    revenue_per_employee,
                    marketing_roi,
                ]
            ]
        )

    def _generate_training_data(self, n_samples=500):
        rng = np.random.default_rng(42)
        revenue = rng.uniform(10000, 500000, n_samples)
        expenses = revenue * rng.uniform(0.4, 0.85, n_samples)
        employees = rng.integers(5, 200, n_samples)
        marketing = revenue * rng.uniform(0.02, 0.15, n_samples)
        customers = rng.integers(50, 5000, n_samples)

        X = np.column_stack(
            [
                revenue,
                expenses,
                employees,
                marketing,
                customers,
                revenue - expenses,
                (revenue - expenses) / np.maximum(revenue, 1),
                revenue / np.maximum(employees, 1),
                revenue / np.maximum(marketing, 1),
            ]
        )

        y_revenue = revenue * rng.uniform(1.02, 1.18, n_samples)
        y_profit = y_revenue - expenses * rng.uniform(0.92, 1.05, n_samples)
        return X, y_revenue, y_profit

    def train(self):
        X, y_revenue, y_profit = self._generate_training_data()
        X_scaled = self.scaler.fit_transform(X)
        self.revenue_model.fit(X_scaled, y_revenue)
        self.profit_model.fit(X_scaled, y_profit)
        self._trained = True

    def predict(self, revenue, expenses, employees, marketing_spend, customer_count):
        if not self._trained:
            self.train()

        X = self._features(revenue, expenses, employees, marketing_spend, customer_count)
        X_scaled = self.scaler.transform(X)

        predicted_revenue = float(self.revenue_model.predict(X_scaled)[0])
        predicted_profit = float(self.profit_model.predict(X_scaled)[0])

        current_profit = revenue - expenses
        growth_rate = (
            (predicted_revenue - revenue) / revenue * 100 if revenue > 0 else 0
        )
        profit_change = (
            (predicted_profit - current_profit) / abs(current_profit) * 100
            if current_profit != 0
            else 0
        )

        performance_score = min(
            100,
            max(
                0,
                50
                + growth_rate * 2
                + profit_change * 0.5
                + (predicted_profit / max(predicted_revenue, 1)) * 30,
            ),
        )

        confidence = min(
            95.0,
            max(
                60.0,
                75
                + (customer_count / 100)
                + (employees / 10)
                - abs(growth_rate) * 0.3,
            ),
        )

        return {
            "predicted_revenue": round(predicted_revenue, 2),
            "predicted_profit": round(predicted_profit, 2),
            "performance_score": round(performance_score, 1),
            "confidence_score": round(confidence, 1),
            "growth_rate": round(growth_rate, 2),
        }
