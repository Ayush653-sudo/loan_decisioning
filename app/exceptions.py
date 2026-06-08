class ApplicationNotFoundError(Exception):
    def __init__(self, application_id: str):
        self.application_id = application_id
        super().__init__(f"Application '{application_id}' not found.")


class UnauthorizedAccessError(Exception):
    def __init__(self):
        super().__init__("Access denied to this resource.")


class LLMServiceError(Exception):
    def __init__(self, message: str):
        super().__init__(message)


class ExtractionError(Exception):
    def __init__(self, message: str):
        super().__init__(message)


class MockDocumentNotFoundError(Exception):
    def __init__(self, key: str):
        self.key = key
        super().__init__(f"Mock document key '{key}' does not exist.")
