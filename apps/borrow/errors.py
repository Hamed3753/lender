class BorrowingError(Exception):
    def __init__(self, code) -> None:
        self.code = code


class ReceivingError(Exception):
    def __init__(self, code) -> None:
        self.code = code


def get_message_from_code(code):
    return f'Request Failed, Error code: "{code}".'
