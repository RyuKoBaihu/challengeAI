Before starting the tests, I performed exploratory testing on the UI and executed manual tests using Postman to better understand the behavior and responses of both APIs.

I then organized the test strategy by identifying the critical areas of the application. For UI testing, the most important aspect was ensuring that the displayed text accurately matched the sentiment returned by the system. Therefore, the E2E tests were focused on validating this core functionality. E2E tests should concentrate on the main business flows of the application rather than covering an excessive number of UI scenarios, which is why a lean approach was adopted. This aligns with best practices, where E2E tests validate critical user journeys end-to-end instead of overloading UI coverage .

After analyzing both the API and UI behavior, I noticed that the application does not yet include complex logic such as calculations, state management, or other functionalities typically validated through unit testing. Because of that, I decided to skip unit tests and focus efforts on other testing layers that would provide more value at this stage.

For API testing, I focused primarily on the machine learning endpoints. Although multiple endpoints are available, many of them are simple GET endpoints with generic responses, minimal validation, no authentication, and no parameter complexity. Given that, I concentrated testing efforts on the Single Prediction endpoint.

I implemented contract testing for this endpoint and designed edge cases based on field-level validation. Additionally, the core of the API testing strategy was validating the accuracy of the ML model in predicting sentiment, as this represents the main value of the system.

For integration testing, the key requirement was consistency between the Preprocess API and the ML API. There should be no divergence in sentiment results between them. For example, if a payload is classified as “positive” by the Preprocess API, the same payload must also be classified as “positive” by the ML API.

For load testing, I used 100 requests as a baseline since no real traffic data was available. In a real-world scenario, I would gather information from the team regarding expected traffic patterns—such as peak-hour request volume or high-demand events like Black Friday—to design more realistic and reliable load tests focused on system resilience.