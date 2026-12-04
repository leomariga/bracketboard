"""Domain errors raised by services and turned into HTTP responses in app.main."""


class NotFoundError(Exception):
    pass


class WrongPassphraseError(Exception):
    pass


class AdminDisabledError(Exception):
    pass


class WrongAdminPasswordError(Exception):
    pass
