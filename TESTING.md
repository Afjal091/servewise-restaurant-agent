
# ServeWise - Testing Documentation

## 1. Overview

This document describes the testing process used to validate the ServeWise restaurant ordering workflow.

The project uses Python's unittest framework to verify order processing, retry handling, and customer interaction scenarios.

## 2. Testing Environment

- Language: Python 3.12
- Testing Framework: unittest
- Workflow Framework: LangGraph
- Test Execution: Offline deterministic testing using a FakeStructuredExtractor.

## 3. Test Cases

| Test Case | Description | Expected Result |
|---|---|---|
| TC1 | Order attempts exhausted | Order stops after attempts are exhausted |
| TC2 | Cooking and serving retry recovery | Order completes successfully |
| TC3 | Retry limit failure | Order is cancelled safely |
| TC4 | Cooking failure | Customer can select another dish |
| TC5 | Partial quantity acceptance | Accepted quantity is processed successfully |

## 4. How to Run Tests

Run the following command from the project root:

```bash
python test_scenarios.py
```

## 5. Test Results

All 5 existing automated test cases passed successfully during local verification.

- Total tests: 5
- Passed: 5
- Failed: 0

## 6. Testing Limitations

The current test suite uses a FakeStructuredExtractor to simulate structured AI responses.

These tests validate workflow transitions and retry handling. They do not validate actual Groq LLM response quality or live API integration.
