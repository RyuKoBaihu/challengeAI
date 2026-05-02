from playwright.sync_api import Page, expect


BASE_URL = "http://localhost:3000"


def validate_checkbox_not_checked(page: Page):
    checkbox = page.get_by_test_id("preprocess-checkbox")

    if checkbox.is_checked():
        raise Exception("Preprocess checkbox must be not checked")


def ensure_checkbox_not_checked(page: Page):
    checkbox = page.get_by_test_id("preprocess-checkbox")

    if checkbox.is_checked():
        checkbox.uncheck()

    validate_checkbox_not_checked(page)


class TestQuickScenarios:

    def test_positive_scenario_should_return_positive(self, page: Page):
        page.goto(BASE_URL)

        page.get_by_test_id("scenario-positive").click()

        ensure_checkbox_not_checked(page)

        page.get_by_test_id("submit-button").click()

        sentiment = page.get_by_test_id("sentiment-value")

        expect(sentiment).to_be_visible(timeout=5000)
        expect(sentiment).to_have_text("positive")

        page.get_by_test_id("clear-button").click()

    def test_negative_scenario_should_return_negative(self, page: Page):
        page.goto(BASE_URL)

        page.get_by_test_id("scenario-negative").click()

        ensure_checkbox_not_checked(page)

        page.get_by_test_id("submit-button").click()

        sentiment = page.get_by_test_id("sentiment-value")

        expect(sentiment).to_be_visible(timeout=5000)
        expect(sentiment).to_have_text("negative")

        page.get_by_test_id("clear-button").click()

    def test_neutral_scenario_should_return_neutral(self, page: Page):
        page.goto(BASE_URL)

        page.get_by_test_id("scenario-neutral").click()

        ensure_checkbox_not_checked(page)

        page.get_by_test_id("submit-button").click()

        sentiment = page.get_by_test_id("sentiment-value")

        expect(sentiment).to_be_visible(timeout=5000)
        expect(sentiment).to_have_text("neutral")

        page.get_by_test_id("clear-button").click()

    def test_empty_scenario_should_return_validation_error(self, page: Page):
        page.goto(BASE_URL)

        page.get_by_test_id("scenario-empty").click()

        ensure_checkbox_not_checked(page)

        page.get_by_test_id("submit-button").click()

        textarea = page.get_by_test_id("text-input")

        assert textarea.evaluate("el => el.matches(':invalid')")